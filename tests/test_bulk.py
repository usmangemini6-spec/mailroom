import asyncio
import json
import time

import httpx
import pytest

from mailroom.bulk import Result, send_at_once, send_plan
from mailroom.errors import InputError
from mailroom.plan import PlanEntry

# These are my predictions from notes/predictions.md. No test needs the real server.

URL = "http://localhost:4000"


def make_entries(count: int) -> list[PlanEntry]:
    return [PlanEntry(to="person" + str(n) + "@example.com", subject="Hi", text="Text") for n in range(count)]


def sent_to(request: httpx.Request) -> str:
    return json.loads(request.content)["to"]


class Tracker:
    def __init__(self) -> None:
        self.running = 0
        self.most = 0

    async def answer(self, request: httpx.Request) -> httpx.Response:
        self.running += 1
        self.most = max(self.most, self.running)
        to = sent_to(request)
        await asyncio.sleep(0.05 if to == "person0@example.com" else 0.01)
        self.running -= 1
        return httpx.Response(200, json={"id": to})


def run_at_once(entries: list[PlanEntry], limit: int, tracker: Tracker) -> list[Result]:
    async def go() -> list[Result]:
        async with httpx.AsyncClient(transport=httpx.MockTransport(tracker.answer)) as client:
            return await send_at_once(client, URL, "re_practice", entries, limit, 0.0)

    return asyncio.run(go())


def test_one_by_one_keeps_the_plans_order() -> None:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"id": sent_to(request)})

    client = httpx.Client(transport=httpx.MockTransport(answer))
    entries = make_entries(5)
    results = send_plan(client, URL, "re_practice", entries, 0.0)
    assert [result.to for result in results] == [entry.to for entry in entries]
    assert [sent_to(request) for request in requests] == [entry.to for entry in entries]


def test_one_by_one_waits_the_latency_before_each_request() -> None:
    client = httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json={"id": "abc"})))
    start = time.perf_counter()
    send_plan(client, URL, "re_practice", make_entries(3), 0.1)
    assert time.perf_counter() - start >= 0.25


def test_one_by_one_carries_on_after_a_failed_email() -> None:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if sent_to(request) == "person1@example.com":
            return httpx.Response(422, json={"message": "Missing required field: subject"})
        return httpx.Response(200, json={"id": "abc"})

    client = httpx.Client(transport=httpx.MockTransport(answer))
    results = send_plan(client, URL, "re_practice", make_entries(3), 0.0)
    assert len(requests) == 3
    assert [result.error is None for result in results] == [True, False, True]
    assert results[1].error == "The server refused the email: Missing required field: subject"


def test_one_by_one_refuses_a_server_that_is_not_localhost_before_any_request() -> None:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"id": "abc"})

    client = httpx.Client(transport=httpx.MockTransport(answer))
    with pytest.raises(InputError):
        send_plan(client, "https://api.resend.com", "re_practice", make_entries(3), 0.0)
    assert requests == []


def test_at_once_keeps_the_plans_order_even_when_the_first_finishes_last() -> None:
    entries = make_entries(8)
    results = run_at_once(entries, 3, Tracker())
    assert [result.to for result in results] == [entry.to for entry in entries]
    assert [result.number for result in results] == [1, 2, 3, 4, 5, 6, 7, 8]


def test_at_once_never_runs_more_than_5_at_the_same_time() -> None:
    tracker = Tracker()
    run_at_once(make_entries(24), 5, tracker)
    assert tracker.most <= 5


def test_at_once_really_does_run_several_at_the_same_time() -> None:
    tracker = Tracker()
    run_at_once(make_entries(24), 5, tracker)
    assert tracker.most == 5


def test_at_once_with_a_limit_below_1_is_refused() -> None:
    with pytest.raises(InputError):
        run_at_once(make_entries(3), 0, Tracker())
