import pytest

from rika.mailconfig import NO_EMAIL, is_configured
from rika.tools import email_tools


@pytest.mark.parametrize("address, password, expected", [
    ("a@gmail.com", "abcd efgh", True),
    (NO_EMAIL, NO_EMAIL, False),
    ("a@gmail.com", NO_EMAIL, False),
    (NO_EMAIL, "secret", False),
    ("a@gmail.com", "  ", False),
    ("sans-arobase", "secret", False),
    (None, "secret", False),
    ("a@gmail.com", None, False),
])
def test_is_configured(address, password, expected):
    assert is_configured(address, password) is expected


def test_unconfigured_mailbox_is_never_contacted(monkeypatch):
    def boom(*args, **kwargs):
        raise AssertionError("connexion tentée")

    monkeypatch.setattr(email_tools.imaplib, "IMAP4_SSL", boom)
    assert email_tools.getEmail(NO_EMAIL, NO_EMAIL) == []
    assert email_tools.getEmail("a@gmail.com", NO_EMAIL) == []


def test_send_without_agent_mailbox_explains(monkeypatch):
    monkeypatch.setattr(email_tools, "EMAIL", NO_EMAIL)
    monkeypatch.setattr(email_tools.smtplib, "SMTP", lambda *a, **k: (_ for _ in ()).throw(AssertionError("smtp")))
    message, error = email_tools.sendEmail("user-email", "sujet", "texte")
    assert error is True and "agent" in message
