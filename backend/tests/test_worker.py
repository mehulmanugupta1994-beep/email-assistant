from datetime import datetime
from zoneinfo import ZoneInfo
from app.worker import due_sync_slots, due_sync_slot_occurrences

def test_due_slots_include_missed_earlier_schedule_times():
    now = datetime(2026, 11, 16, 11, 42, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slots(now, ["08:00", "11:00", "14:00"]) == ["08:00", "11:00"]

def test_schedule_slot_not_queued_before_its_time():
    now = datetime(2026, 11, 16, 7, 59, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slots(now, ["08:00"]) == []

def test_custom_schedule_and_invalid_values():
    now = datetime(2026, 11, 16, 14, 23, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slots(now, ["14:10", "25:00", "14:10"]) == ["14:10"]

def test_sync_retry_delay_is_exponential_and_bounded():
    from app.worker import retry_delay
    from datetime import timedelta
    assert retry_delay(1) == timedelta(minutes=5)
    assert retry_delay(2) == timedelta(minutes=10)
    assert retry_delay(3) == timedelta(minutes=20)

def test_worker_lease_prevents_overlapping_runner_and_releases(monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    import app.worker as worker

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(worker, "SessionLocal", factory)

    first = worker.acquire_worker_lease()
    assert first
    assert worker.acquire_worker_lease() is None
    # An expired lease can be reclaimed after an interrupted execution.
    from app.models import WorkerLease
    from datetime import timedelta, timezone
    db = factory()
    lease = db.get(WorkerLease, worker.WORKER_LEASE_NAME)
    lease.lease_until = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()
    db.close()

    second = worker.acquire_worker_lease()
    assert second and second != first
    worker.release_worker_lease(first)
    assert worker.acquire_worker_lease() is None
    worker.release_worker_lease(second)
    third = worker.acquire_worker_lease()
    assert third
    worker.release_worker_lease(third)
    engine.dispose()



def test_expired_reply_cleanup_is_strictly_scoped_to_original_created_at():
    from datetime import datetime, timezone
    from sqlalchemy.dialects import postgresql
    from app.worker import _expired_reply_draft_delete_statement

    cutoff = datetime(2026, 11, 15, tzinfo=timezone.utc)
    sql = str(_expired_reply_draft_delete_statement(cutoff).compile(
        dialect=postgresql.dialect(),
        compile_kwargs={"literal_binds": True},
    ))
    assert "reply_drafts.status = 'draft'" in sql
    assert "reply_drafts.created_at <" in sql
    assert "reply_drafts.provider_sent_id IS NULL" in sql
    assert "updated_at" not in sql
    # No status outside exact 'draft' can be selected by this delete statement.
    assert "status IN" not in sql


def test_scheduled_slot_catches_up_across_midnight_with_original_date_key():
    now = datetime(2026, 12, 17, 0, 33, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slot_occurrences(now, ["20:00"]) == [("2026-12-16", "20:00")]


def test_midnight_catchup_does_not_requeue_slot_after_grace_window():
    now = datetime(2026, 12, 17, 10, 1, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slot_occurrences(now, ["20:00"]) == []


def test_midnight_catchup_respects_grace_boundary_and_current_day_slots():
    now = datetime(2026, 12, 17, 8, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slot_occurrences(now, ["20:00", "08:00"]) == [
        ("2026-12-16", "20:00"),
        ("2026-12-17", "08:00"),
    ]


def test_midnight_catchup_handles_month_boundary():
    now = datetime(2027, 1, 1, 0, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    assert due_sync_slot_occurrences(now, ["20:00"]) == [("2026-12-31", "20:00")]


def test_catchup_grace_uses_elapsed_time_across_dst_transition():
    from datetime import timedelta
    now = datetime(2026, 3, 8, 3, 30, tzinfo=ZoneInfo("America/New_York"))
    assert due_sync_slot_occurrences(
        now, ["13:30"], max_lateness=timedelta(hours=13)
    ) == [("2026-03-07", "13:30")]


def test_sync_job_outcome_log_contains_operational_metadata_only(caplog):
    from types import SimpleNamespace
    from app.worker import _log_sync_job_outcome

    job = SimpleNamespace(id=17, account_id=23, status="completed", attempt_count=2)
    account = SimpleNamespace(provider="gmail")

    with caplog.at_level("INFO", logger="email-assistant-worker"):
        _log_sync_job_outcome(job, account)

    assert "job_id=17" in caplog.text
    assert "account_id=23" in caplog.text
    assert "provider=gmail" in caplog.text
    assert "status=completed" in caplog.text
    assert "attempt=2" in caplog.text
    assert "subject" not in caplog.text.lower()
    assert "body" not in caplog.text.lower()




def test_stale_sending_drafts_become_uncertain_without_resend():
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, EmailMessage, ReplyDraft, ForwardDraft, OutboundDraft
    from app.worker import recover_stale_sending_drafts, STALE_SEND_MINUTES

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    now = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)
    old = now - timedelta(minutes=STALE_SEND_MINUTES + 1)
    recent = now - timedelta(minutes=5)

    user = User(email="stale-send@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(user_id=user.id, provider="icloud", email="sender@example.test")
    db.add(account)
    db.flush()
    message = EmailMessage(
        user_id=user.id, account_id=account.id,
        provider_message_id="source-1", thread_key="thread-1", sender="sender@example.test",
    )
    db.add(message)
    db.flush()

    stale_reply = ReplyDraft(user_id=user.id, message_id=message.id, status="sending",
                             created_at=old, updated_at=old)
    stale_forward = ForwardDraft(user_id=user.id, message_id=message.id, status="sending",
                                 updated_at=old)
    stale_outbound = OutboundDraft(user_id=user.id, account_id=account.id, status="sending",
                                   created_at=old, updated_at=old)
    recent_reply = ReplyDraft(user_id=user.id, message_id=message.id, status="sending",
                              created_at=recent, updated_at=recent)
    already_sent = OutboundDraft(user_id=user.id, account_id=account.id, status="sending",
                                 provider_sent_id="provider-accepted-1", created_at=old, updated_at=old)
    db.add_all([stale_reply, stale_forward, stale_outbound, recent_reply, already_sent])
    db.commit()

    recovered = recover_stale_sending_drafts(now=now, db_session=db)
    assert recovered == 3
    for draft in (stale_reply, stale_forward, stale_outbound, recent_reply, already_sent):
        db.refresh(draft)
    assert stale_reply.status == "send_uncertain"
    assert stale_forward.status == "send_uncertain"
    assert stale_outbound.status == "send_uncertain"
    assert recent_reply.status == "sending"
    assert already_sent.status == "sending"
    assert recover_stale_sending_drafts(now=now, db_session=db) == 0
    db.close()
    engine.dispose()


def test_scheduled_worker_lease_exceeds_workflow_timeout():
    from app.worker import SCHEDULED_RUN_TIMEOUT_MINUTES, WORKER_LEASE_MINUTES

    # The lease must outlive the Actions job timeout so a slow but active
    # scheduled batch cannot be overlapped by another runner.
    assert SCHEDULED_RUN_TIMEOUT_MINUTES == 25
    assert WORKER_LEASE_MINUTES > SCHEDULED_RUN_TIMEOUT_MINUTES
    assert WORKER_LEASE_MINUTES == 30


def test_send_uncertain_drafts_are_never_selected_by_automatic_send_worker(monkeypatch):
    from sqlalchemy import create_engine, select
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, EmailMessage, ReplyDraft, ForwardDraft, OutboundDraft
    import app.worker as worker

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()

    user = User(email="uncertain-queue@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(user_id=user.id, provider="icloud", email="sender@example.test",
                           connection_status="connected")
    db.add(account)
    db.flush()
    message = EmailMessage(
        user_id=user.id, account_id=account.id, provider_message_id="source-uncertain",
        thread_key="thread-uncertain", sender="sender@example.test",
    )
    db.add(message)
    db.flush()
    uncertain = [
        ReplyDraft(user_id=user.id, message_id=message.id, status="send_uncertain"),
        ForwardDraft(user_id=user.id, message_id=message.id, status="send_uncertain"),
        OutboundDraft(user_id=user.id, account_id=account.id, status="send_uncertain"),
    ]
    db.add_all(uncertain)
    db.commit()
    db.close()

    monkeypatch.setattr(worker, "SessionLocal", factory)

    def provider_send_must_not_run(*args, **kwargs):
        raise AssertionError("An uncertain draft must never reach a provider send function.")

    monkeypatch.setattr(worker, "send_icloud", provider_send_must_not_run)
    monkeypatch.setattr(worker, "send_icloud_forward", provider_send_must_not_run)
    monkeypatch.setattr(worker, "send_gmail", provider_send_must_not_run)
    monkeypatch.setattr(worker, "send_gmail_forward", provider_send_must_not_run)

    assert worker.run_send_once() is False

    verify = factory()
    assert verify.scalars(select(ReplyDraft.status)).all() == ["send_uncertain"]
    assert verify.scalars(select(ForwardDraft.status)).all() == ["send_uncertain"]
    assert verify.scalars(select(OutboundDraft.status)).all() == ["send_uncertain"]
    verify.close()
    engine.dispose()


def test_reply_draft_cleanup_deletes_only_expired_unsent_drafts_by_created_at():
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine, select
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, EmailMessage, ReplyDraft
    from app.worker import cleanup_expired_reply_drafts

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()
    now = datetime(2026, 12, 20, 2, 0, tzinfo=timezone.utc)
    old = now - timedelta(days=31)
    recent = now - timedelta(days=29)

    user = User(email="reply-retention@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(user_id=user.id, provider="icloud", email="sender@example.test")
    db.add(account)
    db.flush()
    message = EmailMessage(
        user_id=user.id, account_id=account.id, provider_message_id="source-retention",
        thread_key="thread-retention", sender="sender@example.test",
    )
    db.add(message)
    db.flush()

    expired = ReplyDraft(user_id=user.id, message_id=message.id, status="draft",
                         created_at=old, updated_at=recent)
    recent_draft = ReplyDraft(user_id=user.id, message_id=message.id, status="draft",
                              created_at=recent, updated_at=now)
    queued = ReplyDraft(user_id=user.id, message_id=message.id, status="queued",
                        created_at=old, updated_at=now)
    sent = ReplyDraft(user_id=user.id, message_id=message.id, status="draft",
                      provider_sent_id="provider-accepted", created_at=old, updated_at=now)
    unknown_age = ReplyDraft(user_id=user.id, message_id=message.id, status="draft",
                             created_at=None, updated_at=now)
    db.add_all([expired, recent_draft, queued, sent, unknown_age])
    db.commit()

    assert cleanup_expired_reply_drafts(now=now, db_session=db) == 1
    assert db.get(ReplyDraft, expired.id) is None
    assert db.get(ReplyDraft, recent_draft.id) is not None
    assert db.get(ReplyDraft, queued.id) is not None
    assert db.get(ReplyDraft, sent.id) is not None
    assert db.get(ReplyDraft, unknown_age.id) is not None
    db.close()
    engine.dispose()



def test_recover_stale_sync_jobs_preserves_account_and_enforces_attempt_limit(monkeypatch):
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, SyncJob
    import app.worker as worker

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(worker, "SessionLocal", factory)

    now = datetime.now(timezone.utc)
    stale = now - timedelta(minutes=20)
    recent = now - timedelta(minutes=2)

    db = factory()
    user = User(email="sync-recovery@example.test", password_hash="test")
    db.add(user)
    db.flush()
    first_account = EmailAccount(
        user_id=user.id, provider="icloud", email="first@example.test"
    )
    second_account = EmailAccount(
        user_id=user.id, provider="icloud", email="second@example.test"
    )
    db.add_all([first_account, second_account])
    db.flush()

    retryable = SyncJob(
        user_id=user.id,
        account_id=first_account.id,
        status="running",
        attempt_count=1,
        available_at=stale,
        updated_at=stale,
    )
    exhausted = SyncJob(
        user_id=user.id,
        account_id=second_account.id,
        status="running",
        attempt_count=worker.MAX_SYNC_ATTEMPTS,
        updated_at=stale,
    )
    recent_running = SyncJob(
        user_id=user.id,
        account_id=first_account.id,
        status="running",
        attempt_count=1,
        updated_at=recent,
    )
    db.add_all([retryable, exhausted, recent_running])
    db.commit()
    retryable_id, exhausted_id, recent_id = (
        retryable.id, exhausted.id, recent_running.id
    )
    first_account_id, second_account_id = first_account.id, second_account.id
    db.close()

    assert worker.recover_stale_jobs(stale_minutes=10) == 2

    verify = factory()
    recovered = verify.get(SyncJob, retryable_id)
    failed = verify.get(SyncJob, exhausted_id)
    untouched = verify.get(SyncJob, recent_id)

    assert recovered.status == "queued"
    assert recovered.user_id == user.id
    assert recovered.account_id == first_account_id
    assert recovered.attempt_count == 1
    assert recovered.available_at is not None
    assert worker._as_utc(recovered.available_at) > stale
    assert recovered.details == "Recovered after an interrupted background worker."

    assert failed.status == "failed"
    assert failed.user_id == user.id
    assert failed.account_id == second_account_id
    assert failed.attempt_count == worker.MAX_SYNC_ATTEMPTS
    assert failed.details == (
        "Sync stopped after repeated worker interruptions. Start a new manual sync to retry."
    )

    assert untouched.status == "running"
    assert untouched.account_id == first_account_id
    assert untouched.attempt_count == 1

    verify.close()
    engine.dispose()



def test_scheduled_sync_status_does_not_claim_ai_enrichment_is_enabled():
    from app.worker import _scheduled_sync_details

    details = _scheduled_sync_details("08:00", "Asia/Kolkata")
    assert "Scheduled mailbox sync" in details
    assert "AI enrichment disabled pending explicit approval" in details
    assert "summaries enabled" not in details



def test_stale_sync_job_recovery_requeues_or_fails_only_expired_running_jobs(monkeypatch):
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import User, EmailAccount, SyncJob
    import app.worker as worker

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(worker, "SessionLocal", factory)

    now = datetime.now(timezone.utc)
    stale = now - timedelta(minutes=worker.WORKER_LEASE_MINUTES + 6)
    recent = now - timedelta(minutes=5)

    db = factory()
    user = User(email="stale-sync@example.test", password_hash="test")
    db.add(user)
    db.flush()
    account = EmailAccount(
        user_id=user.id, provider="icloud", email="stale-sync@icloud.test",
        encrypted_secret="encrypted-placeholder", connection_status="connected",
    )
    db.add(account)
    db.flush()

    retryable = SyncJob(
        user_id=user.id, account_id=account.id, status="running",
        attempt_count=1, updated_at=stale,
    )
    exhausted = SyncJob(
        user_id=user.id, account_id=account.id, status="running",
        attempt_count=worker.MAX_SYNC_ATTEMPTS, updated_at=stale,
    )
    recent_running = SyncJob(
        user_id=user.id, account_id=account.id, status="running",
        attempt_count=1, updated_at=recent,
    )
    already_queued = SyncJob(
        user_id=user.id, account_id=account.id, status="queued",
        attempt_count=1, updated_at=stale,
    )
    db.add_all([retryable, exhausted, recent_running, already_queued])
    db.commit()
    ids = [retryable.id, exhausted.id, recent_running.id, already_queued.id]
    db.close()

    recovered = worker.recover_stale_jobs(
        stale_minutes=worker.WORKER_LEASE_MINUTES + 5
    )
    assert recovered == 2

    verify = factory()
    rows = [verify.get(SyncJob, item_id) for item_id in ids]
    assert rows[0].status == "queued"
    assert rows[0].available_at is not None
    assert "Recovered" in rows[0].details
    assert rows[1].status == "failed"
    assert "repeated worker interruptions" in rows[1].details
    assert rows[2].status == "running"
    assert rows[3].status == "queued"
    verify.close()
    engine.dispose()


def test_worker_rolls_back_failed_database_transaction_before_queuing_retry(monkeypatch):
    from sqlalchemy import create_engine, select
    from sqlalchemy.exc import IntegrityError
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from app.db import Base
    from app.models import ActivityLog, EmailAccount, SyncJob, User
    import app.worker as worker

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(worker, "SessionLocal", factory)

    db = factory()
    user = User(email="worker-db-retry@example.test", password_hash="test")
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
    job = SyncJob(user_id=user.id, account_id=account.id, status="queued", attempt_count=0)
    db.add(job)
    db.commit()
    job_id = job.id
    db.close()

    def fail_with_database_error(*args, **kwargs):
        raise IntegrityError("simulated database failure", {}, Exception("constraint"))

    monkeypatch.setattr(worker, "sync_icloud", fail_with_database_error)

    assert worker.run_once() is True

    verify = factory()
    retried = verify.get(SyncJob, job_id)
    assert retried.status == "queued"
    assert retried.attempt_count == 1
    assert retried.available_at is not None
    assert "IntegrityError" in retried.details
    activity = verify.scalar(
        select(ActivityLog).where(
            ActivityLog.user_id == user.id,
            ActivityLog.category == "mailbox_sync",
        )
    )
    assert activity is not None
    assert activity.severity == "warning"
    assert "retry queued" in activity.message
    verify.close()
    engine.dispose()
