from mailroom.checks import check_issue
from mailroom.issue import parse_issue

# These are my predictions from notes/predictions.md.

FOOTER = """You're getting this because you joined the Kettlebird Tea waitlist.
Kettlebird Tea, {{company_address}} · Unsubscribe: {{unsubscribe_url}}
"""

GOOD_ISSUE = """Subject: The Steep Club opens Monday
Preview: Your first box is on us. Pick your teas, skip any month, cancel in two clicks.

Hi {{first_name}},

On Monday, The Steep Club opens.

[Join The Steep Club](https://kettlebird.example/steep-club)

Steep well,
The Kettlebird Tea team

""" + FOOTER


def test_a_footer_at_the_end_has_no_problems() -> None:
    assert check_issue(parse_issue(GOOD_ISSUE)) == []


def test_a_footer_at_the_very_top_is_one_problem() -> None:
    body = GOOD_ISSUE.replace(FOOTER, "")
    lines = body.split("\n")
    text = "\n".join(lines[:2]) + "\n" + FOOTER + "\n" + "\n".join(lines[2:])
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "Footer" in problems[0]


def test_footer_lines_separated_by_other_text_are_one_problem() -> None:
    text = GOOD_ISSUE.replace(
        "waitlist.\nKettlebird Tea",
        "waitlist.\nSome other text in between.\nKettlebird Tea",
    )
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "Footer" in problems[0]


def test_a_footer_straight_after_the_link_line_has_no_sign_off() -> None:
    text = GOOD_ISSUE.replace("Steep well,\nThe Kettlebird Tea team\n\n", "")
    problems = check_issue(parse_issue(text))
    assert len(problems) == 1
    assert "sign-off" in problems[0]
