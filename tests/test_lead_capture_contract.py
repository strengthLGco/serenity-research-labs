import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def load_server_module(monkeypatch, tmp_path):
    monkeypatch.setenv("SERENITY_LEADS_FILE", str(tmp_path / "leads.jsonl"))
    monkeypatch.setenv("SERENITY_INTEREST_FILE", str(tmp_path / "interest.jsonl"))
    monkeypatch.setenv("SERENITY_EVENTS_FILE", str(tmp_path / "events.jsonl"))
    monkeypatch.setenv("KLAVIYO_PRIVATE_API_KEY", "")
    spec = importlib.util.spec_from_file_location("server_under_test", ROOT / "server.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.app.config.update(TESTING=True)
    module.LEADS_FILE = str(tmp_path / "leads.jsonl")
    module.INTEREST_FILE = str(tmp_path / "interest.jsonl")
    module.EVENTS_FILE = str(tmp_path / "events.jsonl")
    return module


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_lead_capture_accepts_email_without_sms_consent_and_preserves_attribution(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.post(
        "/api/lead-capture",
        json={
            "name": "Research Lead",
            "email": "Researcher@Example.COM",
            "emailConsent": True,
            "emailConsentText": "Email me documentation and availability updates.",
            "emailConsentSource": "/homepage/code.html",
            "sourceTag": "homepage_lead_modal",
            "source": "/homepage/code.html",
            "landingPath": "/homepage/code.html?utm_source=meta&utm_medium=paid&utm_campaign=coa_drop&utm_content=v1&utm_term=researchers",
            "pageTitle": "Serenity Research Labs",
            "referrer": "https://example.com/ad?utm_source=referrer",
            "captureContext": "general_lead_modal",
            "promoCode": "SERENITY10",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["unlocked"] is False
    assert payload["emailCaptured"] is True
    assert "serenity_promo_unlocked" not in response.headers.get("Set-Cookie", "")

    lead = read_jsonl(tmp_path / "leads.jsonl")[-1]
    assert lead["email"] == "researcher@example.com"
    assert lead["phone"] == ""
    assert lead["email_consent"] is True
    assert lead["sms_consent"] is False
    assert lead["source_tag"] == "homepage_lead_modal"
    assert lead["utm_source"] == "meta"
    assert lead["utm_medium"] == "paid"
    assert lead["utm_campaign"] == "coa_drop"
    assert lead["utm_content"] == "v1"
    assert lead["utm_term"] == "researchers"


def test_lead_capture_requires_explicit_consent_for_each_channel(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.post(
        "/api/lead-capture",
        json={
            "email": "researcher@example.com",
            "phone": "916-555-0123",
            "emailConsent": False,
            "smsConsent": False,
        },
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "Choose email updates or SMS updates before submitting."


def test_lead_capture_sms_unlock_remains_separate_from_email_consent(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.post(
        "/api/lead-capture",
        json={
            "name": "SMS Lead",
            "email": "sms@example.com",
            "emailConsent": False,
            "phone": "916-555-0123",
            "smsConsent": True,
            "smsConsentText": "Text me offers. Reply STOP to opt out.",
            "smsConsentSource": "/products_page/code.html",
            "sourceTag": "products_sms_offer",
            "landingPath": "/products_page/code.html?utm_source=google&utm_medium=cpc",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["unlocked"] is True
    assert payload["emailCaptured"] is False
    assert "serenity_promo_unlocked=true" in response.headers.get("Set-Cookie", "")

    lead = read_jsonl(tmp_path / "leads.jsonl")[-1]
    assert lead["email"] == ""
    assert lead["email_consent"] is False
    assert lead["sms_consent"] is True
    assert lead["source_tag"] == "products_sms_offer"
    assert lead["utm_source"] == "google"
    assert lead["utm_medium"] == "cpc"


def test_lead_capture_accepts_snake_case_consent_flags_without_treating_false_string_as_true(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.post(
        "/api/lead-capture",
        json={
            "email": "snake@example.com",
            "email_consent": "true",
            "email_consent_text": "Email me research updates.",
            "email_consent_source": "footer_form",
            "phone": "916-555-0101",
            "sms_consent": "false",
            "sms_consent_text": "Do not persist this text without opt-in.",
            "sms_consent_source": "footer_form",
            "source_tag": "footer_form",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["emailCaptured"] is True
    assert payload["smsCaptured"] is False

    lead = read_jsonl(tmp_path / "leads.jsonl")[-1]
    assert lead["email"] == "snake@example.com"
    assert lead["email_consent"] is True
    assert lead["email_consent_text"] == "Email me research updates."
    assert lead["sms_consent"] is False
    assert lead["sms_consent_text"] == ""
    assert lead["sms_consent_source"] == ""



def test_lead_capture_accepts_get_query_consent_payload(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.get(
        "/api/lead-capture",
        query_string={
            "name": "GET Lead",
            "email": "get@example.com",
            "phone": "916-555-0123",
            "emailConsent": "true",
            "smsConsent": "false",
            "emailConsentText": "Email me research updates.",
            "emailConsentSource": "/products_page/code.html?utm_source=direct",
            "smsConsentText": "Text me private offers.",
            "smsConsentSource": "/products_page/code.html?utm_source=direct",
            "consentCapturedAt": "2026-05-28T12:00:00.000Z",
            "sourceTag": "general_lead_modal",
            "landingPath": "/products_page/code.html?utm_source=direct&utm_medium=qr",
            "productContext": "retatrutide-10mg",
            "productId": "retatrutide-10mg",
            "productName": "Retatrutide 10mg",
            "productSku": "RETA-10",
            "promoCode": "SERENITY10",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["emailCaptured"] is True
    assert payload["smsCaptured"] is False

    lead = read_jsonl(tmp_path / "leads.jsonl")[-1]
    assert lead["email"] == "get@example.com"
    assert lead["phone"] == "916-555-0123"
    assert lead["email_consent"] is True
    assert lead["sms_consent"] is False
    assert lead["email_consent_text"] == "Email me research updates."
    assert lead["sms_consent_text"] == ""
    assert lead["email_consent_timestamp"] == "2026-05-28T12:00:00.000Z"
    assert lead["product_context"] == "retatrutide-10mg"
    assert lead["utm_source"] == "direct"
    assert lead["utm_medium"] == "qr"


def test_lead_capture_script_renders_email_and_unchecked_separate_sms_consent():
    script = (ROOT / "js" / "lead-capture.js").read_text(encoding="utf-8")

    assert 'id="serenity-lead-email"' in script
    assert 'type="email"' in script
    assert 'id="serenity-lead-email-consent"' in script
    assert 'id="serenity-lead-sms-consent"' in script
    assert 'sourceTag: "general_lead_modal"' in script
    assert 'emailConsent: emailConsent' in script
    assert 'smsConsent: smsConsent' in script
    assert 'checked' not in script.split('id="serenity-lead-sms-consent"', 1)[1].split(">", 1)[0]
    assert 'fetch("/api/lead-capture", {' in script
    assert 'method: "POST"' in script
    assert 'headers: { "Content-Type": "application/json" }' in script
    assert "body: JSON.stringify(payload)" in script
    assert 'method: "GET"' not in script
    assert "new URLSearchParams()" not in script
    assert 'utmSource: getQueryParam("utm_source")' in script
    assert 'utmMedium: getQueryParam("utm_medium")' in script
    assert 'utmCampaign: getQueryParam("utm_campaign")' in script
    assert 'productContext: product.productContext' in script
    assert 'productId: product.productId' in script
    assert 'productName: product.productName' in script
    assert 'productSku: product.productSku' in script
    assert 'consentCapturedAt: consentCapturedAt' in script
    assert 'emailConsentSource: consentSource' in script
    assert 'smsConsentSource: consentSource' in script
    assert 'getLeadProductContextPayload()' in script
