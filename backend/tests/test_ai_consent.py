from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.ai_consent import email_ai_consent_enabled, require_email_ai_consent


class FakeDB:
    def __init__(self, row):
        self.row = row

    def scalar(self, _query):
        return self.row


def test_missing_settings_row_denies_both_providers():
    db = FakeDB(None)
    assert not email_ai_consent_enabled(db, 7, "gemini")
    assert not email_ai_consent_enabled(db, 7, "external")


def test_provider_permissions_are_independent_and_default_off():
    row = SimpleNamespace(gemini_email_processing_enabled=False, external_ai_email_processing_enabled=True)
    db = FakeDB(row)
    assert not email_ai_consent_enabled(db, 7, "gemini")
    assert email_ai_consent_enabled(db, 7, "external")


def test_gemini_permission_does_not_authorize_external_provider():
    db = FakeDB(SimpleNamespace(gemini_email_processing_enabled=True, external_ai_email_processing_enabled=False))
    assert email_ai_consent_enabled(db, 7, "gemini")
    assert not email_ai_consent_enabled(db, 7, "external")


def test_require_email_ai_consent_fails_closed():
    with pytest.raises(HTTPException) as exc:
        require_email_ai_consent(FakeDB(None), 7, "gemini")
    assert exc.value.status_code == 403


def test_unknown_provider_category_is_rejected():
    with pytest.raises(ValueError):
        email_ai_consent_enabled(FakeDB(None), 7, "unknown")


def test_user_settings_permissions_have_database_default_false():
    from app.models import UserSettings

    assert UserSettings.__table__.c.gemini_email_processing_enabled.default.arg is False
    assert UserSettings.__table__.c.external_ai_email_processing_enabled.default.arg is False


def test_background_provider_selection_fails_closed_without_user_permissions(monkeypatch):
    from app import ai_enrichment

    calls = []
    monkeypatch.setattr(ai_enrichment.settings, "gemini_api_key", "configured-for-test")
    monkeypatch.setattr(ai_enrichment.settings, "gemini_background_summaries_enabled", True)
    monkeypatch.setattr(ai_enrichment.settings, "email_external_provider_fallback_enabled", True)
    monkeypatch.setattr(ai_enrichment, "generate_with_external_provider", lambda *args: calls.append(args))

    with pytest.raises(RuntimeError):
        ai_enrichment._generate_text("private email", allow_gemini=False, allow_external=False)
    assert calls == []


def test_email_ai_assist_denies_before_loading_email_or_calling_provider():
    from app.main import email_ai_assist
    from app.schemas import EmailAIAssistIn

    with pytest.raises(HTTPException) as exc:
        email_ai_assist(1, EmailAIAssistIn(mode="summary"), user=SimpleNamespace(id=7), db=FakeDB(None))
    assert exc.value.status_code == 403


def test_attachment_summary_denies_before_attachment_retrieval():
    from app.main import summarize_message_attachments
    from app.schemas import AttachmentSummaryIn

    with pytest.raises(HTTPException) as exc:
        summarize_message_attachments(1, AttachmentSummaryIn(attachment_indexes=[0]), user=SimpleNamespace(id=7), db=FakeDB(None))
    assert exc.value.status_code == 403


def test_linked_email_conversation_denies_without_gemini_consent():
    from app.main import conversation_message
    from app.schemas import MessageIn

    class SequenceDB:
        def __init__(self):
            self.values = [SimpleNamespace(id=12, messages=[]), 99, None]

        def scalar(self, _query):
            return self.values.pop(0)

    with pytest.raises(HTTPException) as exc:
        conversation_message(12, MessageIn(content="Summarise the linked email"), user=SimpleNamespace(id=7), db=SequenceDB())
    assert exc.value.status_code == 403
