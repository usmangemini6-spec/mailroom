from datetime import date, timedelta


def in_last_30_days(joined, run):
    joined_date = date.fromisoformat(joined)
    run_date = date.fromisoformat(run)
    days = (run_date - joined_date).days
    return days >= 0 and days <= 30


def first_monday(year, month):
    day = date(year, month, 1)
    while day.weekday() != 0:
        day = day + timedelta(days=1)
    return day.isoformat()


def in_last_days(joined, run, days):
    joined_date = date.fromisoformat(joined)
    run_date = date.fromisoformat(run)
    gap = (run_date - joined_date).days
    return gap >= 0 and gap <= days


def count_joined(path, run, days):
    file = open(path, encoding="utf-8")
    lines = file.readlines()
    file.close()

    count = 0
    for line in lines[1:]:
        parts = line.strip().split(",")
        joined = parts[4]
        if in_last_days(joined, run, days):
            count = count + 1
    return count


def next_send(run):
    run_date = date.fromisoformat(run)
    year = run_date.year
    month = run_date.month + 1
    if month == 13:
        month = 1
        year = year + 1
    return first_monday(year, month)
