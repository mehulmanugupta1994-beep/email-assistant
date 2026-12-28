from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.models import OAuthState
from app.main import _consume_gmail_oauth_state


def make_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    return engine, factory()


def test_gmail_oauth_state_can_only_be_consumed_once():
    engine, db = make_db()
    try:
        state = OAuthState(
            user_id=1,
            state="single-use-state",
            code_verifier="verifier",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
            used=False,
        )
        db.add(state)
        db.commit()

        first = _consume_gmail_oauth_state(db, "single-use-state")
        second = _consume_gmail_oauth_state(db, "single-use-state")

        assert first is not None
        assert first.used is True
        assert second is None
        stored = db.scalar(select(OAuthState).where(OAuthState.state == "single-use-state"))
        assert stored is not None and stored.used is True
    finally:
        db.close()
        engine.dispose()


def test_gmail_oauth_state_is_consumed_but_rejected_when_expired():
    engine, db = make_db()
    try:
        state = OAuthState(
            user_id=1,
            state="expired-state",
            code_verifier="verifier",
            expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
            used=False,
        )
        db.add(state)
        db.commit()

        assert _consume_gmail_oauth_state(db, "expired-state") is None
        stored = db.scalar(select(OAuthState).where(OAuthState.state == "expired-state"))
        assert stored is not None and stored.used is True
    finally:
        db.close()
        engine.dispose()


def test_gmail_oauth_state_rejects_unknown_and_missing_values():
    engine, db = make_db()
    try:
        assert _consume_gmail_oauth_state(db, "not-issued") is None
        assert _consume_gmail_oauth_state(db, None) is None
    finally:
        db.close()
        engine.dispose()
