from dataclasses import dataclass
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel, ValidationError

from mailroom.errors import InputError, ServerNotRunning

FROM_ADDRESS = "onboarding@resend.dev"
LOCAL_HOSTS = ["localhost", "127.0.0.1"]
ALLOWED_ENDINGS = ["@example.com", "@resend.dev"]
START_COMMAND = "npx emulate@0.12.3 start --service resend"


class SendReply(BaseModel):
    message: str | None = None
    id: str | None = None


class EmailReply(BaseModel):
    last_event: str
    created_at: str | None = None


@dataclass
class Sent:
    status_code: int
    id: str | None
    message: str | None = None


def not_running(base_url: str) -> str:
    return "The practice server is not running at " + base_url + ". Start it with: " + START_COMMAND


def check_sent(sent: Sent) -> None:
    if sent.status_code == 401:
        raise InputError("The server refused the key. Check RESEND_API_KEY.")
    if sent.status_code == 422:
        raise InputError("The server refused the email: " + (sent.message or "no reason given"))
    if sent.status_code >= 400:
        raise InputError("The server answered " + str(sent.status_code) + ": " + (sent.message or "no reason given"))
    if sent.id is None:
        raise InputError("The server sent no id")


def check_server(base_url: str) -> None:
    if urlparse(base_url).hostname not in LOCAL_HOSTS:
        raise InputError("Refusing to send: the server address must be localhost, not " + base_url)


def check_recipient(to: str) -> None:
    for ending in ALLOWED_ENDINGS:
        if to.endswith(ending):
            return
    raise InputError("Refusing to send: " + to + " is not at @example.com or @resend.dev")


def prepare_send(base_url: str, to: str, subject: str, text: str) -> dict[str, str]:
    check_server(base_url)
    check_recipient(to)
    return {"from": FROM_ADDRESS, "to": to, "subject": subject, "text": text}


def make_headers(key: str, idempotency_key: str | None) -> dict[str, str]:
    headers = {"Authorization": "Bearer " + key}
    if idempotency_key is not None:
        headers["Idempotency-Key"] = idempotency_key
    return headers


def read_sent(response: httpx.Response) -> Sent:
    try:
        reply = SendReply.model_validate_json(response.text)
    except ValidationError:
        if response.status_code >= 500:
            return Sent(response.status_code, None, None)
        raise InputError("The server's reply was not what we expected: " + response.text)
    return Sent(response.status_code, reply.id, reply.message)


def send_email(
    client: httpx.Client,
    base_url: str,
    key: str,
    to: str,
    subject: str,
    text: str,
    idempotency_key: str | None = None,
) -> Sent:
    body = prepare_send(base_url, to, subject, text)
    try:
        response = client.post(base_url + "/emails", json=body, headers=make_headers(key, idempotency_key))
    except httpx.ConnectError:
        raise ServerNotRunning(not_running(base_url))
    return read_sent(response)


def email_status(client: httpx.Client, base_url: str, key: str, email_id: str) -> str:
    return fetch_email(client, base_url, key, email_id).last_event


def fetch_email(client: httpx.Client, base_url: str, key: str, email_id: str) -> EmailReply:
    check_server(base_url)
    try:
        response = client.get(base_url + "/emails/" + email_id, headers={"Authorization": "Bearer " + key})
    except httpx.ConnectError:
        raise ServerNotRunning(not_running(base_url))
    if response.status_code == 404:
        raise InputError("The server does not know the email id " + email_id)
    try:
        reply = EmailReply.model_validate_json(response.text)
    except ValidationError:
        raise InputError("The server's reply was not what we expected: " + response.text)
    return reply
