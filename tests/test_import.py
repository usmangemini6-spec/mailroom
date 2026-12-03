from mailroom.subscribers import import_subscribers

# These are my predictions from notes/predictions.md.


def test_maria_sara_tom_and_ines_are_accepted() -> None:
    results = import_subscribers("data/new-signups.csv")
    accepted = [row.name for row in results if row.problems == []]
    assert accepted == ["Maria Lopez", "Sara Ali", "Tom Lee", "Ines Costa"]


def test_omar_lena_kofi_and_hana_are_rejected() -> None:
    results = import_subscribers("data/new-signups.csv")
    rejected = [row.name for row in results if row.problems != []]
    assert rejected == ["Omar Farooq", "Lena Weber", "Kofi Mensah", "Hana Sato"]


def test_each_rejected_row_says_which_field_was_wrong() -> None:
    results = import_subscribers("data/new-signups.csv")
    reasons = {row.name: " ".join(row.problems) for row in results if row.problems != []}
    assert "email" in reasons["Omar Farooq"]
    assert "consent" in reasons["Lena Weber"]
    assert "group" in reasons["Kofi Mensah"]
    assert "joined_on" in reasons["Hana Sato"]
