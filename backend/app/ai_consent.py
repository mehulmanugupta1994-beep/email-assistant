from fastapi import HTTPException
from sqlalchemy import select

from .models import UserSettings


def email_ai_consent_enabled(db, user_id: int, provider: str) -> bool:
    """Return an explicit, persisted per-user permission; missing rows fail closed."""
    if provider not in {"gemini", "external"}:
        raise ValueError("Unsupported AI provider category.")
    row = db.scalar(select(UserSettings).where(UserSettings.user_id == user_id).execution_options(populate_existing=True))
    if row is None:
        return False
    if provider == "gemini":
        return bool(row.gemini_email_processing_enabled)
    if provider == "external":
        return bool(row.external_ai_email_processing_enabled)
    raise ValueError("Unsupported AI provider category.")


def require_email_ai_consent(db, user_id: int, provider: str) -> None:
    if not email_ai_consent_enabled(db, user_id, provider):
        label = "Gemini" if provider == "gemini" else "external AI providers"
        raise HTTPException(403, f"Explicit {label} email-processing permission is required in Accounts & Settings.")
