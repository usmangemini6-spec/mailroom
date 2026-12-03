from datetime import date

import pytest

from mailroom.dates import count_joined, first_monday, in_last_30_days, in_last_days, next_send
from mailroom.subscribers import read_subscribers

# Dates are written as text, like "2026-10-21".
# These came from my predictions in notes/predictions.md.


def test_joined_21_oct_is_in_last_30_days_on_20_nov() -> None:
    assert in_last_30_days("2026-10-21", "2026-11-20") == True


def test_first_monday_of_december_2026_is_7_december() -> None:
    assert first_monday(2026, 12) == "2026-12-07"


def test_joined_21_oct_is_in_last_30_days_when_days_is_passed_in() -> None:
    assert in_last_days("2026-10-21", "2026-11-20", 30) == True


def test_7_subscribers_joined_in_the_last_30_days_of_20_nov() -> None:
    assert count_joined(read_subscribers("data/subscribers.csv", "2026-11-20").subscribers, "2026-11-20", 30) == 7


def test_next_send_after_20_nov_is_7_december() -> None:
    assert next_send("2026-11-20") == "2026-12-07"


def test_next_send_after_7_december_is_4_january() -> None:
    assert next_send("2026-12-07") == "2027-01-04"


# A run date of the wrong kind must crash, not quietly give an answer.
# From notes/predictions.md.


def test_a_real_date_as_the_run_date_crashes_with_type_error() -> None:
    with pytest.raises(TypeError):
        # This call is wrong on purpose: run must be text, and this test proves a date crashes.
        in_last_30_days("2026-10-21", date(2026, 11, 20))  # pyright: ignore[reportArgumentType]


def test_a_run_date_in_the_wrong_text_shape_crashes_with_value_error() -> None:
    with pytest.raises(ValueError):
        in_last_30_days("2026-10-21", "20-11-2026")
