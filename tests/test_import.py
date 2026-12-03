import pytest
from pydantic import ValidationError

from mailroom.subscribers import import_subscribers, to_subscriber

# These are my predictions from notes/predictions.md.


def test_maria_kofi_sara_tom_and_ines_are_accepted() -> None:
    results = import_subscribers("data/new-signups.csv")
    accepted = [row.name for row in results if row.problems == []]
    assert accepted == ["Maria Lopez", "Kofi Mensah", "Sara Ali", "Tom Lee", "Ines Costa"]


def test_omar_lena_and_hana_are_rejected() -> None:
    results = import_subscribers("data/new-signups.csv")
    rejected = [row.name for row in results if row.problems != []]
    assert rejected == ["Omar Farooq", "Lena Weber", "Hana Sato"]


def test_each_rejected_row_says_which_field_was_wrong() -> None:
    results = import_subscribers("data/new-signups.csv")
    reasons = {row.name: " ".join(row.problems) for row in results if row.problems != []}
    assert "email" in reasons["Omar Farooq"]
    assert "consent" in reasons["Lena Weber"]
    assert "joined_on" in reasons["Hana Sato"]


def test_kofis_gift_buyers_is_stored_as_gift_buyers() -> None:
    results = import_subscribers("data/new-signups.csv")
    kofi = [row for row in results if row.name == "Kofi Mensah"][0]
    assert kofi.subscriber is not None
    assert kofi.subscriber.group == "gift-buyers"


def test_a_group_that_is_not_one_of_the_three_is_still_rejected() -> None:
    parts = ["Kofi", "Mensah", "kofi.mensah@example.com", "Gift Shoppers", "2026-11-05", "waitlist form"]
    with pytest.raises(ValidationError, match="group"):
        to_subscriber(parts)
