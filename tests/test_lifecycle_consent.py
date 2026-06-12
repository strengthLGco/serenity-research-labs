import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_lifecycle_module(monkeypatch):
    monkeypatch.setenv("KLAVIYO_PRIVATE_API_KEY", "test-key")
    monkeypatch.setenv("KLAVIYO_DEFAULT_LIST_ID", "email-list")
    monkeypatch.setenv("KLAVIYO_SMS_LIST_ID", "sms-list")
    spec = importlib.util.spec_from_file_location("serenity_lifecycle_under_test", ROOT / "serenity_lifecycle.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_build_consent_record_accepts_snake_case_payload_and_keeps_channels_separate(monkeypatch):
    lifecycle = load_lifecycle_module(monkeypatch)

    record = lifecycle.build_consent_record(
        {
            "email": "Researcher@Example.com",
            "email_consent": "true",
            "email_consent_text": "Email me research documentation.",
            "email_consent_source": "footer_form",
            "sms_consent": "false",
            "sms_consent_text": "Do not store this unless SMS is explicitly opted in.",
            "sms_consent_source": "footer_form",
        },
        phone="+19165550123",
    )

    assert record["email_consent"] is True
    assert record["email_consent_text"] == "Email me research documentation."
    assert record["email_consent_source"] == "footer_form"
    assert record["email_consent_timestamp"]
    assert record["sms_consent"] is False
    assert record["sms_consent_text"] == ""
    assert record["sms_consent_source"] == ""
    assert record["sms_consent_timestamp"] == ""


def test_klaviyo_list_membership_is_gated_by_matching_explicit_consent(monkeypatch):
    lifecycle = load_lifecycle_module(monkeypatch)
    attached = []

    monkeypatch.setattr(lifecycle, "create_or_find_klaviyo_profile", lambda record: "profile_1")
    monkeypatch.setattr(
        lifecycle,
        "add_profile_to_klaviyo_list",
        lambda profile_id, list_id: attached.append((profile_id, list_id)),
    )

    email_only = lifecycle.sync_klaviyo_profile(
        {
            "email": "researcher@example.com",
            "phone": "+19165550123",
            "email_consent": True,
            "sms_consent": False,
        }
    )
    assert email_only["ok"] is True
    assert attached == [("profile_1", "email-list")]

    attached.clear()
    sms_only = lifecycle.sync_klaviyo_profile(
        {
            "email": "",
            "phone": "+19165550123",
            "email_consent": False,
            "sms_consent": True,
        }
    )
    assert sms_only["ok"] is True
    assert attached == [("profile_1", "sms-list")]

    attached.clear()
    no_consent = lifecycle.sync_klaviyo_profile(
        {
            "email": "no-consent@example.com",
            "phone": "+19165550123",
            "email_consent": False,
            "sms_consent": False,
        }
    )
    assert no_consent["ok"] is True
    assert attached == []


def test_sync_record_and_event_reports_partial_klaviyo_failures_without_raising(monkeypatch):
    lifecycle = load_lifecycle_module(monkeypatch)

    def fail_profile(*_args, **_kwargs):
        raise RuntimeError("profile api unavailable")

    event_calls = []

    def fake_track(metric_name, record, properties=None, profile_id=""):
        event_calls.append((metric_name, record["email"], profile_id, properties or {}))
        return {"ok": True, "event_id": "event_1"}

    monkeypatch.setattr(lifecycle, "sync_klaviyo_profile", fail_profile)
    monkeypatch.setattr(lifecycle, "track_klaviyo_event", fake_track)

    result = lifecycle.sync_record_and_event(
        {"email": "researcher@example.com", "email_consent": True, "created_at": "2026-05-28T00:00:00+00:00"},
        "Lead Captured",
        event_properties={"source": "unit_test"},
    )

    assert result["profile"] == {"ok": False, "error": "profile api unavailable"}
    assert result["event"] == {"ok": True, "event_id": "event_1"}
    assert event_calls == [("Lead Captured", "researcher@example.com", "", {"source": "unit_test"})]


def test_sync_record_and_event_keeps_successful_profile_result_when_event_sync_fails(monkeypatch):
    lifecycle = load_lifecycle_module(monkeypatch)

    monkeypatch.setattr(lifecycle, "sync_klaviyo_profile", lambda *_args, **_kwargs: {"ok": True, "profile_id": "profile_1", "lists": []})

    def fail_event(*_args, **_kwargs):
        raise RuntimeError("event api unavailable")

    monkeypatch.setattr(lifecycle, "track_klaviyo_event", fail_event)

    result = lifecycle.sync_record_and_event(
        {"email": "researcher@example.com", "email_consent": True},
        "Viewed Product",
    )

    assert result["profile"] == {"ok": True, "profile_id": "profile_1", "lists": []}
    assert result["event"] == {"ok": False, "error": "event api unavailable"}
