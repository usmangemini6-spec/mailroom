from mailroom.dates import count_joined, first_monday, in_last_30_days, in_last_days, next_send

# Dates are written as text, like "2026-10-21".
# These came from my predictions in notes/predictions.md.


def test_joined_21_oct_is_in_last_30_days_on_20_nov():
    assert in_last_30_days("2026-10-21", "2026-11-20") == True


def test_first_monday_of_december_2026_is_7_december():
    assert first_monday(2026, 12) == "2026-12-07"


def test_joined_21_oct_is_in_last_30_days_when_days_is_passed_in():
    assert in_last_days("2026-10-21", "2026-11-20", 30) == True


def test_7_subscribers_joined_in_the_last_30_days_of_20_nov():
    assert count_joined("data/subscribers.csv", "2026-11-20", 30) == 7


def test_next_send_after_20_nov_is_7_december():
    assert next_send("2026-11-20") == "2026-12-07"


def test_next_send_after_7_december_is_4_january():
    assert next_send("2026-12-07") == "2027-01-04"
