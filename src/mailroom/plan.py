import json
from pathlib import Path

from mailroom.checks import check_file
from mailroom.issue import load_issue
from mailroom.subscribers import Subscriber, describe_problem, read_subscribers

COMPANY_ADDRESS = "12 Leaf Lane, Portland, OR 97201"
UNSUBSCRIBE_URL = "https://kettlebird.example/unsubscribe"


def make_entry(subscriber: Subscriber, subject: str, body: str) -> dict[str, str]:
    text = body.replace("{{first_name}}", subscriber.first_name)
    text = text.replace("{{company_address}}", COMPANY_ADDRESS)
    text = text.replace("{{unsubscribe_url}}", UNSUBSCRIBE_URL)
    return {
        "to": subscriber.email,
        "subject": subject.replace("{{first_name}}", subscriber.first_name),
        "text": text.strip(),
    }


def make_plan(issue_path: str, subscribers_path: str, run: str, out_path: str) -> list[str]:
    problems = check_file(issue_path)
    result = read_subscribers(subscribers_path, run)
    problems = problems + [describe_problem(problem) for problem in result.problems]
    if problems:
        return problems

    issue = load_issue(issue_path)
    subject = issue.subject or ""
    entries = [make_entry(subscriber, subject, issue.body) for subscriber in result.subscribers]

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"run_date": run, "entries": entries}, indent=2), encoding="utf-8")
    return []
