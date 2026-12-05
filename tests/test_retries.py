import asyncio
from collections.abc import Callable

import httpx

from mailroom.bulk import Result, send_at_once, send_plan
from mailroom.plan import PlanEntry

# These are my predictions from notes/predictions.md. No test needs the real server.

URL = "http://localhost:4000"
RUN = "2026-12-07"
WAITS = (0.01, 0.02)


def make_entries(count: int) -> list[PlanEntry]:
    return [PlanEntry(to="person" + str(n) + "@example.com", subject="Hi", text="Text") for n in range(count)]


def fake_client(answers: Callable[[httpx.Request], httpx.Response], requests: list[httpx.Request]) -> httpx.Client:
    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return answers(request)

    return httpx.Client(transport=httpx.MockTransport(answer))


def good() -> httpx.Response:
    return httpx.Response(200, json={"id": "abc"})


def busy() -> httpx.Response:
    return httpx.Response(503, json={"message": "Service unavailable"})


def sequence(replies: list[httpx.Response]) -> Callable[[httpx.Request], httpx.Response]:
    left = list(replies)

    def answers(request: httpx.Request) -> httpx.Response:
        return left.pop(0)

    return answers


def send_one(answers: Callable[[httpx.Request], httpx.Response], requests: list[httpx.Request]) -> Result:
    client = fake_client(answers, requests)
    return send_plan(client, URL, "re_practice", make_entries(1), 0.0, run=RUN, waits=WAITS)[0]


def test_a_503_then_a_200_is_sent_with_one_retry_line() -> None:
    requests: list[httpx.Request] = []
    result = send_one(sequence([busy(), good()]), requests)
    assert result.error is None
    assert len(requests) == 2
    assert result.retries == ["Try 2 of 3 for person0@example.com after waiting 0.01 seconds (503)"]


def test_three_503s_give_up_after_exactly_3_requests() -> None:
    requests: list[httpx.Request] = []
    result = send_one(sequence([busy(), busy(), busy()]), requests)
    assert len(requests) == 3
    assert result.retries == [
        "Try 2 of 3 for person0@example.com after waiting 0.01 seconds (503)",
        "Try 3 of 3 for person0@example.com after waiting 0.02 seconds (503)",
    ]
    assert result.error is not None
    assert "gave up after 3 tries" in result.error


def test_a_422_is_never_retried() -> None:
    requests: list[httpx.Request] = []
    result = send_one(lambda request: httpx.Response(422, json={"message": "Missing required field: subject"}), requests)
    assert len(requests) == 1
    assert result.retries == []
    assert result.error is not None


def test_a_429_is_never_retried() -> None:
    requests: list[httpx.Request] = []
    result = send_one(lambda request: httpx.Response(429, json={"message": "Too many requests"}), requests)
    assert len(requests) == 1
    assert result.retries == []
    assert result.error is not None


def test_no_connection_then_a_connection_is_sent_with_a_no_connection_line() -> None:
    requests: list[httpx.Request] = []
    calls = {"count": 0}

    def answers(request: httpx.Request) -> httpx.Response:
        calls["count"] = calls["count"] + 1
        if calls["count"] == 1:
            raise httpx.ConnectError("no server")
        return good()

    result = send_one(answers, requests)
    assert result.error is None
    assert result.retries == ["Try 2 of 3 for person0@example.com after waiting 0.01 seconds (no connection)"]


def test_every_try_of_one_email_carries_the_same_idempotency_key() -> None:
    requests: list[httpx.Request] = []
    send_one(sequence([busy(), busy(), good()]), requests)
    keys = [request.headers["Idempotency-Key"] for request in requests]
    assert keys == ["mailroom-2026-12-07-person0@example.com"] * 3


def test_at_once_an_email_that_needs_a_retry_keeps_its_place() -> None:
    requests: list[httpx.Request] = []
    busy_once = {"done": False}

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.content.find(b"person2@example.com") != -1 and not busy_once["done"]:
            busy_once["done"] = True
            return busy()
        return good()

    async def go() -> list[Result]:
        async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as client:
            return await send_at_once(client, URL, "re_practice", make_entries(5), 5, 0.0, run=RUN, waits=WAITS)

    results = asyncio.run(go())
    assert [result.to for result in results] == [entry.to for entry in make_entries(5)]
    assert [len(result.retries) for result in results] == [0, 0, 1, 0, 0]
    assert all(result.error is None for result in results)


def test_a_503_with_a_body_that_is_not_json_is_still_retried() -> None:
    requests: list[httpx.Request] = []
    result = send_one(sequence([httpx.Response(503, text="<html>Service Unavailable</html>"), good()]), requests)
    assert result.error is None
    assert len(requests) == 2
