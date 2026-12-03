from datetime import date, timedelta

from mailroom.subscribers import Subscriber


def in_last_30_days(joined: str, run: str) -> bool:
    joined_date = date.fromisoformat(joined)
    run_date = date.fromisoformat(run)
    days = (run_date - joined_date).days
    return days >= 0 and days <= 30


def first_monday(year: int, month: int) -> str:
    day = date(year, month, 1)
    while day.weekday() != 0:
        day = day + timedelta(days=1)
    return day.isoformat()


def in_last_days(joined: str, run: str, days: int) -> bool:
    joined_date = date.fromisoformat(joined)
    run_date = date.fromisoformat(run)
    gap = (run_date - joined_date).days
    return gap >= 0 and gap <= days


def count_joined(subscribers: list[Subscriber], run: str, days: int) -> int:
    count = 0
    for subscriber in subscribers:
        if in_last_days(subscriber.joined_on.isoformat(), run, days):
            count = count + 1
    return count


def next_send(run: str) -> str:
    run_date = date.fromisoformat(run)
    year = run_date.year
    month = run_date.month + 1
    if month == 13:
        month = 1
        year = year + 1
    return first_monday(year, month)
