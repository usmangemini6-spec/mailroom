from mailroom.subscribers import Subscriber, count_groups, load_subscribers

# These came from my prediction in notes/predictions.md.


def test_there_are_24_subscribers_in_total() -> None:
    assert count_groups(load_subscribers("data/subscribers.csv"))["total"] == 24


def test_daily_drinkers_has_8_subscribers() -> None:
    assert count_groups(load_subscribers("data/subscribers.csv"))["daily-drinkers"] == 8


def test_tea_curious_has_8_subscribers() -> None:
    assert count_groups(load_subscribers("data/subscribers.csv"))["tea-curious"] == 8


def test_gift_buyers_has_8_subscribers() -> None:
    assert count_groups(load_subscribers("data/subscribers.csv"))["gift-buyers"] == 8


def test_the_first_row_of_the_file_loads_as_ayesha() -> None:
    subscribers = load_subscribers("data/subscribers.csv")
    assert subscribers[0].first_name == "Ayesha"


def test_full_name_puts_the_last_name_first() -> None:
    subscriber = load_subscribers("data/subscribers.csv")[0]
    assert subscriber.full_name == "Khan, Ayesha"


def test_full_name_with_an_empty_last_name_is_just_the_first_name() -> None:
    subscriber = Subscriber("Ayesha", "", "ayesha@example.com", "tea-curious", "2026-09-14", "waitlist form")
    assert subscriber.full_name == "Ayesha"


def test_full_name_with_a_last_name_of_only_spaces_is_just_the_first_name() -> None:
    subscriber = Subscriber("Ayesha", "   ", "ayesha@example.com", "tea-curious", "2026-09-14", "waitlist form")
    assert subscriber.full_name == "Ayesha"


def test_full_name_with_an_empty_first_name_is_just_the_last_name() -> None:
    subscriber = Subscriber("", "Khan", "khan@example.com", "tea-curious", "2026-09-14", "waitlist form")
    assert subscriber.full_name == "Khan"


def test_full_name_with_a_first_name_of_only_spaces_is_just_the_last_name() -> None:
    subscriber = Subscriber("   ", "Khan", "khan@example.com", "tea-curious", "2026-09-14", "waitlist form")
    assert subscriber.full_name == "Khan"


def test_full_name_with_both_names_empty_is_empty_text() -> None:
    subscriber = Subscriber("", "", "nobody@example.com", "tea-curious", "2026-09-14", "waitlist form")
    assert subscriber.full_name == ""
