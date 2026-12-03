import argparse
import sys
from datetime import date

from mailroom.checks import check_file
from mailroom.dates import count_joined, next_send
from mailroom.subscribers import load_subscribers


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=["subscribers", "next-send", "check"])
    parser.add_argument("issue_file", nargs="?")
    parser.add_argument("--since-days", type=int, default=30)
    parser.add_argument("--run-date")
    args = parser.parse_args()

    # Only the command line reads today's date. The logic gets it passed in.
    run_date = args.run_date
    if run_date is None:
        run_date = date.today().isoformat()

    if args.command == "subscribers":
        print(count_joined(load_subscribers("data/subscribers.csv"), run_date, args.since_days))
    elif args.command == "next-send":
        print(next_send(run_date))
    elif args.command == "check":
        problems = check_file(args.issue_file)
        if problems:
            for problem in problems:
                print(problem)
            sys.exit(1)
        print("OK")
    else:
        print("Hello from mailroom!")
