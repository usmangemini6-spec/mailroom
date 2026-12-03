def check_subject(issue_text):
    problems = []

    subject = None
    for line in issue_text.split("\n"):
        if line.startswith("Subject:"):
            subject = line[len("Subject:"):].strip()
            break

    if subject is None:
        problems.append("Subject is missing")
    elif subject == "":
        problems.append("Subject is empty")
    elif len(subject) > 50:
        problems.append("Subject is too long")

    return problems


def check_preview(issue_text):
    problems = []

    preview = None
    for line in issue_text.split("\n"):
        if line.startswith("Preview:"):
            preview = line[len("Preview:"):].strip()
            break

    if preview is None:
        problems.append("Preview is missing")
    elif preview == "":
        problems.append("Preview is empty")
    elif len(preview) > 90:
        problems.append("Preview is too long")

    return problems


def check_greeting(issue_text):
    if "{{first_name}}" not in issue_text:
        return ["Greeting is missing {{first_name}}"]
    return []


def check_links(issue_text):
    count = issue_text.count("](http://") + issue_text.count("](https://")
    if count != 1:
        return ["Issue needs exactly one main link, found " + str(count)]
    return []


def check_footer(issue_text):
    has_reason = False
    has_unsubscribe = False
    for line in issue_text.split("\n"):
        if line.startswith("You're getting this because"):
            has_reason = True
        if "Unsubscribe: {{unsubscribe_url}}" in line:
            has_unsubscribe = True

    if not (has_reason and has_unsubscribe):
        return ["Footer is missing or incomplete"]
    if not footer_is_last_two_lines(issue_text):
        return ["Footer must be the last two lines of the issue"]
    return []


def footer_is_last_two_lines(issue_text):
    lines = issue_text.strip().split("\n")
    if len(lines) < 2:
        return False
    reason_line = lines[-2].strip()
    unsubscribe_line = lines[-1].strip()
    return reason_line.startswith("You're getting this because") and "Unsubscribe: {{unsubscribe_url}}" in unsubscribe_line


def check_signoff(issue_text):
    # Without a footer at the end, check_footer already reports the problem.
    if not footer_is_last_two_lines(issue_text):
        return []

    lines = issue_text.strip().split("\n")
    blank_line = lines[-3].strip() if len(lines) >= 3 else ""
    signoff_line = lines[-4].strip() if len(lines) >= 4 else ""
    if len(lines) >= 4 and blank_line == "" and signoff_line != "" and "http" not in signoff_line:
        return []
    return ["Issue needs a sign-off before the footer"]


def check_issue(issue_text):
    problems = []
    problems = problems + check_subject(issue_text)
    problems = problems + check_preview(issue_text)
    problems = problems + check_greeting(issue_text)
    problems = problems + check_links(issue_text)
    problems = problems + check_footer(issue_text)
    problems = problems + check_signoff(issue_text)
    return problems


def check_file(path):
    if path is None:
        return ["No issue file given"]

    file = open(path, encoding="utf-8")
    text = file.read()
    file.close()
    return check_issue(text)
