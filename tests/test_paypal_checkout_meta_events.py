import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_server_module(monkeypatch, tmp_path):
    monkeypatch.setenv("SERENITY_LEADS_FILE", str(tmp_path / "leads.jsonl"))
    monkeypatch.setenv("SERENITY_INTEREST_FILE", str(tmp_path / "interest.jsonl"))
    monkeypatch.setenv("SERENITY_EVENTS_FILE", str(tmp_path / "events.jsonl"))
    monkeypatch.setenv("KLAVIYO_PRIVATE_API_KEY", "")
    monkeypatch.setenv("PAYMENT_PROVIDER", "paypal")
    monkeypatch.setenv("PAYPAL_ENV", "sandbox")
    monkeypatch.setenv("PAYPAL_CLIENT_ID", "sandbox-client-id")
    monkeypatch.setenv("PAYPAL_CLIENT_SECRET", "sandbox-client-secret")
    monkeypatch.setenv("PAYPAL_WEBHOOK_ID", "sandbox-webhook-id")
    monkeypatch.setenv("META_EVENT_MAP_ENABLED", "false")
    spec = importlib.util.spec_from_file_location("server_paypal_under_test", ROOT / "server.py")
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


def test_paypal_sandbox_order_creation_uses_sandbox_api_and_returns_approval_link(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    calls = []

    def fake_paypal_api_request(method, path, payload=None):
        calls.append({"method": method, "path": path, "payload": payload})
        assert server.PAYPAL_ENV == "sandbox"
        assert server.get_paypal_api_base() == "https://api-m.sandbox.paypal.com"
        return {
            "id": "SANDBOX-ORDER-123",
            "status": "CREATED",
            "links": [
                {"rel": "approve", "href": "https://www.sandbox.paypal.com/checkoutnow?token=SANDBOX"}
            ],
        }

    server.paypal_api_request = fake_paypal_api_request
    server.sync_record_and_event = lambda *args, **kwargs: {"profile": {"ok": False}, "event": {"ok": False}}
    client = server.app.test_client()

    response = client.post(
        "/api/create-paypal-order",
        json={
            "items": [{"id": "bpc-157", "quantity": 2}],
            "cartItems": [{"id": "bpc-157", "name": "BPC-157", "price": 44.99, "quantity": 2}],
            "email": "researcher@example.com",
            "emailConsent": True,
            "landingPath": "/checkout/code.html?utm_source=meta&utm_campaign=sandbox_qa",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["sandbox"] is True
    assert payload["orderId"] == "SANDBOX-ORDER-123"
    assert payload["approvalUrl"].startswith("https://www.sandbox.paypal.com/")
    assert calls[0]["method"] == "POST"
    assert calls[0]["path"] == "/v2/checkout/orders"
    assert calls[0]["payload"]["intent"] == "CAPTURE"
    assert calls[0]["payload"]["purchase_units"][0]["amount"]["currency_code"] == "USD"

    events = read_jsonl(tmp_path / "events.jsonl")
    assert [event["event"] for event in events] == ["PayPal Sandbox Checkout Started"]
    assert events[0]["paypal_order_id"] == "SANDBOX-ORDER-123"


def test_paypal_live_mode_is_blocked_without_explicit_future_approval(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    setattr(server, "PAYPAL_ENV", "live")
    setattr(server, "PAYPAL_LIVE_ENABLED", False)
    setattr(server, "PAYPAL_LIVE_CREDENTIALS_VERIFIED", False)
    setattr(server, "RENDER_ACCESS_VERIFIED", False)
    client = server.app.test_client()

    response = client.post("/api/create-paypal-order", json={"items": [{"id": "bpc-157", "quantity": 1}]})

    assert response.status_code == 403
    assert "Live PayPal checkout is disabled" in response.get_json()["error"]


def test_paypal_live_mode_requires_verified_credentials_and_render_access(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    setattr(server, "PAYPAL_ENV", "live")
    setattr(server, "PAYPAL_LIVE_ENABLED", True)
    setattr(server, "PAYPAL_LIVE_CREDENTIALS_VERIFIED", True)
    setattr(server, "RENDER_ACCESS_VERIFIED", False)

    client = server.app.test_client()

    response = client.post("/api/create-paypal-order", json={"items": [{"id": "bpc-157", "quantity": 1}]})

    assert response.status_code == 403
    assert "RENDER_ACCESS_VERIFIED" in response.get_json()["error"]


def test_manual_invoice_checkout_intent_records_payment_preference_without_public_rail_details(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    server.sync_record_and_event = lambda *args, **kwargs: {"profile": {"ok": False}, "event": {"ok": False}}
    client = server.app.test_client()

    response = client.post(
        "/api/manual-checkout-intent",
        json={
            "items": [{"id": "bpc-157", "quantity": 1}],
            "cartItems": [{"id": "bpc-157", "name": "BPC-157", "price": 44.99, "quantity": 1}],
            "email": "researcher@example.com",
            "emailConsent": True,
            "paymentPreference": "manual-invoice",
            "landingPath": "/checkout/code.html?utm_source=meta&utm_campaign=manual_qa",
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["manualCheckout"] is True
    assert payload["publicPaymentDetailsExposed"] is False
    assert payload["orderId"].startswith("manual_")

    events = read_jsonl(tmp_path / "events.jsonl")
    assert [event["event"] for event in events] == ["Manual Invoice Checkout Intent Captured"]
    assert events[0]["payment_provider"] == "manual_invoice"
    assert events[0]["payment_preference"] == "manual-invoice"
    assert events[0]["utm_source"] == "meta"


def test_paypal_capture_return_endpoint_captures_order_and_records_purchase_once(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    server.sync_record_and_event = lambda *args, **kwargs: {"profile": {"ok": False}, "event": {"ok": False}}
    client = server.app.test_client()

    checkout_event = {
        "event": "PayPal Sandbox Checkout Started",
        "paypal_order_id": "SANDBOX-ORDER-123",
        "email": "researcher@example.com",
        "cart_items": [{"id": "bpc-157", "name": "BPC-157", "quantity": 2}],
        "subtotal": 89.98,
        "shipping": 7.99,
        "discount": 0,
        "total": 97.97,
        "landing_path": "/checkout/code.html?utm_source=meta&utm_campaign=sandbox_qa",
        "utm_source": "meta",
        "utm_campaign": "sandbox_qa",
    }
    (tmp_path / "events.jsonl").write_text(json.dumps(checkout_event) + "\n", encoding="utf-8")

    calls = []

    def fake_paypal_api_request(method, path, payload=None):
        calls.append({"method": method, "path": path, "payload": payload})
        return {
            "id": "SANDBOX-ORDER-123",
            "status": "COMPLETED",
            "purchase_units": [{
                "payments": {
                    "captures": [{
                        "id": "CAPTURE-RETURN-123",
                        "status": "COMPLETED",
                        "amount": {"currency_code": "USD", "value": "97.97"},
                    }]
                }
            }],
        }

    server.paypal_api_request = fake_paypal_api_request

    response = client.post("/api/capture-paypal-order", json={"orderId": "SANDBOX-ORDER-123"})

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["purchaseRecorded"] is True
    assert payload["captureId"] == "CAPTURE-RETURN-123"
    assert calls == [{"method": "POST", "path": "/v2/checkout/orders/SANDBOX-ORDER-123/capture", "payload": {}}]

    events = read_jsonl(tmp_path / "events.jsonl")
    assert [event["event"] for event in events] == ["PayPal Sandbox Checkout Started", "Purchase Completed"]
    purchase = events[1]
    assert purchase["purchase_confirmation_source"] == "paypal_capture_api"
    assert purchase["paypal_order_id"] == "SANDBOX-ORDER-123"
    assert purchase["paypal_capture_id"] == "CAPTURE-RETURN-123"
    assert purchase["utm_source"] == "meta"

    duplicate = client.post("/api/capture-paypal-order", json={"orderId": "SANDBOX-ORDER-123"})
    assert duplicate.status_code == 200
    assert duplicate.get_json()["alreadyRecorded"] is True
    assert len(read_jsonl(tmp_path / "events.jsonl")) == 2


def test_paypal_capture_webhook_writes_webhook_confirmed_purchase_event(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    server.verify_paypal_webhook = lambda headers, payload: True
    server.sync_record_and_event = lambda *args, **kwargs: {"profile": {"ok": False}, "event": {"ok": False}}
    client = server.app.test_client()

    response = client.post(
        "/api/paypal/webhook",
        json={
            "id": "WH-SANDBOX-1",
            "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {
                "id": "CAPTURE-123",
                "status": "COMPLETED",
                "amount": {"currency_code": "USD", "value": "97.97"},
                "supplementary_data": {"related_ids": {"order_id": "SANDBOX-ORDER-123"}},
                "custom_id": json.dumps({
                    "email": "researcher@example.com",
                    "cart_items": [{"id": "bpc-157", "name": "BPC-157", "quantity": 2}],
                    "landing_path": "/checkout/code.html?utm_source=meta&utm_campaign=sandbox_qa",
                    "utm_source": "meta",
                    "utm_campaign": "sandbox_qa",
                }),
            },
        },
    )

    assert response.status_code == 200
    assert response.get_json()["received"] is True
    events = read_jsonl(tmp_path / "events.jsonl")
    assert len(events) == 1
    purchase = events[0]
    assert purchase["event"] == "Purchase Completed"
    assert purchase["purchase_confirmation_source"] == "paypal_webhook"
    assert purchase["payment_provider"] == "paypal"
    assert purchase["paypal_capture_id"] == "CAPTURE-123"
    assert purchase["paypal_order_id"] == "SANDBOX-ORDER-123"
    assert purchase["total"] == 97.97
    assert purchase["utm_source"] == "meta"


def test_meta_event_map_is_disabled_by_default_but_documents_purchase_mapping(monkeypatch, tmp_path):
    server = load_server_module(monkeypatch, tmp_path)
    client = server.app.test_client()

    response = client.get("/api/meta-event-map")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["enabled"] is False
    assert payload["dispatchMode"] == "disabled_review_only"
    assert payload["approvalRequired"] is True
    assert payload["events"]["Purchase Completed"]["metaEventName"] == "Purchase"
    assert payload["events"]["Purchase Completed"]["sendToMeta"] is False
    assert payload["events"]["Purchase Completed"]["confirmationRequired"] == "paypal_webhook"
