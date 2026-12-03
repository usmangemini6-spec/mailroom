from datetime import date

import pytest
from pydantic import ValidationError

from mailroom.checks import check_joined_date
from mailroom.subscribers import import_subscribers, to_subscriber

# These are my predictions from notes/predictions.md.

RUN_DATE = "2026-11-20"


def test_maria_kofi_and_ines_are_accepted() -> None:
    results = import_subscribers("data/new-signups.csv", RUN_DATE)
    accepted = [row.name for row in results if row.problems == []]
    assert accepted == ["Maria Lopez", "Kofi Mensah", "Ines Costa"]


def test_omar_lena_hana_sara_and_tom_are_rejected() -> None:
    results = import_subscribers("data/new-signups.csv", RUN_DATE)
    rejected = [row.name for row in results if row.problems != []]
    assert rejected == ["Omar Farooq", "Lena Weber", "Hana Sato", "Sara Ali", "Tom Lee"]


def test_each_rejected_row_says_which_field_was_wrong() -> None:
    results = import_subscribers("data/new-signups.csv", RUN_DATE)
    reasons = {row.name: " ".join(row.problems) for row in results if row.problems != []}
    assert "email" in reasons["Omar Farooq"]
    assert "consent" in reasons["Lena Weber"]
    assert "joined_on" in reasons["Hana Sato"]
    assert "email" in reasons["Sara Ali"]
    assert "joined_on" in reasons["Tom Lee"]


def test_kofis_gift_buyers_is_stored_as_gift_buyers() -> None:
    results = import_subscribers("data/new-signups.csv", RUN_DATE)
    kofi = [row for row in results if row.name == "Kofi Mensah"][0]
    assert kofi.subscriber is not None
    assert kofi.subscriber.group == "gift-buyers"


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
