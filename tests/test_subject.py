from mailroom.checks import check_subject
from mailroom.issue import parse_issue

# These are my predictions from notes/predictions.md.
# An issue starts with a line like "Subject: The Steep Club opens Monday".


def test_a_short_subject_has_no_problems() -> None:
    assert check_subject(parse_issue("Subject: The Steep Club opens Monday\n\nHi {{first_name}},")) == []


def test_a_subject_of_exactly_50_characters_has_no_problems() -> None:
    assert check_subject(parse_issue("Subject: Your Steep Club box ships on Monday with new teas.\n\nHi")) == []


def test_a_subject_of_51_characters_is_too_long() -> None:
    problems = check_subject(parse_issue("Subject: Your Steep Club box ships on Monday with fresh teas\n\nHi"))
    assert len(problems) == 1
    assert "too long" in problems[0]


def test_an_empty_subject_is_a_problem() -> None:
    problems = check_subject(parse_issue("Subject:\n\nHi"))
    assert len(problems) == 1
    assert "empty" in problems[0]


def test_a_subject_of_only_spaces_is_empty() -> None:
    problems = check_subject(parse_issue("Subject:     \n\nHi"))
    assert len(problems) == 1
    assert "empty" in problems[0]


def test_an_issue_with_no_subject_line_has_a_missing_subject() -> None:
    problems = check_subject(parse_issue("Hi {{first_name}},\n\nYou joined our waitlist."))
    assert len(problems) == 1
    assert "missing" in problems[0]


# The limit counts characters, not bytes. 👍🏽 is two characters.
THUMBS_UP = "\U0001F44D\U0001F3FD"


def test_a_subject_with_an_emoji_counts_characters_not_bytes() -> None:
    subject = THUMBS_UP + " Thanks for joining"
    assert len(subject) == 21
    assert check_subject(parse_issue("Subject: " + subject + "\n\nHi")) == []


def test_a_subject_of_51_characters_with_an_emoji_is_too_long() -> None:
    subject = THUMBS_UP + " " + "x" * 48
    assert len(subject) == 51
    problems = check_subject(parse_issue("Subject: " + subject + "\n\nHi"))
    assert len(problems) == 1
    assert "too long" in problems[0]
