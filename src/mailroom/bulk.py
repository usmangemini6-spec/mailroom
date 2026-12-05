import asyncio
import time
from dataclasses import dataclass

import httpx

from mailroom.errors import InputError
from mailroom.plan import PlanEntry
from mailroom.sender import check_sent, check_server, not_running, prepare_send, read_sent, send_email


@dataclass
class Result:
    number: int
    to: str
    error: str | None


def send_plan(
    client: httpx.Client, base_url: str, key: str, entries: list[PlanEntry], latency: float
) -> list[Result]:
    check_server(base_url)
    results: list[Result] = []
    number = 0
    for entry in entries:
        number = number + 1
        time.sleep(latency)
        try:
            check_sent(send_email(client, base_url, key, entry.to, entry.subject, entry.text))
            results.append(Result(number, entry.to, None))
        except InputError as error:
            results.append(Result(number, entry.to, str(error)))
    return results


async def send_entry(
    client: httpx.AsyncClient,
    gate: asyncio.Semaphore,
    base_url: str,
    key: str,
    number: int,
    entry: PlanEntry,
    latency: float,
) -> Result:
    async with gate:
        await asyncio.sleep(latency)
        try:
            body = prepare_send(base_url, entry.to, entry.subject, entry.text)
            response = await client.post(base_url + "/emails", json=body, headers={"Authorization": "Bearer " + key})
            check_sent(read_sent(response))
        except httpx.ConnectError:
            return Result(number, entry.to, not_running(base_url))
        except InputError as error:
            return Result(number, entry.to, str(error))
    return Result(number, entry.to, None)


async def send_at_once(
    client: httpx.AsyncClient, base_url: str, key: str, entries: list[PlanEntry], limit: int, latency: float
) -> list[Result]:
    if limit < 1:
        raise InputError("--at-once must be 1 or more")
    check_server(base_url)
    gate = asyncio.Semaphore(limit)
    jobs = [
        send_entry(client, gate, base_url, key, place + 1, entries[place], latency)
        for place in range(len(entries))
    ]
    return await asyncio.gather(*jobs)
