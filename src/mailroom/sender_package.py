import resend
from resend.exceptions import ResendError

from mailroom.errors import InputError
from mailroom.sender import Sent, not_running, prepare_send


def send_email_with_package(base_url: str, key: str, to: str, subject: str, text: str) -> Sent:
    body = prepare_send(base_url, to, subject, text)
    resend.api_url = base_url
    resend.api_key = key
    params: resend.Emails.SendParams = {
        "from": body["from"],
        "to": body["to"],
        "subject": body["subject"],
        "text": body["text"],
    }
    try:
        reply = resend.Emails.send(params)
    except ResendError as error:
        if error.error_type == "HttpClientError":
            raise InputError(not_running(base_url))
        return Sent(int(error.code), None, error.message)
    return Sent(200, reply["id"])
