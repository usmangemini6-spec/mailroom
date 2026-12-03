from mailroom.checks import check_file

# My prediction: reading an issue file gives the same answers as checking its text.
# tests/bad-issue.md has no greeting and no footer, so it has two problems.


def test_issue_01_file_has_no_problems() -> None:
    assert check_file("issues/issue-01.md") == []


def test_a_file_with_no_greeting_and_no_footer_has_two_problems() -> None:
    assert len(check_file("tests/bad-issue.md")) == 2


def test_no_file_given_is_one_problem_not_a_crash() -> None:
    assert check_file(None) == ["No issue file given"]
