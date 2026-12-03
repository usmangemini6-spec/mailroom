from datetime import date

from mailroom.subscribers import Subscriber, count_groups, read_subscribers

# These came from my prediction in notes/predictions.md.


def test_there_are_24_subscribers_in_total() -> None:
    assert count_groups(read_subscribers("data/subscribers.csv", "2026-11-20").subscribers)["total"] == 24


def test_daily_drinkers_has_8_subscribers() -> None:
    assert count_groups(read_subscribers("data/subscribers.csv", "2026-11-20").subscribers)["daily-drinkers"] == 8


def test_tea_curious_has_8_subscribers() -> None:
    assert count_groups(read_subscribers("data/subscribers.csv", "2026-11-20").subscribers)["tea-curious"] == 8


def test_gift_buyers_has_8_subscribers() -> None:
    assert count_groups(read_subscribers("data/subscribers.csv", "2026-11-20").subscribers)["gift-buyers"] == 8


def test_the_first_row_of_the_file_loads_as_ayesha() -> None:
    subscribers = read_subscribers("data/subscribers.csv", "2026-11-20").subscribers
    assert subscribers[0].first_name == "Ayesha"


def test_full_name_puts_the_last_name_first() -> None:
    subscriber = read_subscribers("data/subscribers.csv", "2026-11-20").subscribers[0]
    assert subscriber.full_name == "Khan, Ayesha"


def test_full_name_with_an_empty_last_name_is_just_the_first_name() -> None:
    subscriber = Subscriber(first_name="Ayesha", last_name="", email="ayesha@example.com", group="tea-curious", joined_on=date(2026, 9, 14), consent="waitlist form")
    assert subscriber.full_name == "Ayesha"


def test_full_name_with_a_last_name_of_only_spaces_is_just_the_first_name() -> None:
    subscriber = Subscriber(first_name="Ayesha", last_name="   ", email="ayesha@example.com", group="tea-curious", joined_on=date(2026, 9, 14), consent="waitlist form")
    assert subscriber.full_name == "Ayesha"


def test_full_name_with_an_empty_first_name_is_just_the_last_name() -> None:
    subscriber = Subscriber(first_name="", last_name="Khan", email="khan@example.com", group="tea-curious", joined_on=date(2026, 9, 14), consent="waitlist form")
    assert subscriber.full_name == "Khan"


def test_full_name_with_a_first_name_of_only_spaces_is_just_the_last_name() -> None:
    subscriber = Subscriber(first_name="   ", last_name="Khan", email="khan@example.com", group="tea-curious", joined_on=date(2026, 9, 14), consent="waitlist form")
    assert subscriber.full_name == "Khan"


def test_full_name_with_both_names_empty_is_empty_text() -> None:
    subscriber = Subscriber(first_name="", last_name="", email="nobody@example.com", group="tea-curious", joined_on=date(2026, 9, 14), consent="waitlist form")
    assert subscriber.full_name == ""
