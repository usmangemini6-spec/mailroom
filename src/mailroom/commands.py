import argparse
import sys
from datetime import date

from mailroom.checks import check_file
from mailroom.dates import count_joined, next_send
from mailroom.errors import InputError
from mailroom.subscribers import Problem, read_subscribers


def print_problems(problems: list[Problem]) -> None:
    for problem in problems:
        print("Row " + str(problem.row) + ": " + problem.field + ": " + problem.message)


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
        else:
            print("Hello from mailroom!")
    except InputError as error:
        print(error)
        sys.exit(2)
