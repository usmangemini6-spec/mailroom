import asyncio
import time
from dataclasses import dataclass

import httpx

from mailroom.errors import InputError, ServerNotRunning
from mailroom.plan import PlanEntry
from mailroom.sender import (
    Sent,
    check_sent,
    check_server,
    make_headers,
    not_running,
    prepare_send,
    read_sent,
    send_email,
)

RETRY_WAITS = (1.0, 2.0)


@dataclass
class Result:
    number: int
    to: str
    error: str | None
    retries: list[str]


def idempotency_key(run: str, to: str) -> str:
    return "mailroom-" + run + "-" + to


def retry_line(attempt: int, tries: int, to: str, wait: float, reason: str) -> str:
    return "Try " + str(attempt + 1) + " of " + str(tries) + " for " + to + " after waiting " + str(wait) + " seconds (" + reason + ")"


def gave_up(message: str, tries: int) -> str:
    return message + " (gave up after " + str(tries) + " tries)"


def reason_for(sent: Sent) -> str | None:
    if sent.status_code >= 500:
        return str(sent.status_code)
    return None


def failure_message(sent: Sent) -> str:
    try:
        check_sent(sent)
    except InputError as error:
        return str(error)
    return "The server answered " + str(sent.status_code)


def send_entry_with_retries(
    client: httpx.Client,
    base_url: str,
    key: str,
    number: int,
    entry: PlanEntry,
    run: str,
    waits: tuple[float, ...],
) -> Result:
    retries: list[str] = []
    tries = len(waits) + 1
    attempt = 0
    while True:
        attempt = attempt + 1
        try:
            sent = send_email(client, base_url, key, entry.to, entry.subject, entry.text, idempotency_key(run, entry.to))
            reason = reason_for(sent)
            if reason is None:
                check_sent(sent)
                return Result(number, entry.to, None, retries)
            message = failure_message(sent)
        except ServerNotRunning as error:
            reason = "no connection"
            message = str(error)
        except InputError as error:
            return Result(number, entry.to, str(error), retries)
        if attempt == tries:
            return Result(number, entry.to, gave_up(message, tries), retries)
        wait = waits[attempt - 1]
        retries.append(retry_line(attempt, tries, entry.to, wait, reason))
        time.sleep(wait)


def send_plan(
    client: httpx.Client,
    base_url: str,
    key: str,
    entries: list[PlanEntry],
    latency: float,
    run: str = "",
    waits: tuple[float, ...] = RETRY_WAITS,
) -> list[Result]:
    check_server(base_url)
    results: list[Result] = []
    number = 0
    for entry in entries:
        number = number + 1
        time.sleep(latency)
        results.append(send_entry_with_retries(client, base_url, key, number, entry, run, waits))
    return results


async def send_entry(
    client: httpx.AsyncClient,
    gate: asyncio.Semaphore,
    base_url: str,
    key: str,
    number: int,
    entry: PlanEntry,
    latency: float,
    run: str,
    waits: tuple[float, ...],
) -> Result:
    retries: list[str] = []
    tries = len(waits) + 1
    async with gate:
        await asyncio.sleep(latency)
        attempt = 0
        while True:
            attempt = attempt + 1
            try:
                body = prepare_send(base_url, entry.to, entry.subject, entry.text)
                headers = make_headers(key, idempotency_key(run, entry.to))
                response = await client.post(base_url + "/emails", json=body, headers=headers)
                sent = read_sent(response)
                reason = reason_for(sent)
                if reason is None:
                    check_sent(sent)
                    return Result(number, entry.to, None, retries)
                message = failure_message(sent)
            except httpx.ConnectError:
                reason = "no connection"
                message = not_running(base_url)
            except InputError as error:
                return Result(number, entry.to, str(error), retries)
            if attempt == tries:
                return Result(number, entry.to, gave_up(message, tries), retries)
            wait = waits[attempt - 1]
            retries.append(retry_line(attempt, tries, entry.to, wait, reason))
            await asyncio.sleep(wait)


async def send_at_once(
    client: httpx.AsyncClient,
    base_url: str,
    key: str,
    entries: list[PlanEntry],
    limit: int,
    latency: float,
    run: str = "",
    waits: tuple[float, ...] = RETRY_WAITS,
) -> list[Result]:
    if limit < 1:
        raise InputError("--at-once must be 1 or more")
    check_server(base_url)
    gate = asyncio.Semaphore(limit)
    jobs = [
        send_entry(client, gate, base_url, key, place + 1, entries[place], latency, run, waits)
        for place in range(len(entries))
    ]
    return await asyncio.gather(*jobs)
