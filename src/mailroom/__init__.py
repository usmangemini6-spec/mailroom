import argparse
from datetime import date

from mailroom.dates import count_joined, next_send


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=["subscribers", "next-send"])
    parser.add_argument("--since-days", type=int, default=30)
    parser.add_argument("--run-date")
    args = parser.parse_args()

    # Only the command line reads today's date. The logic gets it passed in.
    run_date = args.run_date
    if run_date is None:
        run_date = date.today().isoformat()

    if args.command == "subscribers":
        print(count_joined("data/subscribers.csv", run_date, args.since_days))
    elif args.command == "next-send":
        print(next_send(run_date))
    else:
        print("Hello from mailroom!")
