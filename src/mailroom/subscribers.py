from dataclasses import dataclass
from datetime import date
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

from mailroom.checks import check_joined_date
from mailroom.errors import InputError

COLUMNS = ["first_name", "last_name", "email", "group", "joined_on", "consent"]


class Subscriber(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    group: Literal["tea-curious", "gift-buyers", "daily-drinkers"]
    joined_on: date
    consent: str = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def only_example_com(cls, value: str) -> str:
        if not value.endswith("@example.com"):
            raise ValueError("email must be at @example.com")
        return value

    @field_validator("group", mode="before")
    @classmethod
    def tidy_group(cls, value: str) -> str:
        return value.strip().lower().replace(" ", "-")

    @property
    def full_name(self) -> str:
        first = self.first_name.strip()
        last = self.last_name.strip()
        if last == "":
            return first
        if first == "":
            return last
        return last + ", " + first


@dataclass
class Problem:
    row: int
    field: str
    message: str


@dataclass
class ReadResult:
    subscribers: list[Subscriber]
    problems: list[Problem]


def describe_problem(problem: Problem) -> str:
    return "Row " + str(problem.row) + ": " + problem.field + ": " + problem.message


def read_lines(path: str) -> list[str]:
    try:
        file = open(path, encoding="utf-8")
    except FileNotFoundError:
        raise InputError("File not found: " + path)
    lines = file.readlines()
    file.close()

    header = ",".join(COLUMNS)
    if len(lines) == 0 or lines[0].strip() != header:
        raise InputError("Wrong columns in " + path + ": the first line must be " + header)
    return lines[1:]


def to_subscriber(parts: list[str]) -> Subscriber:
    values = {
        "first_name": parts[0],
        "last_name": parts[1],
        "email": parts[2],
        "group": parts[3],
        "joined_on": parts[4],
        "consent": parts[5],
    }
    return Subscriber.model_validate(values)


def late_problems(number: int, joined_on: date, run: str) -> list[Problem]:
    problems: list[Problem] = []
    for text in check_joined_date(joined_on, run):
        field, message = text.split(": ", 1)
        problems.append(Problem(number, field, message))
    return problems


def read_subscribers(path: str, run: str) -> ReadResult:
    subscribers: list[Subscriber] = []
    problems: list[Problem] = []
    number = 0
    for line in read_lines(path):
        number = number + 1
        parts = line.strip().split(",")
        if len(parts) != len(COLUMNS):
            message = "row has " + str(len(parts)) + " values, expected " + str(len(COLUMNS))
            problems.append(Problem(number, "columns", message))
            continue

        try:
            subscriber = to_subscriber(parts)
        except ValidationError as error:
            failed: list[str] = []
            for detail in error.errors():
                field = ".".join(str(place) for place in detail["loc"])
                failed.append(field)
                problems.append(Problem(number, field, detail["msg"]))
            if "joined_on" not in failed:
                try:
                    problems = problems + late_problems(number, date.fromisoformat(parts[4]), run)
                except ValueError:
                    pass
            continue

        late = late_problems(number, subscriber.joined_on, run)
        if late:
            problems = problems + late
        else:
            subscribers.append(subscriber)
    return ReadResult(subscribers, problems)


def count_groups(subscribers: list[Subscriber]) -> dict[str, int]:
    counts = {"total": 0}
    for subscriber in subscribers:
        group = subscriber.group
        counts["total"] = counts["total"] + 1
        if group in counts:
            counts[group] = counts[group] + 1
        else:
            counts[group] = 1
    return counts
