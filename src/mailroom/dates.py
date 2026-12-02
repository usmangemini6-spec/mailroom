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


# The check comes first: it is my revised prediction from notes/predictions.md.
# Dates are written as text, like "2026-10-21".

# Run date 20 November 2026: someone who joined on 21 October is included.
assert in_last_30_days("2026-10-21", "2026-11-20") == True

# The newsletter for that cycle goes out on the first Monday: 7 December 2026.
assert first_monday(2026, 12) == "2026-12-07"

print("Check passed: 21 October is included, and the send date is 7 December 2026")
