import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import providers
from app.db import Base
from app.models import EmailAccount, EmailMessage, User


@pytest.mark.parametrize(
    ("fetch_payload", "expect_error"),
    [
        ([], False),
        ([b"malformed FETCH row"], True),
    ],
)
def test_sync_icloud_distinguishes_empty_fetch_from_malformed_fetch(
    monkeypatch, fetch_payload, expect_error
):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    user = User(email="icloud-fetch-shape@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id,
        provider="icloud",
        email="owner@example.test",
        encrypted_secret="unused",
        connection_status="connected",
    )
    db.add(account)
    db.flush()

    class FakeSyncIMAP:
        def select(self, mailbox, readonly=True):
            assert mailbox == "INBOX" and readonly is True
            return "OK", [b"1"]

        def response(self, code):
            assert code == "UIDVALIDITY"
            return "UIDVALIDITY", [b"12345"]

        def uid(self, *args):
            if args[0] == "SEARCH":
                return "OK", [b"1"]
            if args[0] == "FETCH" and args[1] == b"1" and args[2] == "(BODY.PEEK[])":
                return "OK", fetch_payload
            raise AssertionError(args)

        def logout(self):
            return "BYE"

    monkeypatch.setattr(
        providers, "_connect", lambda account: (FakeSyncIMAP(), "unused")
    )

    if expect_error:
        with pytest.raises(RuntimeError, match="invalid response"):
            providers.sync_icloud(db, account)
        assert account.last_sync_at is None
        db.rollback()
        assert db.scalar(select(EmailMessage.id)) is None
    else:
        assert providers.sync_icloud(db, account) == 0
        assert account.last_sync_at is not None
        assert account.icloud_sync_uid_cursor is None
        assert account.icloud_sync_since is None

    db.close()
    engine.dispose()


@pytest.mark.parametrize(
    ("sync_kind", "fetch_status", "fetch_payload"),
    [
        ("trash", "NO", []),
        ("trash", "OK", [b"malformed FETCH row"]),
        ("sent", "NO", []),
        ("sent", "OK", [b"malformed FETCH row"]),
    ],
)
def test_secondary_icloud_folder_fetch_failures_are_not_silently_ignored(
    monkeypatch, sync_kind, fetch_status, fetch_payload
):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    user = User(email=f"icloud-{sync_kind}-fetch@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id,
        provider="icloud",
        email="owner@example.test",
        encrypted_secret="unused",
        connection_status="connected",
    )
    db.add(account)
    db.commit()

    class FakeFolderIMAP:
        def list(self):
            folder = "Trash" if sync_kind == "trash" else "Sent Messages"
            return "OK", [f'(\\\\HasNoChildren) "/" "{folder}"'.encode()]

        def select(self, mailbox, readonly=True):
            return "OK", [b"1"]

        def uid(self, *args):
            if args[0] == "SEARCH":
                return "OK", [b"1"]
            if args[0] == "FETCH":
                return fetch_status, fetch_payload
            raise AssertionError(args)

        def logout(self):
            return "BYE"

    monkeypatch.setattr(
        providers, "_connect", lambda account: (FakeFolderIMAP(), "unused")
    )

    sync = providers.sync_icloud_trash if sync_kind == "trash" else providers.sync_icloud_sent
    with pytest.raises(RuntimeError, match="fetch failed|invalid response"):
        sync(db, account)

    db.rollback()
    db.close()
    engine.dispose()


@pytest.mark.parametrize(
    ("list_status", "folders", "select_status", "expected_message"),
    [
        ("OK", [], "OK", "Could not identify the iCloud Sent folder"),
        ("NO", [], "OK", "Could not list iCloud folders"),
        ("OK", [b'(\\\\HasNoChildren) "/" "Sent Messages"'], "NO", "Sent folder could not be opened"),
    ],
)
def test_icloud_sent_folder_discovery_fails_closed_when_unavailable(
    monkeypatch, list_status, folders, select_status, expected_message
):
    from app.models import ExternalSentMessage

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    user = User(email="icloud-sent-folder@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id,
        provider="icloud",
        email="owner@example.test",
        encrypted_secret="unused",
        connection_status="connected",
    )
    db.add(account)
    db.commit()

    class FakeSentIMAP:
        def list(self):
            return list_status, folders

        def select(self, mailbox, readonly=True):
            assert readonly is True
            return select_status, []

        def logout(self):
            return "BYE"

    monkeypatch.setattr(
        providers, "_connect", lambda account: (FakeSentIMAP(), "unused")
    )
    with pytest.raises(RuntimeError, match=expected_message):
        providers.sync_icloud_sent(db, account)

    db.rollback()
    assert db.query(ExternalSentMessage).filter(
        ExternalSentMessage.account_id == account.id
    ).count() == 0
    db.close()
    engine.dispose()


def test_icloud_sent_folder_discovery_accepts_sent_alias(monkeypatch):
    from app.models import ExternalSentMessage

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    user = User(email="icloud-sent-alias@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id,
        provider="icloud",
        email="owner@example.test",
        encrypted_secret="unused",
        connection_status="connected",
    )
    db.add(account)
    db.commit()

    class FakeSentIMAP:
        def __init__(self):
            self.selected = []
        def list(self):
            return "OK", [
                b'(\\\\HasNoChildren) "/" "INBOX"',
                b'(\\\\HasNoChildren) "/" "Sent"',
            ]
        def select(self, mailbox, readonly=True):
            self.selected.append(mailbox)
            return ("OK", [b"0"]) if mailbox == '"Sent"' else ("NO", [])
        def uid(self, *args):
            if args[0] == "SEARCH":
                return "OK", [b""]
            raise AssertionError(args)
        def logout(self):
            return "BYE"

    fake = FakeSentIMAP()
    monkeypatch.setattr(providers, "_connect", lambda account: (fake, "unused"))
    assert providers.sync_icloud_sent(db, account) == 0
    assert fake.selected == ['"Sent"']
    assert db.query(ExternalSentMessage).filter(
        ExternalSentMessage.account_id == account.id
    ).count() == 0
    db.close()
    engine.dispose()
