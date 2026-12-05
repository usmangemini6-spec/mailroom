from datetime import date

from mailroom.issue import Issue, load_issue

SUBJECT_LIMIT = 50


def check_subject(issue: Issue) -> list[str]:
    problems: list[str] = []

    if issue.subject is None:
        problems.append("Subject is missing")
    elif issue.subject == "":
        problems.append("Subject is empty")
    elif len(issue.subject) > SUBJECT_LIMIT:
        problems.append("Subject is too long")

    return problems


def check_preview(issue: Issue) -> list[str]:
    problems: list[str] = []

    if issue.preview is None:
        problems.append("Preview is missing")
    elif issue.preview == "":
        problems.append("Preview is empty")
    elif len(issue.preview) > 90:
        problems.append("Preview is too long")

    return problems


def check_greeting(issue: Issue) -> list[str]:
    if not issue.mentions("{{first_name}}"):
        return ["Greeting is missing {{first_name}}"]
    return []


def check_links(issue: Issue) -> list[str]:
    count = len(issue.links)
    if count != 1:
        return ["Issue needs exactly one main link, found " + str(count)]
    return []


def check_footer(issue: Issue) -> list[str]:
    has_reason = False
    has_unsubscribe = False
    for line in issue.body.split("\n"):
        if line.startswith("You're getting this because"):
            has_reason = True
        if "Unsubscribe: {{unsubscribe_url}}" in line:
            has_unsubscribe = True

    if not (has_reason and has_unsubscribe):
        return ["Footer is missing or incomplete"]
    if not footer_is_last_two_lines(issue):
        return ["Footer must be the last two lines of the issue"]
    return []


def footer_is_last_two_lines(issue: Issue) -> bool:
    lines = issue.body.strip().split("\n")
    if len(lines) < 2:
        return False
    reason_line = lines[-2].strip()
    unsubscribe_line = lines[-1].strip()
    return reason_line.startswith("You're getting this because") and "Unsubscribe: {{unsubscribe_url}}" in unsubscribe_line


def check_signoff(issue: Issue) -> list[str]:
    # Without a footer at the end, check_footer already reports the problem.
    if not footer_is_last_two_lines(issue):
        return []

    lines = issue.body.strip().split("\n")
    blank_line = lines[-3].strip() if len(lines) >= 3 else ""
    signoff_line = lines[-4].strip() if len(lines) >= 4 else ""
    if len(lines) >= 4 and blank_line == "" and signoff_line != "" and "http" not in signoff_line:
        return []
    return ["Issue needs a sign-off before the footer"]


def check_issue(issue: Issue) -> list[str]:
    problems: list[str] = []
    problems = problems + check_subject(issue)
    problems = problems + check_preview(issue)
    problems = problems + check_greeting(issue)
    problems = problems + check_links(issue)
    problems = problems + check_footer(issue)
    problems = problems + check_signoff(issue)
    return problems


def check_file(path: str | None) -> list[str]:
    if path is None:
        return ["No issue file given"]

    return check_issue(load_issue(path))


def check_joined_date(joined_on: date, run: str) -> list[str]:
    if joined_on > date.fromisoformat(run):
        return ["joined_on: " + joined_on.isoformat() + " is after the run date " + run]
    return []
