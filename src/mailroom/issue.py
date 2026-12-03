from mailroom.checks import check_issue


def check_file(path: str | None) -> list[str]:
    if path is None:
        return ["No issue file given"]

    file = open(path, encoding="utf-8")
    text = file.read()
    file.close()
    return check_issue(text)
