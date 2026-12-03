from mailroom.checks import check_issue
from mailroom.issue import parse_issue

# These are my predictions from notes/predictions.md.

GOOD_ISSUE = """Subject: The Steep Club opens Monday
Preview: Your first box is on us. Pick your teas, skip any month, cancel in two clicks.

Hi {{first_name}},

On Monday, The Steep Club opens.

[Join The Steep Club](https://kettlebird.example/steep-club)

Steep well,
The Kettlebird Tea team

You're getting this because you joined the Kettlebird Tea waitlist.
Kettlebird Tea, {{company_address}} · Unsubscribe: {{unsubscribe_url}}
"""


def test_issue_01_has_no_problems() -> None:
    text = open("issues/issue-01.md", encoding="utf-8").read()
    assert check_issue(parse_issue(text)) == []


def test_a_preview_of_91_characters_is_too_long() -> None:
    long_preview = "Your first box is on us. Pick your teas, skip any month, cancel in two clicks, any time ok."
    assert len(long_preview) == 91
    text = GOOD_ISSUE.replace(
        "Your first box is on us. Pick your teas, skip any month, cancel in two clicks.",
        long_preview,
    )
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "Preview" in problems[0]


def test_a_body_without_first_name_is_a_problem() -> None:
    text = GOOD_ISSUE.replace("Hi {{first_name}},", "Hi there,")
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "first_name" in problems[0]


def test_two_links_are_one_problem() -> None:
    text = GOOD_ISSUE.replace(
        "Steep well,",
        "[Read more](http://kettlebird.example/more)\n\nSteep well,",
    )
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "link" in problems[0]


def test_a_link_starting_http_counts_as_the_one_link() -> None:
    text = GOOD_ISSUE.replace("https://", "http://")
    assert check_issue(parse_issue(text)) == []


def test_no_footer_and_no_greeting_are_two_problems() -> None:
    text = """Subject: The Steep Club opens Monday
Preview: Your first box is on us. Pick your teas, skip any month, cancel in two clicks.

On Monday, The Steep Club opens.

[Join The Steep Club](https://kettlebird.example/steep-club)

Steep well,
The Kettlebird Tea team
"""
    assert len(check_issue(parse_issue(text))) == 2


# My assumption, not one of the user's cases: a missing Preview line is one problem.
def test_a_missing_preview_line_is_one_problem() -> None:
    text = GOOD_ISSUE.replace(
        "Preview: Your first box is on us. Pick your teas, skip any month, cancel in two clicks.\n",
        "",
    )
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "Preview" in problems[0]
