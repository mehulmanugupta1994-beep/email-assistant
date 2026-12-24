from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.models import ScheduleRun
from app.worker import _claim_schedule_run


def test_duplicate_schedule_claim_does_not_abort_outer_transaction():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    db = factory()

    assert _claim_schedule_run(db, "user:2026-12-24:08:00") is True
    # A second scheduler can race after its earlier existence check. The
    # uniqueness conflict must be contained in a savepoint, not abort the
    # transaction that is queuing other users' work.
    assert _claim_schedule_run(db, "user:2026-12-24:08:00") is False
    assert _claim_schedule_run(db, "user:2026-12-24:10:00") is True

    db.commit()
    keys = db.scalars(select(ScheduleRun.run_key).order_by(ScheduleRun.run_key)).all()
    assert keys == ["user:2026-12-24:08:00", "user:2026-12-24:10:00"]

    db.close()
    engine.dispose()
