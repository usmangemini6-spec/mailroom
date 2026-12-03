from dataclasses import dataclass


@dataclass
class Subscriber:
    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: str
    consent: str

    @property
    def full_name(self) -> str:
        first = self.first_name.strip()
        last = self.last_name.strip()
        if last == "":
            return first
        if first == "":
            return last
        return last + ", " + first


def load_subscribers(path: str) -> list[Subscriber]:
    file = open(path, encoding="utf-8")
    lines = file.readlines()
    file.close()

    subscribers: list[Subscriber] = []
    for line in lines[1:]:
        parts = line.strip().split(",")
        subscribers.append(Subscriber(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5]))
    return subscribers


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
