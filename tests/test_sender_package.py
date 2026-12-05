from json import dumps
from collections.abc import Mapping

import pytest
import resend
from resend.http_client import HTTPClient

from mailroom.errors import InputError
from mailroom.sender import check_sent
from mailroom.sender_package import send_email_with_package

# These are my predictions from notes/predictions.md. No test needs the real server.

URL = "http://localhost:4000"


class FakeHTTP(HTTPClient):
    def __init__(self, status: int, body: dict[str, str]) -> None:
        self.status = status
        self.body = body
        self.calls: list[tuple[str, str, dict[str, str], object]] = []

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: dict[str, object] | list[object] | None = None,
        files: dict[str, object] | None = None,
        data: dict[str, str] | None = None,
    ) -> tuple[bytes, int, Mapping[str, str]]:
        self.calls.append((method, url, dict(headers), json))
        return dumps(self.body).encode(), self.status, {"content-type": "application/json"}


class BrokenHTTP(FakeHTTP):
    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: dict[str, object] | list[object] | None = None,
        files: dict[str, object] | None = None,
        data: dict[str, str] | None = None,
    ) -> tuple[bytes, int, Mapping[str, str]]:
        raise RuntimeError("Request failed: no server")


def use(monkeypatch: pytest.MonkeyPatch, client: HTTPClient) -> None:
    monkeypatch.setattr(resend, "default_http_client", client)
    monkeypatch.setattr(resend, "api_url", URL)
    monkeypatch.setattr(resend, "api_key", "re_practice")


def test_a_good_email_gets_an_id(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = FakeHTTP(200, {"id": "abc"})
    use(monkeypatch, fake)
    sent = send_email_with_package(URL, "re_practice", "delivered@resend.dev", "The subject", "The text")
    assert sent.id == "abc"
    method, url, headers, body = fake.calls[0]
    assert (method, url) == ("post", "http://localhost:4000/emails")
    assert headers["Authorization"] == "Bearer re_practice"
    assert body == {"from": "onboarding@resend.dev", "to": "delivered@resend.dev", "subject": "The subject", "text": "The text"}


def test_a_422_shows_the_servers_own_message_and_is_not_retried(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = FakeHTTP(422, {"statusCode": "422", "name": "validation_error", "message": "Missing required field: subject"})
    use(monkeypatch, fake)
    sent = send_email_with_package(URL, "re_practice", "delivered@resend.dev", "", "Text")
    with pytest.raises(InputError, match="The server refused the email: Missing required field: subject"):
        check_sent(sent)
    assert len(fake.calls) == 1


def test_no_connection_says_the_practice_server_is_not_running(monkeypatch: pytest.MonkeyPatch) -> None:
    use(monkeypatch, BrokenHTTP(200, {}))
    with pytest.raises(InputError, match="The practice server is not running at http://localhost:4000"):
        send_email_with_package(URL, "re_practice", "delivered@resend.dev", "Hi", "Text")


def test_the_guards_refuse_before_any_request(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = FakeHTTP(200, {"id": "abc"})
    use(monkeypatch, fake)
    with pytest.raises(InputError):
        send_email_with_package("https://api.resend.com", "re_practice", "delivered@resend.dev", "Hi", "Text")
    with pytest.raises(InputError):
        send_email_with_package(URL, "re_practice", "x@gmail.com", "Hi", "Text")
    assert fake.calls == []
