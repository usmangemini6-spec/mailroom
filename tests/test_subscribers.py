from mailroom.subscribers import count_groups, load_subscribers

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
