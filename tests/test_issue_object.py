from mailroom.issue import load_issue

# These are my predictions from notes/predictions.md.


def test_issue_01_has_one_link() -> None:
    issue = load_issue("issues/issue-01.md")
    assert issue.links == ["https://kettlebird.example/steep-club"]


def test_personalize_puts_the_name_where_first_name_was() -> None:
    personal = load_issue("issues/issue-01.md").personalize("Ayesha")
    assert "Hi Ayesha," in personal.body
    assert "{{first_name}}" not in personal.body


def test_personalize_leaves_unsubscribe_url_as_it_is() -> None:
    personal = load_issue("issues/issue-01.md").personalize("Ayesha")
    assert "{{unsubscribe_url}}" in personal.body
