from dataclasses import dataclass

from mailroom.errors import InputError


@dataclass
class Issue:
    subject: str | None
    preview: str | None
    body: str
    links: list[str]

    def mentions(self, placeholder: str) -> bool:
        return (
            (self.subject is not None and placeholder in self.subject)
            or (self.preview is not None and placeholder in self.preview)
            or placeholder in self.body
        )

    def personalize(self, first_name: str) -> "Issue":
        subject = None
        if self.subject is not None:
            subject = self.subject.replace("{{first_name}}", first_name)
        preview = None
        if self.preview is not None:
            preview = self.preview.replace("{{first_name}}", first_name)
        body = self.body.replace("{{first_name}}", first_name)
        links = [link.replace("{{first_name}}", first_name) for link in self.links]
        return Issue(subject, preview, body, links)


def find_links(text: str) -> list[str]:
    links: list[str] = []
    for part in text.split("](")[1:]:
        if part.startswith("http://") or part.startswith("https://"):
            links.append(part.split(")")[0])
    return links


def parse_issue(text: str) -> Issue:
    subject = None
    preview = None
    body_lines: list[str] = []
    for line in text.split("\n"):
        if subject is None and line.startswith("Subject:"):
            subject = line[len("Subject:"):].strip()
        elif preview is None and line.startswith("Preview:"):
            preview = line[len("Preview:"):].strip()
        else:
            body_lines.append(line)
    return Issue(subject, preview, "\n".join(body_lines), find_links(text))


def load_issue(path: str) -> Issue:
    try:
        file = open(path, encoding="utf-8")
    except FileNotFoundError:
        raise InputError("File not found: " + path)
    text = file.read()
    file.close()
    return parse_issue(text)
