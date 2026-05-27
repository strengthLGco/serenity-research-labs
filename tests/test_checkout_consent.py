import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKOUT_HTML = ROOT / "checkout" / "code.html"


def load_server_module():
    spec = importlib.util.spec_from_file_location("server", ROOT / "server.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_checkout_payload_records_email_consent_separately_from_sms_consent():
    server = load_server_module()
    with server.app.test_request_context("/api/lifecycle-event", method="POST", json={}):
        record = server.build_checkout_record(
            {
                "name": "Ada Lovelace",
                "email": "Ada@Example.COM",
                "phone": "916-555-1212",
                "emailConsent": True,
                "emailConsentText": "Email me about research-use order status and availability updates.",
                "smsConsent": False,
                "smsConsentText": "SMS checkout alerts consent text.",
            },
            event_name="Checkout Inquiry Prepared",
        )

    assert record["email"] == "ada@example.com"
    assert record["email_consent"] is True
    assert record["email_consent_text"] == "Email me about research-use order status and availability updates."
    assert record["email_consent_timestamp"]
    assert record["sms_consent"] is False
    assert record["sms_consent_text"] == ""
    assert record["sms_consent_timestamp"] == ""


def test_checkout_payload_records_sms_consent_only_when_phone_and_checkbox_present():
    server = load_server_module()
    with server.app.test_request_context("/api/lifecycle-event", method="POST", json={}):
        record = server.build_checkout_record(
            {
                "name": "Grace Hopper",
                "email": "grace@example.com",
                "phone": "+1 (916) 555-3434",
                "emailConsent": True,
                "smsConsent": True,
                "smsConsentText": "I agree to receive Serenity checkout/order SMS updates; msg/data rates may apply.",
                "smsConsentSource": "checkout_form",
            },
            event_name="Checkout Inquiry Prepared",
        )

    assert record["phone"] == "+19165553434"
    assert record["email_consent"] is True
    assert record["sms_consent"] is True
    assert record["sms_consent_text"] == "I agree to receive Serenity checkout/order SMS updates; msg/data rates may apply."
    assert record["sms_consent_timestamp"]
    assert record["sms_consent_source"] == "checkout_form"


def test_checkout_frontend_has_required_email_and_optional_sms_opt_in_controls():
    html = CHECKOUT_HTML.read_text(encoding="utf-8")

    assert 'id="email-consent"' in html
    assert 'id="sms-consent"' in html
    assert 'id="phone"' in html
    assert "emailConsent:" in html
    assert "smsConsent:" in html
    assert "smsConsentText:" in html
    assert "emailConsentText:" in html
    assert "getElementById(\"email-consent\").checked" in html
    assert "getElementById(\"sms-consent\").checked" in html
