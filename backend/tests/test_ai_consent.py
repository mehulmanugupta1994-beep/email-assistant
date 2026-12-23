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
