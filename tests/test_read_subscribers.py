from datetime import date

import pytest
from pydantic import ValidationError

from mailroom.checks import check_joined_date
from mailroom.errors import InputError
from mailroom.subscribers import read_subscribers, to_subscriber

# These are my predictions from notes/predictions.md.

RUN_DATE = "2026-11-20"


def test_new_signups_gives_3_good_subscribers_and_5_problems() -> None:
    result = read_subscribers("data/new-signups.csv", RUN_DATE)
    assert len(result.subscribers) == 3
    assert len(result.problems) == 5


def test_maria_kofi_and_ines_are_the_good_subscribers() -> None:
    result = read_subscribers("data/new-signups.csv", RUN_DATE)
    assert [subscriber.first_name for subscriber in result.subscribers] == ["Maria", "Kofi", "Ines"]


def test_every_problem_has_its_row_and_field() -> None:
    result = read_subscribers("data/new-signups.csv", RUN_DATE)
    found = [(problem.row, problem.field) for problem in result.problems]
    assert found == [(2, "email"), (3, "consent"), (5, "joined_on"), (6, "email"), (7, "joined_on")]


def test_kofis_gift_buyers_is_stored_as_gift_buyers() -> None:
    result = read_subscribers("data/new-signups.csv", RUN_DATE)
    kofi = [subscriber for subscriber in result.subscribers if subscriber.first_name == "Kofi"][0]
    assert kofi.group == "gift-buyers"


def test_a_group_that_is_not_one_of_the_three_is_still_rejected() -> None:
    parts = ["Kofi", "Mensah", "kofi.mensah@example.com", "Gift Shoppers", "2026-11-05", "waitlist form"]
    with pytest.raises(ValidationError, match="group"):
        to_subscriber(parts)


def test_an_email_not_at_example_com_is_rejected_by_the_model() -> None:
    parts = ["Sara", "Ali", "sara.ali@gmail.com", "gift-buyers", "2026-11-06", "waitlist form"]
    with pytest.raises(ValidationError, match="email"):
        to_subscriber(parts)


def test_a_date_after_the_run_date_is_a_problem() -> None:
    problems = check_joined_date(date(2027, 1, 15), RUN_DATE)
    assert len(problems) == 1
    assert "joined_on" in problems[0]


def test_a_date_on_the_run_date_is_fine() -> None:
    assert check_joined_date(date(2026, 11, 20), RUN_DATE) == []


def test_a_missing_file_stops_everything_with_one_sentence() -> None:
    with pytest.raises(InputError, match="no-such-file.csv"):
        read_subscribers("no-such-file.csv", RUN_DATE)


def test_wrong_columns_in_the_header_stop_everything_with_one_sentence() -> None:
    with pytest.raises(InputError, match="columns"):
        read_subscribers("tests/wrong-columns.csv", RUN_DATE)


def test_one_row_with_the_wrong_number_of_values_is_only_a_problem() -> None:
    result = read_subscribers("tests/short-row.csv", RUN_DATE)
    assert len(result.subscribers) == 1
    assert [(problem.row, problem.field) for problem in result.problems] == [(2, "columns")]


def test_a_row_with_two_problems_reports_both() -> None:
    result = read_subscribers("tests/two-problems.csv", RUN_DATE)
    assert result.subscribers == []
    assert [(problem.row, problem.field) for problem in result.problems] == [(1, "email"), (1, "joined_on")]
