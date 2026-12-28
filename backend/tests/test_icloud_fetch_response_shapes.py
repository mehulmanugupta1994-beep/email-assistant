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
