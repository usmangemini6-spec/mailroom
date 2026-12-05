import argparse
import asyncio
import os
import sys
import time
from datetime import date

import httpx

from mailroom.bulk import Result, send_at_once, send_plan
from mailroom.checks import check_file
from mailroom.dates import count_joined, next_send
from mailroom.errors import InputError
from mailroom.issue import load_issue
from mailroom.plan import PlanEntry, check_plan, load_plan, make_entry, make_plan
from mailroom.sender import check_sent, fetch_email, send_email
from mailroom.subscribers import Problem, describe_problem, read_subscribers


async def send_everything(
    url: str, key: str, entries: list[PlanEntry], limit: int, latency: float, run: str
) -> list[Result]:
    async with httpx.AsyncClient() as client:
        return await send_at_once(client, url, key, entries, limit, latency, run)


def print_problems(problems: list[Problem]) -> None:
    for problem in problems:
        print(describe_problem(problem))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=["subscribers", "next-send", "check", "import", "send", "send-one"])
    parser.add_argument("file", nargs="?")
    parser.add_argument("--since-days", type=int, default=30)
    parser.add_argument("--run-date")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--from-plan")
    parser.add_argument("--to")
    parser.add_argument("--latency", type=float, default=0.0)
    parser.add_argument("--at-once", type=int)
    args = parser.parse_args()

    # Only the command line reads today's date. The logic gets it passed in.
    run_date = args.run_date
    if run_date is None:
        run_date = date.today().isoformat()

    try:
        if args.command == "subscribers":
            result = read_subscribers("data/subscribers.csv", run_date)
            if result.problems:
                print_problems(result.problems)
                sys.exit(1)
            print(count_joined(result.subscribers, run_date, args.since_days))
        elif args.command == "next-send":
            print(next_send(run_date))
        elif args.command == "check":
            problems = check_file(args.file)
            if problems:
                for problem in problems:
                    print(problem)
                sys.exit(1)
            print("OK")
        elif args.command == "import":
            if args.file is None:
                raise InputError("No file given. Use: mailroom import <file>")
            result = read_subscribers(args.file, run_date)
            print_problems(result.problems)
            print(str(len(result.subscribers)) + " good subscribers, " + str(len(result.problems)) + " problems")
            if result.problems:
                sys.exit(1)
        elif args.command == "send" and args.from_plan is not None:
            problems = check_plan(args.from_plan)
            if problems:
                for problem in problems:
                    print(problem)
                sys.exit(1)
            print("OK")
        elif args.command == "send":
            if args.file is None:
                raise InputError("No issue file given. Use: mailroom send <issue> [--dry-run] [--latency 0.3] [--at-once 5]")
            problems = make_plan(args.file, "data/subscribers.csv", run_date, "outbox/plan.json")
            if not problems:
                problems = check_plan("outbox/plan.json")
            if problems:
                for problem in problems:
                    print(problem)
                sys.exit(1)
            if args.dry_run:
                print("Wrote outbox/plan.json")
            else:
                url = os.environ.get("RESEND_API_URL", "http://localhost:4000")
                key = os.environ.get("RESEND_API_KEY", "re_practice")
                entries = load_plan("outbox/plan.json").entries
                start = time.perf_counter()
                if args.at_once is None:
                    with httpx.Client() as client:
                        results = send_plan(client, url, key, entries, args.latency, run_date)
                else:
                    results = asyncio.run(send_everything(url, key, entries, args.at_once, args.latency, run_date))
                took = time.perf_counter() - start
                for result in results:
                    for line in result.retries:
                        print(line)
                failed = [result for result in results if result.error is not None]
                for result in failed:
                    print("Entry " + str(result.number) + ": " + result.to + ": " + str(result.error))
                print("Sent " + str(len(results) - len(failed)) + " emails in " + str(round(took, 1)) + " seconds")
                if failed:
                    sys.exit(1)
        elif args.command == "send-one":
            if args.file is None or args.to is None:
                raise InputError("Use: mailroom send-one <issue> --to <address>")
            problems = check_file(args.file)
            result = read_subscribers("data/subscribers.csv", run_date)
            problems = problems + [describe_problem(problem) for problem in result.problems]
            if problems:
                for problem in problems:
                    print(problem)
                sys.exit(1)

            issue = load_issue(args.file)
            entry = make_entry(result.subscribers[0], issue.subject or "", issue.body)
            url = os.environ.get("RESEND_API_URL", "http://localhost:4000")
            key = os.environ.get("RESEND_API_KEY", "re_practice")
            with httpx.Client() as client:
                sent = send_email(client, url, key, args.to, entry["subject"], entry["text"])
                print("Status code: " + str(sent.status_code))
                check_sent(sent)
                assert sent.id is not None
                print("Id: " + sent.id)
                email = fetch_email(client, url, key, sent.id)
                print("Email status: " + email.last_event)
                if email.created_at is not None:
                    print("Created at: " + email.created_at)
        else:
            print("Hello from mailroom!")
    except InputError as error:
        print(error)
        sys.exit(2)
