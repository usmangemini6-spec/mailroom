import json

import httpx
import pytest

from mailroom.errors import InputError
from mailroom.sender import check_recipient, check_sent, check_server, email_status, fetch_email, send_email

# These are my predictions from notes/predictions.md. No test needs the real server.

URL = "http://localhost:4000"


def fake_server(requests: list[httpx.Request], status: int, reply: dict[str, str]) -> httpx.Client:
    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(status, json=reply)

    return httpx.Client(transport=httpx.MockTransport(answer))


def test_localhost_addresses_are_allowed() -> None:
    check_server("http://localhost:4000")
    check_server("http://127.0.0.1:4000")


def test_a_real_server_address_is_refused() -> None:
    with pytest.raises(InputError):
        check_server("https://api.resend.com")


def test_an_address_that_only_starts_with_localhost_is_refused() -> None:
    with pytest.raises(InputError):
        check_server("http://localhost.evil.com:4000")


def test_recipients_at_example_com_and_resend_dev_are_allowed() -> None:
    check_recipient("ayesha.khan@example.com")
    check_recipient("delivered@resend.dev")


def test_a_recipient_at_gmail_is_refused() -> None:
    with pytest.raises(InputError):
        check_recipient("x@gmail.com")


def test_a_recipient_that_only_starts_like_example_com_is_refused() -> None:
    with pytest.raises(InputError):
        check_recipient("x@example.com.evil.com")


def test_a_refused_send_never_reaches_the_server() -> None:
    requests: list[httpx.Request] = []
    client = fake_server(requests, 200, {"id": "abc"})
    with pytest.raises(InputError):
        send_email(client, "https://api.resend.com", "re_practice", "delivered@resend.dev", "Hi", "Text")
    with pytest.raises(InputError):
        send_email(client, URL, "re_practice", "x@gmail.com", "Hi", "Text")
    assert requests == []


def test_the_post_goes_to_emails_with_the_key_and_the_four_fields() -> None:
    requests: list[httpx.Request] = []
    client = fake_server(requests, 200, {"id": "abc"})
    send_email(client, URL, "re_practice", "delivered@resend.dev", "The subject", "The text")
    request = requests[0]
    assert request.method == "POST"
    assert request.url.path == "/emails"
    assert request.headers["Authorization"] == "Bearer re_practice"
    assert json.loads(request.content) == {
        "from": "onboarding@resend.dev",
        "to": "delivered@resend.dev",
        "subject": "The subject",
        "text": "The text",
    }


def test_the_status_code_and_the_id_come_back() -> None:
    client = fake_server([], 200, {"id": "abc"})
    sent = send_email(client, URL, "re_practice", "delivered@resend.dev", "Hi", "Text")
    assert sent.status_code == 200
    assert sent.id == "abc"


def test_a_reply_without_an_id_gives_no_id() -> None:
    client = fake_server([], 422, {"message": "bad"})
    sent = send_email(client, URL, "re_practice", "delivered@resend.dev", "Hi", "Text")
    assert sent.status_code == 422
    assert sent.id is None


def test_the_get_goes_to_the_email_and_returns_last_event() -> None:
    requests: list[httpx.Request] = []
    client = fake_server(requests, 200, {"id": "abc", "last_event": "delivered"})
    assert email_status(client, URL, "re_practice", "abc") == "delivered"
    assert requests[0].method == "GET"
    assert requests[0].url.path == "/emails/abc"
    assert requests[0].headers["Authorization"] == "Bearer re_practice"


def test_a_server_that_cannot_be_reached_is_an_input_error() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no server")

    client = httpx.Client(transport=httpx.MockTransport(refuse))
    with pytest.raises(InputError):
        send_email(client, URL, "re_practice", "delivered@resend.dev", "Hi", "Text")


def test_the_get_returns_when_the_server_says_the_email_was_created() -> None:
    reply = {"id": "abc", "last_event": "delivered", "created_at": "2026-12-05T11:43:47.476Z"}
    client = fake_server([], 200, reply)
    assert fetch_email(client, URL, "re_practice", "abc").created_at == "2026-12-05T11:43:47.476Z"


def test_a_422_shows_the_servers_own_message() -> None:
    client = fake_server([], 422, {"message": "Missing required field: subject"})
    sent = send_email(client, URL, "re_practice", "delivered@resend.dev", "", "Text")
    with pytest.raises(InputError, match="The server refused the email: Missing required field: subject"):
        check_sent(sent)


def test_a_422_is_never_retried() -> None:
    requests: list[httpx.Request] = []
    client = fake_server(requests, 422, {"message": "Missing required field: subject"})
    send_email(client, URL, "re_practice", "delivered@resend.dev", "", "Text")
    assert len(requests) == 1


def test_a_404_says_the_id_is_unknown() -> None:
    client = fake_server([], 404, {"message": "Email not found"})
    with pytest.raises(InputError, match="The server does not know the email id abc"):
        fetch_email(client, URL, "re_practice", "abc")


def test_no_connection_says_the_practice_server_is_not_running_and_how_to_start_it() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no server")

    client = httpx.Client(transport=httpx.MockTransport(refuse))
    with pytest.raises(InputError) as error:
        send_email(client, URL, "re_practice", "delivered@resend.dev", "Hi", "Text")
    assert "The practice server is not running at http://localhost:4000" in str(error.value)
    assert "npx emulate@0.12.3 start --service resend" in str(error.value)


def test_a_401_says_the_key_was_refused() -> None:
    client = fake_server([], 401, {"message": "Invalid API key"})
    sent = send_email(client, URL, "re_wrong_key", "delivered@resend.dev", "Hi", "Text")
    with pytest.raises(InputError, match=r"The server refused the key\. Check RESEND_API_KEY\.") as error:
        check_sent(sent)
    assert "re_wrong_key" not in str(error.value)


def test_a_401_is_never_retried() -> None:
    requests: list[httpx.Request] = []
    client = fake_server(requests, 401, {"message": "Invalid API key"})
    send_email(client, URL, "re_wrong_key", "delivered@resend.dev", "Hi", "Text")
    assert len(requests) == 1
