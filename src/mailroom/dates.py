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


# The check comes first: it is my revised prediction from notes/predictions.md.
# Dates are written as text, like "2026-10-21".

# Run date 20 November 2026: someone who joined on 21 October is included.
assert in_last_30_days("2026-10-21", "2026-11-20") == True

# The newsletter for that cycle goes out on the first Monday: 7 December 2026.
assert first_monday(2026, 12) == "2026-12-07"

# With the run date 2026-11-20, 7 subscribers joined in the last 30 days.
# Someone who joined on 2026-10-21 counts.
assert in_last_days("2026-10-21", "2026-11-20", 30) == True
assert count_joined("data/subscribers.csv", "2026-11-20", 30) == 7

# The next send is the first Monday of the next month.
assert next_send("2026-11-20") == "2026-12-07"
assert next_send("2026-12-07") == "2027-01-04"

print("Check passed: 21 October is included, and the send date is 7 December 2026")
print("Check passed: 7 subscribers in the last 30 days, next sends 2026-12-07 and 2027-01-04")
