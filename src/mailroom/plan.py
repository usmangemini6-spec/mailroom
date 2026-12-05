import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from mailroom.checks import SUBJECT_LIMIT, check_file
from mailroom.issue import load_issue
from mailroom.subscribers import Subscriber, describe_problem, read_subscribers

COMPANY_ADDRESS = "12 Leaf Lane, Portland, OR 97201"
UNSUBSCRIBE_URL = "https://kettlebird.example/unsubscribe"


class PlanEntry(BaseModel):
    to: str
    subject: str = Field(max_length=SUBJECT_LIMIT)
    text: str


class Plan(BaseModel):
    run_date: str
    entries: list[PlanEntry]


def check_plan(path: str) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    try:
        Plan.model_validate_json(text)
    except ValidationError as error:
        problems: list[str] = []
        for detail in error.errors():
            place = detail["loc"]
            if len(place) >= 3 and place[0] == "entries":
                label = "Entry " + str(int(place[1]) + 1) + ": " + str(place[2])
            else:
                label = "Plan: " + ".".join(str(part) for part in place)
            problems.append(label + ": " + detail["msg"])
        return problems
    return []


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


def load_plan(path: str) -> Plan:
    return Plan.model_validate_json(Path(path).read_text(encoding="utf-8"))
