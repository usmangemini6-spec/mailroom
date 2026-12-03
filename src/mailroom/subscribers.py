from dataclasses import dataclass
from datetime import date
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

from mailroom.checks import check_joined_date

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
class ImportRow:
    number: int
    name: str
    subscriber: Subscriber | None
    problems: list[str]


def read_lines(path: str) -> list[str]:
    file = open(path, encoding="utf-8")
    lines = file.readlines()
    file.close()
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


def load_subscribers(path: str) -> list[Subscriber]:
    subscribers: list[Subscriber] = []
    for line in read_lines(path):
        subscribers.append(to_subscriber(line.strip().split(",")))
    return subscribers


def import_subscribers(path: str, run: str) -> list[ImportRow]:
    results: list[ImportRow] = []
    number = 0
    for line in read_lines(path):
        number = number + 1
        parts = line.strip().split(",")
        if len(parts) != len(COLUMNS):
            problem = "row has " + str(len(parts)) + " columns, expected " + str(len(COLUMNS))
            results.append(ImportRow(number, line.strip(), None, [problem]))
            continue

        name = parts[0] + " " + parts[1]
        try:
            subscriber = to_subscriber(parts)
        except ValidationError as error:
            problems: list[str] = []
            for detail in error.errors():
                field = ".".join(str(place) for place in detail["loc"])
                problems.append(field + ": " + detail["msg"])
            results.append(ImportRow(number, name, None, problems))
        else:
            late = check_joined_date(subscriber.joined_on, run)
            if late:
                results.append(ImportRow(number, name, None, late))
            else:
                results.append(ImportRow(number, name, subscriber, []))
    return results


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
