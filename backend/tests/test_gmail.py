import base64
from app.gmail import parse_gmail_message

def encoded(value: str) -> str:
    return base64.urlsafe_b64encode(value.encode()).decode().rstrip("=")

def test_parse_simple_gmail_plain_text_message():
    payload = {
        "mimeType": "text/plain",
        "headers": [
            {"name": "From", "value": "Sender <sender@example.com>"},
            {"name": "To", "value": "owner@example.com"},
            {"name": "Subject", "value": "Test subject"},
            {"name": "Message-ID", "value": "<m1@example.com>"}
        ],
        "body": {"data": encoded("Hello from Gmail")}
    }
    result = parse_gmail_message(payload)
    assert result["sender"] == "Sender <sender@example.com>"
    assert result["subject"] == "Test subject"
    assert result["body"] == "Hello from Gmail"
    assert result["has_attachments"] is False

def test_parse_nested_gmail_message_and_detect_attachment():
    payload = {
        "mimeType": "multipart/mixed",
        "headers": [],
        "parts": [
            {"mimeType": "text/plain", "body": {"data": encoded("Plain body")}},
            {"mimeType": "application/pdf", "filename": "invoice.pdf", "body": {"attachmentId": "att-1"}}
        ]
    }
    result = parse_gmail_message(payload)
    assert result["body"] == "Plain body"
    assert result["has_attachments"] is True


def test_gmail_attachment_metadata_and_inline_content_are_detected():
    from app.gmail import _gmail_attachment_parts, _decode_bytes
    payload = {
        "mimeType": "multipart/mixed",
        "parts": [
            {
                "mimeType": "application/pdf",
                "filename": "invoice.pdf",
                "headers": [{"name": "Content-Disposition", "value": "attachment; filename=invoice.pdf"}],
                "body": {"attachmentId": "attachment-1", "size": 1234},
            },
            {
                "mimeType": "image/png",
                "headers": [{"name": "Content-ID", "value": "<logo@example.com>"}],
                "body": {"data": encoded("image-bytes"), "size": 11},
            },
        ],
    }
    parts = _gmail_attachment_parts(payload)
    assert len(parts) == 2
    assert parts[0]["filename"] == "invoice.pdf"
    assert parts[0]["attachment_id"] == "attachment-1"
    assert parts[0]["is_inline"] is False
    assert parts[1]["filename"] == "logo@example.com"
    assert parts[1]["is_inline"] is True
    assert _decode_bytes(parts[1]["data"]) == b"image-bytes"


def test_gmail_forward_builds_new_message_without_original_thread_id(monkeypatch):
    from email import message_from_bytes
    from app import gmail
    from app.models import EmailAccount, EmailMessage as StoredMessage
    captured = {}

    def fake_gmail_request(db, account, method, path, json_body=None, **kwargs):
        captured["method"] = method
        captured["path"] = path
        captured["json_body"] = json_body
        return {"id": "gmail-forward-result"}

    monkeypatch.setattr(gmail, "gmail_request", fake_gmail_request)
    monkeypatch.setattr(gmail, "list_gmail_attachments", lambda *args: [{
        "index": 0, "filename": "contract.pdf", "mime_type": "application/pdf",
        "size": 8, "is_inline": False, "can_preview": True, "available": True,
    }])
    monkeypatch.setattr(gmail, "get_gmail_attachment", lambda *args: {
        "filename": "contract.pdf", "mime_type": "application/pdf",
        "size": 8, "is_inline": False, "data": b"%PDFtest",
    })
    account = EmailAccount(
        id=1, user_id=1, provider="gmail",
        email="owner@example.com", connection_status="connected",
    )
    source = StoredMessage(
        id=9, user_id=1, account_id=1,
        provider_message_id="original-provider-id",
        thread_key="original-gmail-thread",
        sender="sender@example.com", recipients="owner@example.com",
        subject="Contract", body_text="Original contract text",
    )

    result = gmail.send_gmail_forward(
        None, account, ["recipient@example.com"], [], [],
        "Fwd: Contract", "Please review.", source, True,
    )

    assert result == "gmail-forward-result"
    assert captured["method"] == "POST"
    assert captured["path"] == "/messages/send"
    assert "threadId" not in captured["json_body"]
    raw = captured["json_body"]["raw"]
    parsed = message_from_bytes(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
    assert parsed["In-Reply-To"] is None
    assert parsed["From"] == "owner@example.com"
    assert parsed["To"] == "recipient@example.com"
    parts = list(parsed.walk())
    assert any(part.get_filename() == "contract.pdf" for part in parts)
    body = next(part for part in parts if part.get_content_type() == "text/plain")
    body_text = body.get_payload(decode=True).decode(body.get_content_charset() or "utf-8")
    assert "Original contract text" in body_text
    assert "Please review." in body_text


def test_sync_gmail_restored_reconciles_only_messages_back_in_inbox(monkeypatch):
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, EmailMessage
    from app import gmail

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    user = User(email="restore-check@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id, provider="gmail", email="owner@example.test",
        connection_status="connected",
    )
    db.add(account)
    db.flush()
    now = datetime.now(timezone.utc)
    restored = EmailMessage(
        user_id=user.id, account_id=account.id, provider_message_id="restored-1",
        thread_key="thread-1", sender="sender@example.test", subject="Restored",
        received_at=now - timedelta(days=20), is_trashed=True, is_read=False,
    )
    still_trashed = EmailMessage(
        user_id=user.id, account_id=account.id, provider_message_id="still-trashed",
        thread_key="thread-2", sender="sender@example.test", subject="Still trashed",
        received_at=now - timedelta(days=10), is_trashed=True, is_read=False,
    )
    archived = EmailMessage(
        user_id=user.id, account_id=account.id, provider_message_id="archived-1",
        thread_key="thread-3", sender="sender@example.test", subject="Archived",
        received_at=now - timedelta(days=5), is_trashed=True, is_read=False,
    )
    db.add_all([restored, still_trashed, archived])
    db.commit()

    calls = []
    def fake_request(db_arg, account_arg, method, path, params=None, json_body=None):
        calls.append(path)
        provider_id = path.rsplit("/", 1)[-1]
        labels = {
            "restored-1": ["INBOX"],
            "still-trashed": ["TRASH"],
            "archived-1": ["CATEGORY_PERSONAL"],
        }[provider_id]
        return {"labelIds": labels}

    monkeypatch.setattr(gmail, "gmail_request", fake_request)
    assert gmail.sync_gmail_restored(db, account) == 1
    db.refresh(restored)
    db.refresh(still_trashed)
    db.refresh(archived)

    assert restored.is_trashed is False
    assert restored.is_read is True
    assert still_trashed.is_trashed is True
    assert archived.is_trashed is True
    assert len(calls) == 3

    db.close()
    engine.dispose()



def test_gmail_sent_and_trash_pagination_resume_from_saved_page_tokens(monkeypatch):
    from datetime import datetime, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, EmailMessage, ExternalSentMessage
    from app import gmail

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)()
    user = User(email="pagination@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id, provider="gmail", email="owner@example.test",
        connection_status="connected",
    )
    db.add(account)
    db.flush()
    db.add(EmailMessage(
        user_id=user.id, account_id=account.id, provider_message_id="trash-1",
        thread_key="thread-trash", sender="sender@example.test", subject="Trash",
        received_at=datetime.now(timezone.utc), is_trashed=False,
    ))
    db.commit()

    calls = []
    def fake_request(db_arg, account_arg, method, path, params=None, json_body=None):
        calls.append((path, dict(params or {})))
        if path == "/messages" and params["q"].startswith("in:sent"):
            if params.get("pageToken") == "sent-page-2":
                return {"messages": [{"id": "sent-2"}]}
            return {"messages": [{"id": "sent-1"}], "nextPageToken": "sent-page-2"}
        if path.startswith("/messages/") and path != "/messages":
            provider_id = path.rsplit("/", 1)[-1]
            return {
                "id": provider_id, "threadId": "thread-" + provider_id,
                "internalDate": "1790000000000",
                "payload": {
                    "mimeType": "text/plain",
                    "headers": [
                        {"name": "From", "value": "owner@example.test"},
                        {"name": "To", "value": "recipient@example.test"},
                        {"name": "Subject", "value": provider_id},
                    ],
                    "body": {"data": encoded("sent body")},
                },
            }
        if path == "/messages" and params["q"].startswith("in:trash"):
            if params.get("pageToken") == "trash-page-2":
                return {"messages": [{"id": "trash-1"}]}
            return {"messages": [], "nextPageToken": "trash-page-2"}
        raise AssertionError((path, params))

    monkeypatch.setattr(gmail, "gmail_request", fake_request)
    assert gmail.sync_gmail_sent(db, account, limit=1) == 1
    assert account.gmail_sent_page_token == "sent-page-2"
    assert gmail.sync_gmail_sent(db, account, limit=1) == 1
    assert account.gmail_sent_page_token is None
    assert db.query(ExternalSentMessage).filter_by(account_id=account.id).count() == 2

    assert gmail.sync_gmail_trash(db, account, limit=1) == 0
    assert account.gmail_trash_page_token == "trash-page-2"
    assert gmail.sync_gmail_trash(db, account, limit=1) == 1
    assert account.gmail_trash_page_token is None
    restored = db.query(EmailMessage).filter_by(provider_message_id="trash-1").one()
    assert restored.is_trashed is True
    list_calls = [params for path, params in calls if path == "/messages"]
    assert list_calls[1]["pageToken"] == "sent-page-2"
    assert list_calls[3]["pageToken"] == "trash-page-2"
    db.close()
    engine.dispose()

def test_gmail_list_page_restarts_once_when_saved_page_token_is_rejected(monkeypatch):
    from app import gmail
    from app.models import EmailAccount

    account = EmailAccount(id=7, user_id=3, provider="gmail", email="owner@example.test")
    calls = []

    def fake_request(db, account_arg, method, path, params=None, json_body=None):
        calls.append(dict(params or {}))
        if len(calls) == 1:
            raise RuntimeError("Gmail API request failed with HTTP 400.")
        return {"messages": [{"id": "recovered-message"}], "nextPageToken": "fresh-token"}

    monkeypatch.setattr(gmail, "gmail_request", fake_request)
    data, restarted = gmail._gmail_list_page(None, account, "in:sent after:123", "stale-token", max_results=37)

    assert restarted is True
    assert data["messages"] == [{"id": "recovered-message"}]
    assert calls == [
        {"q": "in:sent after:123", "maxResults": 37, "pageToken": "stale-token"},
        {"q": "in:sent after:123", "maxResults": 37},
    ]


def test_gmail_list_page_does_not_restart_for_non_400_errors(monkeypatch):
    import pytest
    from app import gmail
    from app.models import EmailAccount

    account = EmailAccount(id=7, user_id=3, provider="gmail", email="owner@example.test")
    calls = []

    def fake_request(db, account_arg, method, path, params=None, json_body=None):
        calls.append(dict(params or {}))
        raise RuntimeError("Gmail API request failed with HTTP 503.")

    monkeypatch.setattr(gmail, "gmail_request", fake_request)
    with pytest.raises(RuntimeError, match="HTTP 503"):
        gmail._gmail_list_page(None, account, "in:trash after:123", "stale-token")
    assert len(calls) == 1
    assert calls[0]["pageToken"] == "stale-token"
