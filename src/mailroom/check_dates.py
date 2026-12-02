from mailroom.dates import count_joined, first_monday, in_last_30_days, in_last_days, next_send

# The checks come first: they are my predictions from notes/predictions.md.
# Dates are written as text, like "2026-10-21".

# Run date 20 November 2026: someone who joined on 21 October is included.
assert in_last_30_days("2026-10-21", "2026-11-20") == True

# The first Monday of December 2026 is 7 December.
assert first_monday(2026, 12) == "2026-12-07"

# With the run date 2026-11-20, 7 subscribers joined in the last 30 days.
# Someone who joined on 2026-10-21 counts.
assert in_last_days("2026-10-21", "2026-11-20", 30) == True
assert count_joined("data/subscribers.csv", "2026-11-20", 30) == 7

# The next send is the first Monday of the next month.
assert next_send("2026-11-20") == "2026-12-07"
assert next_send("2026-12-07") == "2027-01-04"

print("Check passed: dates, 7 subscribers in the last 30 days, next sends 2026-12-07 and 2027-01-04")
