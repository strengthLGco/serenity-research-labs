#!/usr/bin/env python3
"""Local QA for Serenity readiness and lifecycle capture endpoints.

Starts a Flask test client in-process; no network server required. Does not call
Stripe unless real test keys are configured and checkout payload is requested.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Use local writable files for QA so Render /var/data settings are not required.
os.environ.setdefault("SERENITY_LEADS_FILE", str(ROOT / ".qa-data" / "leads.jsonl"))
os.environ.setdefault("SERENITY_INTEREST_FILE", str(ROOT / ".qa-data" / "interest.jsonl"))
os.environ.setdefault("SERENITY_EVENTS_FILE", str(ROOT / ".qa-data" / "events.jsonl"))
os.environ.setdefault("FLASK_ENV", "development")
os.environ.setdefault("DOMAIN", "http://localhost:8080")

import server  # noqa: E402


def pretty(obj: object) -> str:
    return json.dumps(obj, indent=2, sort_keys=True)


def main() -> int:
    app = server.app
    app.testing = True
    client = app.test_client()

    report: dict[str, object] = {"checks": []}

    readiness = client.get("/api/readiness")
    report["readiness_status"] = readiness.status_code
    report["readiness"] = readiness.get_json()

    lead_payload = {
        "name": "QA Lead",
        "email": "qa+serenity@example.com",
        "phone": "+19165550123",
        "smsConsent": True,
        "emailConsent": True,
        "promoCode": "SERENITY15",
        "captureContext": "qa_promo_unlock",
        "utm_source": "qa",
        "utm_medium": "script",
        "utm_campaign": "klaviyo_flow_qa",
    }
    lead = client.post("/api/lead-capture", json=lead_payload)
    report["lead_capture_status"] = lead.status_code
    report["lead_capture"] = lead.get_json()

    interest_payload = {
        "email": "qa+serenity@example.com",
        "phone": "+19165550123",
        "smsConsent": True,
        "emailConsent": True,
        "captureType": "preorder",
        "productId": "retatrutide",
        "productName": "Retatrutide 5mg",
        "quantityIntent": "2",
        "utm_source": "qa",
        "utm_medium": "script",
        "utm_campaign": "preorder_flow_qa",
    }
    interest = client.post("/api/interest-capture", json=interest_payload)
    report["interest_capture_status"] = interest.status_code
    report["interest_capture"] = interest.get_json()

    checkout_event_payload = {
        "event": "Started Checkout",
        "email": "qa+serenity@example.com",
        "phone": "+19165550123",
        "smsConsent": True,
        "cartItems": [{"id": "retatrutide", "name": "Retatrutide", "quantity": 1, "price": 79.99}],
        "subtotal": 79.99,
        "shipping": 9.99,
        "discount": 0,
        "total": 89.98,
        "utm_source": "qa",
        "utm_medium": "script",
        "utm_campaign": "abandoned_checkout_flow_qa",
    }
    checkout_event = client.post("/api/lifecycle-event", json=checkout_event_payload)
    report["checkout_event_status"] = checkout_event.status_code
    report["checkout_event"] = checkout_event.get_json()

    required_ok = [readiness.status_code == 200, lead.status_code == 200, interest.status_code == 200, checkout_event.status_code == 200]
    report["ok"] = all(required_ok)

    print(pretty(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
