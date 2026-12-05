import json
from pathlib import Path

from mailroom.plan import check_plan, make_plan

# These are my predictions from notes/predictions.md.


def write_plan(path: Path, subjects: list[str]) -> str:
    entries = [{"to": "ayesha.khan@example.com", "subject": subject, "text": "Hi Ayesha"} for subject in subjects]
    path.write_text(json.dumps({"run_date": "2026-12-07", "entries": entries}), encoding="utf-8")
    return str(path)


def test_a_plan_made_by_send_passes_the_check(tmp_path: Path) -> None:
    out = str(tmp_path / "plan.json")
    make_plan("issues/issue-01.md", "data/subscribers.csv", "2026-12-07", out)
    assert check_plan(out) == []


def test_a_subject_of_51_characters_fails_and_names_its_entry(tmp_path: Path) -> None:
    path = write_plan(tmp_path / "plan.json", ["Short subject", "x" * 51])
    problems = check_plan(path)
    assert len(problems) == 1
    assert problems[0].startswith("Entry 2: subject: ")


def test_a_subject_of_exactly_50_characters_passes(tmp_path: Path) -> None:
    path = write_plan(tmp_path / "plan.json", ["x" * 50])
    assert check_plan(path) == []


def test_every_bad_entry_is_reported_not_only_the_first(tmp_path: Path) -> None:
    path = write_plan(tmp_path / "plan.json", ["x" * 51, "Fine", "y" * 60])
    problems = check_plan(path)
    assert len(problems) == 2
    assert problems[0].startswith("Entry 1: subject: ")
    assert problems[1].startswith("Entry 3: subject: ")
