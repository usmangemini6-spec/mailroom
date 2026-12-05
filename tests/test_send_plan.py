import json
from pathlib import Path

from mailroom.plan import make_plan

# These are my predictions from notes/predictions.md.

RUN_DATE = "2026-12-07"
ISSUE = "issues/issue-01.md"
SUBSCRIBERS = "data/subscribers.csv"


def test_the_plan_has_24_entries(tmp_path: Path) -> None:
    out = tmp_path / "plan.json"
    assert make_plan(ISSUE, SUBSCRIBERS, RUN_DATE, str(out)) == []
    plan = json.loads(out.read_text(encoding="utf-8"))
    assert len(plan["entries"]) == 24


def test_the_first_entry_is_to_ayesha_and_says_hi_ayesha(tmp_path: Path) -> None:
    out = tmp_path / "plan.json"
    make_plan(ISSUE, SUBSCRIBERS, RUN_DATE, str(out))
    first = json.loads(out.read_text(encoding="utf-8"))["entries"][0]
    assert first["to"] == "ayesha.khan@example.com"
    assert "Hi Ayesha" in first["text"]


def test_an_issue_that_fails_the_check_writes_no_plan(tmp_path: Path) -> None:
    out = tmp_path / "plan.json"
    problems = make_plan("tests/bad-issue.md", SUBSCRIBERS, RUN_DATE, str(out))
    assert len(problems) == 2
    assert not out.exists()


def test_every_placeholder_is_filled(tmp_path: Path) -> None:
    out = tmp_path / "plan.json"
    make_plan(ISSUE, SUBSCRIBERS, RUN_DATE, str(out))
    entries = json.loads(out.read_text(encoding="utf-8"))["entries"]
    for entry in entries:
        assert "{{" not in entry["subject"]
        assert "{{" not in entry["text"]
    assert "12 Leaf Lane, Portland, OR 97201" in entries[0]["text"]
    assert "https://kettlebird.example/unsubscribe" in entries[0]["text"]


def test_each_entry_has_to_subject_and_text(tmp_path: Path) -> None:
    out = tmp_path / "plan.json"
    make_plan(ISSUE, SUBSCRIBERS, RUN_DATE, str(out))
    first = json.loads(out.read_text(encoding="utf-8"))["entries"][0]
    assert sorted(first.keys()) == ["subject", "text", "to"]
    assert first["subject"] == "The Steep Club opens Monday"


def test_the_plan_records_the_run_date(tmp_path: Path) -> None:
    out = tmp_path / "plan.json"
    make_plan(ISSUE, SUBSCRIBERS, RUN_DATE, str(out))
    assert json.loads(out.read_text(encoding="utf-8"))["run_date"] == "2026-12-07"
