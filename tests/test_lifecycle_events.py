import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKOUT_HTML = ROOT / "checkout" / "code.html"


def load_server_module(monkeypatch, tmp_path):
    monkeypatch.setenv("SERENITY_LEADS_FILE", str(tmp_path / "leads.jsonl"))
    monkeypatch.setenv("SERENITY_INTEREST_FILE", str(tmp_path / "interest.jsonl"))
    monkeypatch.setenv("SERENITY_EVENTS_FILE", str(tmp_path / "events.jsonl"))
    monkeypatch.setenv("KLAVIYO_PRIVATE_API_KEY", "")
    spec = importlib.util.spec_from_file_location("server_lifecycle_under_test", ROOT / "server.py")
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
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_lifecycle_event_endpoint_writes_local_backup_when_klaviyo_sync_fails(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)

    def fail_sync(*_args, **_kwargs):
        raise RuntimeError("klaviyo unavailable")

    server.sync_record_and_event = fail_sync
    client = server.app.test_client()

    response = client.post(
        "/api/lifecycle-event",
        json={
            "event": "Viewed Product",
            "email": "researcher@example.com",
            "emailConsent": True,
            "productId": "bpc-157",
            "productName": "BPC-157",
            "captureContext": "product_detail_view",
            "landingPath": "/product_detail_bpc/code.html?utm_source=meta&utm_medium=paid&utm_campaign=launch",
            "pageTitle": "BPC-157 | Serenity Research Labs",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["klaviyo"]["event"]["ok"] is False
    assert "klaviyo unavailable" in payload["klaviyo"]["event"]["error"]

    events = read_jsonl(tmp_path / "events.jsonl")
    assert len(events) == 1
    event = events[0]
    assert event["event"] == "Viewed Product"
    assert event["email"] == "researcher@example.com"
    assert event["product_context"] == "bpc-157"
    assert event["product_name"] == "BPC-157"
    assert event["capture_context"] == "product_detail_view"
    assert event["utm_source"] == "meta"
    assert event["utm_medium"] == "paid"
    assert event["utm_campaign"] == "launch"


def test_affiliate_attribution_survives_lead_capture_and_lifecycle_event(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.post(
        "/api/lead-capture",
        json={
            "name": "Affiliate Prospect",
            "email": "researcher@example.com",
            "emailConsent": True,
            "landingPath": "/homepage/code.html?utm_source=x&utm_medium=affiliate&affiliate_code=labpartner7&affiliate_source=manual_seed",
            "sourceTag": "affiliate_waitlist_test",
            "captureContext": "affiliate_waitlist_internal",
        },
    )

    assert response.status_code == 200
    assert response.get_json()["ok"] is True

    leads = read_jsonl(tmp_path / "leads.jsonl")
    assert len(leads) == 1
    assert leads[0]["affiliate_code"] == "labpartner7"
    assert leads[0]["affiliate_source"] == "manual_seed"
    assert leads[0]["utm_medium"] == "affiliate"

    events = read_jsonl(tmp_path / "events.jsonl")
    assert events[0]["event"] == "Lead Captured"
    assert events[0]["affiliate_code"] == "labpartner7"
    assert events[0]["affiliate_source"] == "manual_seed"


def test_interest_capture_writes_interest_and_event_jsonl_backups(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.post(
        "/api/interest-capture",
        json={
            "captureType": "preorder",
            "productId": "retatrutide",
            "productName": "Retatrutide",
            "email": "researcher@example.com",
            "emailConsent": True,
            "phone": "916-555-0101",
            "smsConsent": True,
            "quantityIntent": "2 vials",
            "landingPath": "/products_page/code.html?utm_source=email&utm_campaign=drop",
        },
    )

    assert response.status_code == 200
    assert response.get_json()["ok"] is True

    interest_records = read_jsonl(tmp_path / "interest.jsonl")
    assert len(interest_records) == 1
    assert interest_records[0]["record_type"] == "interest_capture"
    assert interest_records[0]["status"] == "preorder"
    assert interest_records[0]["email_consent"] is True
    assert interest_records[0]["sms_consent"] is True
    assert interest_records[0]["quantity_intent"] == "2 vials"

    events = read_jsonl(tmp_path / "events.jsonl")
    assert [event["event"] for event in events] == ["Preorder Interest Submitted"]
    assert events[0]["product_context"] == "retatrutide"
    assert events[0]["utm_source"] == "email"
    assert events[0]["utm_campaign"] == "drop"


def test_checkout_frontend_tracks_started_checkout_before_inquiry_event():
    html = CHECKOUT_HTML.read_text(encoding="utf-8")

    assert 'trackCheckoutLifecycle("Started Checkout"' in html
    assert html.index('trackCheckoutLifecycle("Started Checkout"') < html.index('trackCheckoutLifecycle("Checkout Inquiry Prepared"')
