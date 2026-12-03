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
