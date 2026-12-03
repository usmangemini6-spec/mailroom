import argparse
import sys
from datetime import date

from mailroom.checks import check_file
from mailroom.dates import count_joined, next_send
from mailroom.subscribers import import_subscribers, load_subscribers


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=["subscribers", "next-send", "check", "import"])
    parser.add_argument("file", nargs="?")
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
        problems = check_file(args.file)
        if problems:
            for problem in problems:
                print(problem)
            sys.exit(1)
        print("OK")
    elif args.command == "import":
        if args.file is None:
            print("No file given")
            sys.exit(1)
        for row in import_subscribers(args.file, run_date):
            if row.problems:
                print("Row " + str(row.number) + ": " + row.name + " - rejected: " + "; ".join(row.problems))
            else:
                print("Row " + str(row.number) + ": " + row.name + " - accepted")
    else:
        print("Hello from mailroom!")
