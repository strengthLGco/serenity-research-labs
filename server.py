"""
Serenity Research Labs Flask server.

Responsibilities:
- Serve the static Serenity storefront.
- Capture compliant lead/interest/checkout lifecycle events.
- Keep payment collection approval-gated while processor status is unresolved.
- Support PayPal sandbox checkout QA when sandbox credentials are configured.

Live payment mode, public ads, and customer-facing checkout changes require
explicit approval and verified production tracking before launch.
"""

from __future__ import annotations

import os
import json
import uuid
import base64
import urllib.error
import urllib.request
from flask import Flask, send_from_directory, request, jsonify, redirect, make_response

from serenity_lifecycle import (
    EVENTS_FILE,
    INTEREST_FILE,
    LEADS_FILE,
    append_jsonl,
    build_consent_record,
    build_event,
    collect_attribution,
    compact_cart_items,
    get_request_ip,
    iso_now,
    looks_like_email,
    looks_like_phone,
    normalize_email,
    normalize_phone,
    normalize_phone_e164ish,
    normalize_text,
    query_value,
    SERENITY_BRAND_PROFILE,
    sync_record_and_event,
    truthy,
)

try:
    import stripe
except ImportError:
    print("\n⚠️  Stripe not installed. Run: pip install stripe\n")
    raise

# =============================================================================
# 🔑 STRIPE API KEYS — REPLACE THESE WITH YOUR REAL KEYS
# =============================================================================
# Test keys (start with sk_test_ and pk_test_) for development
# Live keys (start with sk_live_ and pk_live_) for production
#
# Get yours at: https://dashboard.stripe.com/apikeys
# =============================================================================
PAYMENT_PROVIDER = os.environ.get("PAYMENT_PROVIDER", "manual").strip().lower() or "manual"
PAYMENT_PROVIDER_STATUS = os.environ.get(
    "PAYMENT_PROVIDER_STATUS",
    "Stripe intentionally disabled; use preorder/manual payment workflow until a peptide-friendly processor is approved.",
).strip()
MANUAL_PAYMENT_INSTRUCTIONS = os.environ.get(
    "MANUAL_PAYMENT_INSTRUCTIONS",
    "Capture preorder/checkout intent, then follow up manually with compliant invoice/payment instructions.",
).strip()
stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "sk_tes..._KEY")
STRIPE_PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "pk_test_REPLACE_WITH_YOUR_PUBLISHABLE_KEY")
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "whsec_REPLACE_WITH_YOUR_WEBHOOK_SECRET")
PAYPAL_ENV = os.environ.get("PAYPAL_ENV", "sandbox").strip().lower() or "sandbox"
PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID", "").strip()
PAYPAL_CLIENT_SECRET = os.environ.get("PAYPAL_CLIENT_SECRET", "").strip()
PAYPAL_WEBHOOK_ID = os.environ.get("PAYPAL_WEBHOOK_ID", "").strip()
PAYPAL_LIVE_ENABLED = truthy(os.environ.get("PAYPAL_LIVE_ENABLED"))
PAYPAL_LIVE_CREDENTIALS_VERIFIED = truthy(os.environ.get("PAYPAL_LIVE_CREDENTIALS_VERIFIED"))
RENDER_ACCESS_VERIFIED = truthy(os.environ.get("RENDER_ACCESS_VERIFIED"))
META_EVENT_MAP_ENABLED = truthy(os.environ.get("META_EVENT_MAP_ENABLED"))

# Your domain — update this when you deploy
YOUR_DOMAIN = os.environ.get("DOMAIN", "http://localhost:8080")

# Promo code configuration
PROMO_CODE = os.environ.get("PROMO_CODE", "SERENITY10")
PROMO_DISCOUNT_PERCENT = int(os.environ.get("PROMO_DISCOUNT_PERCENT", "10"))
SERENITY_ADMIN_EXPORT_TOKEN = os.environ.get("SERENITY_ADMIN_EXPORT_TOKEN", "").strip()

# Server-side product catalog. Keep this as the single backend source of truth
# for checkout totals; storefront prices must match these values until Joshua's
# new price sheet is provided and approved for update.
PRODUCT_CATALOG = {
    "bac-water": {"name": "Bacteriostatic Water", "price": 999},
    "bpc-157": {"name": "BPC-157", "price": 4499},
    "bpc-tb-500": {"name": "BPC-157/TB-500", "price": 6999},
    "cjc-ipa": {"name": "CJC-1295 / Ipamorelin", "price": 5499},
    "ghk-cu": {"name": "GHK-Cu", "price": 3999},
    "glow": {"name": "G-LOW", "price": 8999},
    "glow-stack": {"name": "G-LOW", "price": 8999},
    "gym-stack": {"name": "The Gym Stack (BPC-157 + TB-500 + CJC/Ipa)", "price": 11999},
    "igf1-lr3": {"name": "IGF-1 LR3", "price": 6999},
    "mt2": {"name": "Melanotan II", "price": 3499},
    "nad-plus": {"name": "NAD+", "price": 4999},
    "retatrutide": {"name": "Retatrutide", "price": 7999},
    "semaglutide": {"name": "Semaglutide", "price": 6999},
    "tb-500": {"name": "TB-500", "price": 4999},
    "tirzepatide": {"name": "Tirzepatide", "price": 7999},
}


def get_product_catalog() -> dict:
    """Return a copy of the checkout product catalog without exposing secrets."""
    return {key: value.copy() for key, value in PRODUCT_CATALOG.items()}


def get_paypal_api_base() -> str:
    """Return the PayPal API base. Live stays approval-gated elsewhere."""
    if PAYPAL_ENV == "live":
        return "https://api-m.paypal.com"
    return "https://api-m.sandbox.paypal.com"


def get_paypal_checkout_base() -> str:
    if PAYPAL_ENV == "live":
        return "https://www.paypal.com"
    return "https://www.sandbox.paypal.com"


def paypal_credentials_configured() -> bool:
    return not any(is_placeholder_secret(value) for value in (PAYPAL_CLIENT_ID, PAYPAL_CLIENT_SECRET))


def paypal_live_checkout_allowed() -> bool:
    return PAYPAL_ENV == "sandbox" or all((PAYPAL_LIVE_ENABLED, PAYPAL_LIVE_CREDENTIALS_VERIFIED, RENDER_ACCESS_VERIFIED))


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")
app.secret_key = os.environ.get("FLASK_SECRET_KEY", os.urandom(32).hex())


# =============================================================================
# SECURITY HEADERS
# =============================================================================
@app.after_request
def add_security_headers(response: "Flask.response_class") -> "Flask.response_class":
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://js.stripe.com https://cdn.tailwindcss.com https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
        "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net; "
        "img-src 'self' data: https:; "
        "frame-src https://js.stripe.com; "
        "connect-src 'self' https://api.stripe.com; "
        "object-src 'none'; "
        "base-uri 'self'"
    )
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


# =============================================================================
# STATIC FILE SERVING (replaces python -m http.server)
# =============================================================================
@app.route("/")
def index():
    return redirect("/homepage/code.html")


@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(BASE_DIR, path)


def log_lifecycle_event(record: dict, event_name: str, extra: dict | None = None) -> dict:
    lifecycle_event = {**build_event(event_name, record, request), **(extra or {})}
    append_jsonl(EVENTS_FILE, lifecycle_event)
    try:
        klaviyo = sync_record_and_event(record, event_name, event_properties=lifecycle_event)
    except Exception as exc:
        klaviyo = {"profile": {"ok": False, "error": str(exc)}, "event": {"ok": False, "error": str(exc)}}
    return {"event": lifecycle_event, "klaviyo": klaviyo}


def extract_checkout_identity(data: dict) -> dict:
    return {
        "name": normalize_text(data.get("name"), max_length=120),
        "email": normalize_email(data.get("email")),
        "phone": normalize_phone_e164ish(data.get("phone")),
        "address": normalize_text(data.get("address"), max_length=160),
        "city": normalize_text(data.get("city"), max_length=120),
        "state": normalize_text(data.get("state"), max_length=120),
        "zip": normalize_text(data.get("zip"), max_length=40),
    }

def is_placeholder_secret(value: str) -> bool:
    return not value or "REPLACE" in value or value.endswith("_your_key_here")


def calculate_checkout_totals(data: dict) -> dict:
    """Calculate checkout totals server-side from PRODUCT_CATALOG."""
    products = get_product_catalog()
    items = data.get("items", [])
    total = 0
    line_items_description = []
    cart_items = []

    for item in items:
        product_id = item.get("id")
        quantity = int(item.get("quantity", 1) or 1)
        if quantity < 1:
            return {"error": "Quantity must be at least 1."}
        if product_id not in products:
            return {"error": f"Unknown product: {product_id}"}
        product = products[product_id]
        total += product["price"] * quantity
        line_items_description.append(f"{product['name']} x{quantity}")
        cart_items.append({"id": product_id, "name": product["name"], "price": round(product["price"] / 100, 2), "quantity": quantity})

    if total == 0:
        return {"error": "Cart is empty"}

    promo_code = str(data.get("promoCode", "")).strip().upper()
    discount = 0
    if promo_code == PROMO_CODE:
        if request.cookies.get("serenity_promo_unlocked") != "true":
            return {"error": "SERENITY10 requires SMS opt-in before checkout.", "status": 403}
        discount = int(total * PROMO_DISCOUNT_PERCENT / 100)
        total -= discount

    shipping = 799
    total += shipping
    if total < 50:
        return {"error": "Order total too low"}

    frontend_cart_items = compact_cart_items(data.get("cartItems"))
    return {
        "total": total,
        "discount": discount,
        "shipping": shipping,
        "promo_code": promo_code,
        "line_items_description": line_items_description,
        "cart_items": frontend_cart_items or compact_cart_items(cart_items),
        "subtotal": total - shipping + discount,
    }


def get_paypal_access_token() -> str:
    credentials = f"{PAYPAL_CLIENT_ID}:{PAYPAL_CLIENT_SECRET}".encode("utf-8")
    auth = base64.b64encode(credentials).decode("ascii")
    req = urllib.request.Request(
        f"{get_paypal_api_base()}/v1/oauth2/token",
        data=b"grant_type=client_credentials",
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload["access_token"]


def paypal_api_request(method: str, path: str, payload: dict | None = None) -> dict:
    token = get_paypal_access_token()
    body = json.dumps(payload or {}).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{get_paypal_api_base()}{path}",
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"PayPal API error {exc.code}: {raw[:500]}") from exc


def verify_paypal_webhook(headers: dict, payload: dict) -> bool:
    if not PAYPAL_WEBHOOK_ID or is_placeholder_secret(PAYPAL_WEBHOOK_ID):
        return False
    verification_payload = {
        "auth_algo": headers.get("Paypal-Auth-Algo") or headers.get("PAYPAL-AUTH-ALGO", ""),
        "cert_url": headers.get("Paypal-Cert-Url") or headers.get("PAYPAL-CERT-URL", ""),
        "transmission_id": headers.get("Paypal-Transmission-Id") or headers.get("PAYPAL-TRANSMISSION-ID", ""),
        "transmission_sig": headers.get("Paypal-Transmission-Sig") or headers.get("PAYPAL-TRANSMISSION-SIG", ""),
        "transmission_time": headers.get("Paypal-Transmission-Time") or headers.get("PAYPAL-TRANSMISSION-TIME", ""),
        "webhook_id": PAYPAL_WEBHOOK_ID,
        "webhook_event": payload,
    }
    result = paypal_api_request("POST", "/v1/notifications/verify-webhook-signature", verification_payload)
    return result.get("verification_status") == "SUCCESS"


def extract_paypal_custom_data(resource: dict) -> dict:
    raw = resource.get("custom_id") or "{}"
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}


def find_paypal_checkout_event(order_id: str) -> dict:
    if not order_id:
        return {}
    for event in reversed(read_jsonl_tail(EVENTS_FILE, limit=1000)):
        if event.get("paypal_order_id") == order_id:
            return event
    return {}


def build_paypal_capture_event_record(resource: dict) -> dict:
    custom = extract_paypal_custom_data(resource)
    amount = resource.get("amount") or {}
    related_ids = (resource.get("supplementary_data") or {}).get("related_ids") or {}
    order_id = normalize_text(related_ids.get("order_id") or custom.get("paypal_order_id"), max_length=120)
    checkout_event = find_paypal_checkout_event(order_id)
    merged = {**checkout_event, **custom}
    total = float(amount.get("value") or checkout_event.get("total") or 0)
    cart_items = compact_cart_items(merged.get("cart_items"))
    primary = cart_items[0] if cart_items else {}
    return {
        "record_type": "checkout_event",
        "created_at": iso_now(),
        "email": normalize_email(merged.get("email")),
        "phone": normalize_phone_e164ish(merged.get("phone")),
        "capture_context": "paypal_webhook",
        "product_context": normalize_text(primary.get("id"), max_length=160),
        "product_name": normalize_text(primary.get("name"), max_length=160),
        "cart_items": cart_items,
        "total": total,
        "subtotal": float(merged.get("subtotal") or 0),
        "shipping": float(merged.get("shipping") or 0),
        "discount": float(merged.get("discount") or 0),
        "payment_provider": "paypal",
        "payment_environment": PAYPAL_ENV,
        "paypal_capture_id": normalize_text(resource.get("id"), max_length=120),
        "paypal_order_id": order_id,
        "purchase_confirmation_source": "paypal_webhook",
        "source": normalize_text(merged.get("source") or "/checkout/code.html", max_length=255),
        "landing_path": normalize_text(merged.get("landing_path") or "/checkout/code.html", max_length=500),
        "page_title": normalize_text(merged.get("page_title") or "Checkout", max_length=200),
        "referrer": normalize_text(merged.get("referrer"), max_length=500),
        "referrer_domain": normalize_text(merged.get("referrer_domain"), max_length=255),
        "utm_source": normalize_text(merged.get("utm_source"), max_length=120),
        "utm_medium": normalize_text(merged.get("utm_medium"), max_length=120),
        "utm_campaign": normalize_text(merged.get("utm_campaign"), max_length=120),
        "utm_content": normalize_text(merged.get("utm_content"), max_length=120),
        "utm_term": normalize_text(merged.get("utm_term"), max_length=120),
        "affiliate_code": normalize_text(merged.get("affiliate_code"), max_length=120),
        "affiliate_source": normalize_text(merged.get("affiliate_source"), max_length=120),
        "ip": "paypal_webhook",
        "user_agent": "paypal_webhook",
    }


def paypal_purchase_already_recorded(capture_id: str = "", order_id: str = "") -> bool:
    """Prevent duplicate Purchase Completed events from capture-return + webhook retries."""
    for event in reversed(read_jsonl_tail(EVENTS_FILE, limit=1000)):
        if event.get("event") != "Purchase Completed":
            continue
        if capture_id and event.get("paypal_capture_id") == capture_id:
            return True
        if order_id and event.get("paypal_order_id") == order_id:
            return True
    return False


def record_paypal_purchase(resource: dict, confirmation_source: str) -> tuple[dict, bool]:
    """Write a server-confirmed PayPal Purchase event once; return record + created flag."""
    purchase_record = build_paypal_capture_event_record(resource)
    purchase_record["purchase_confirmation_source"] = confirmation_source
    capture_id = purchase_record.get("paypal_capture_id", "")
    order_id = purchase_record.get("paypal_order_id", "")
    if paypal_purchase_already_recorded(capture_id=capture_id, order_id=order_id):
        return purchase_record, False

    event = {
        "event": "Purchase Completed",
        "created_at": purchase_record["created_at"],
        **{key: purchase_record.get(key, "") for key in (
            "source", "landing_path", "page_title", "referrer", "referrer_domain", "utm_source", "utm_medium",
            "utm_campaign", "utm_content", "utm_term", "affiliate_code", "affiliate_source", "email",
            "cart_items", "total", "discount", "shipping", "payment_provider", "payment_environment",
            "paypal_capture_id", "paypal_order_id", "purchase_confirmation_source",
        )},
    }
    append_jsonl(EVENTS_FILE, event)
    try:
        sync_record_and_event(purchase_record, "Purchase Completed", event_properties=event)
    except Exception as exc:
        print(f"⚠️ Klaviyo PayPal purchase sync failed: {exc}")
    return purchase_record, True


def build_meta_event_map() -> dict:
    return {
        "enabled": META_EVENT_MAP_ENABLED,
        "dispatchMode": "server_dispatch_ready" if META_EVENT_MAP_ENABLED else "disabled_review_only",
        "approvalRequired": True,
        "note": "No Meta events are sent unless META_EVENT_MAP_ENABLED=true after QA and Joshua approval.",
        "events": {
            "Started Checkout": {"metaEventName": "InitiateCheckout", "sendToMeta": META_EVENT_MAP_ENABLED, "source": "checkout_start"},
            "Purchase Completed": {"metaEventName": "Purchase", "sendToMeta": META_EVENT_MAP_ENABLED, "confirmationRequired": "paypal_webhook"},
        },
    }


def read_jsonl_tail(path: str, limit: int = 250) -> list[dict]:
    if not os.path.exists(path):
        return []
    records = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                records.append({"_parse_error": True, "raw": line[:500]})
    return records[-limit:]


def require_admin_export_token() -> tuple[bool, str]:
    if not SERENITY_ADMIN_EXPORT_TOKEN:
        return False, "Admin export disabled. Set SERENITY_ADMIN_EXPORT_TOKEN to enable."
    provided = request.headers.get("X-Serenity-Admin-Token") or request.args.get("token", "")
    if provided != SERENITY_ADMIN_EXPORT_TOKEN:
        return False, "Unauthorized."
    return True, ""


def build_checkout_record(data: dict, *, event_name: str, cart_items: list | None = None) -> dict:
    identity = extract_checkout_identity(data)
    attribution = collect_attribution(data, request)
    consent = build_consent_record(data, identity["phone"])
    record = {
        "record_type": "checkout_event",
        "created_at": iso_now(),
        **identity,
        "promo_code": normalize_text(data.get("promoCode") or PROMO_CODE, max_length=80),
        "capture_context": normalize_text(data.get("captureContext") or data.get("capture_context") or "checkout", max_length=160),
        "product_context": normalize_text(data.get("productContext") or data.get("product_context") or data.get("productId") or data.get("product_id"), max_length=160),
        "product_id": normalize_text(data.get("productId") or data.get("product_id") or data.get("productContext") or data.get("product_context"), max_length=160),
        "product_name": normalize_text(data.get("productName") or data.get("product_name"), max_length=160),
        "cart_value": float(data.get("cartValue") or 0),
        "subtotal": float(data.get("subtotal") or 0),
        "shipping": float(data.get("shipping") or 0),
        "discount": float(data.get("discount") or 0),
        "total": float(data.get("total") or 0),
        "cart_items": cart_items or compact_cart_items(data.get("cartItems")),
        "payment_preference": normalize_text(data.get("preferredPayment") or data.get("paymentPreference") or data.get("payment_preference"), max_length=80),
        "payment_intent_id": normalize_text(data.get("paymentIntentId"), max_length=120),
        "order_id": normalize_text(data.get("orderId"), max_length=120),
        "failure_stage": normalize_text(data.get("failureStage"), max_length=120),
        "failure_reason": normalize_text(data.get("failureReason"), max_length=300),
        "ip": get_request_ip(request),
        "user_agent": request.headers.get("User-Agent", "")[:500],
        **attribution,
        **consent,
    }
    if event_name == "Started Checkout" and record["cart_items"]:
        primary = record["cart_items"][0]
        record["product_context"] = normalize_text(primary.get("id"), max_length=160)
        record["product_name"] = normalize_text(primary.get("name"), max_length=160)
    return record


def build_payment_intent_event_record(payment_intent: dict, event_name: str) -> dict:
    metadata = payment_intent.get("metadata") or {}
    items = []
    try:
        items = json.loads(metadata.get("cart_items", "[]"))
    except Exception:
        items = []
    receipt_email = normalize_email(payment_intent.get("receipt_email"))
    shipping = payment_intent.get("shipping") or {}
    shipping_address = shipping.get("address") or {}
    amount = float((payment_intent.get("amount") or 0) / 100)
    record = {
        "record_type": "purchase_event",
        "created_at": iso_now(),
        "name": normalize_text(shipping.get("name"), max_length=120),
        "email": receipt_email,
        "phone": normalize_phone_e164ish(payment_intent.get("customer_phone") or metadata.get("phone")),
        "promo_code": normalize_text(metadata.get("promo_code"), max_length=80),
        "capture_context": "stripe_webhook",
        "cart_value": float(metadata.get("cart_value") or 0),
        "subtotal": float(metadata.get("subtotal") or 0),
        "shipping": float(metadata.get("shipping_cents") or 0) / 100,
        "discount": float(metadata.get("discount_cents") or 0) / 100,
        "total": amount,
        "cart_items": compact_cart_items(items),
        "payment_intent_id": normalize_text(payment_intent.get("id"), max_length=120),
        "order_id": normalize_text(payment_intent.get("id"), max_length=120),
        "failure_stage": normalize_text(metadata.get("failure_stage"), max_length=120),
        "failure_reason": normalize_text((payment_intent.get("last_payment_error") or {}).get("message"), max_length=300),
        "source": normalize_text(metadata.get("source") or "/checkout/code.html", max_length=255),
        "landing_path": normalize_text(metadata.get("landing_path") or "/checkout/code.html", max_length=500),
        "page_title": normalize_text(metadata.get("page_title") or "Checkout", max_length=200),
        "referrer": normalize_text(metadata.get("referrer"), max_length=500),
        "referrer_domain": normalize_text(metadata.get("referrer_domain"), max_length=255),
        "utm_source": normalize_text(metadata.get("utm_source"), max_length=120),
        "utm_medium": normalize_text(metadata.get("utm_medium"), max_length=120),
        "utm_campaign": normalize_text(metadata.get("utm_campaign"), max_length=120),
        "utm_content": normalize_text(metadata.get("utm_content"), max_length=120),
        "utm_term": normalize_text(metadata.get("utm_term"), max_length=120),
        "affiliate_code": normalize_text(metadata.get("affiliate_code"), max_length=120),
        "affiliate_source": normalize_text(metadata.get("affiliate_source"), max_length=120),
        "address": normalize_text(shipping_address.get("line1"), max_length=160),
        "city": normalize_text(shipping_address.get("city"), max_length=120),
        "state": normalize_text(shipping_address.get("state"), max_length=120),
        "zip": normalize_text(shipping_address.get("postal_code"), max_length=40),
        "ip": "stripe_webhook",
        "user_agent": "stripe_webhook",
    }
    if record["cart_items"]:
        primary = record["cart_items"][0]
        record["product_context"] = normalize_text(primary.get("id"), max_length=160)
        record["product_name"] = normalize_text(primary.get("name"), max_length=160)
    return record


@app.route("/api/lifecycle-event", methods=["POST"])
def lifecycle_event():
    data = request.get_json(silent=True) or {}
    event_name = normalize_text(data.get("event"), max_length=120)
    allowed_events = {
        "Viewed Product",
        "Added To Cart",
        "Started Checkout",
        "Checkout Abandoned",
        "Purchase Completed",
        "Order Failed",
        "Product Restocked",
        "Promo Unlocked",
        "Checkout Inquiry Prepared",
    }
    if event_name not in allowed_events:
        return jsonify({"error": "Unsupported lifecycle event."}), 400

    record = build_checkout_record(data, event_name=event_name)
    extra = {
        "email": record["email"],
        "phone": record["phone"],
        "product_context": record.get("product_context", ""),
        "product_name": record.get("product_name", ""),
        "capture_context": record["capture_context"],
        "promo_code": record["promo_code"],
        "cart_value": record["cart_value"],
        "subtotal": record["subtotal"],
        "shipping": record["shipping"],
        "discount": record["discount"],
        "total": record["total"],
        "cart_items": record["cart_items"],
        "payment_intent_id": record["payment_intent_id"],
        "failure_stage": record["failure_stage"],
        "failure_reason": record["failure_reason"],
        "email_consent": record["email_consent"],
        "email_consent_text": record["email_consent_text"],
        "email_consent_timestamp": record["email_consent_timestamp"],
        "email_consent_source": record["email_consent_source"],
        "sms_consent": record["sms_consent"],
        "sms_consent_text": record["sms_consent_text"],
        "sms_consent_timestamp": record["sms_consent_timestamp"],
        "sms_consent_source": record["sms_consent_source"],
        "affiliate_code": record.get("affiliate_code", ""),
        "affiliate_source": record.get("affiliate_source", ""),
    }
    result = log_lifecycle_event(record, event_name, extra=extra)
    return jsonify({"ok": True, "event": result["event"], "klaviyo": result["klaviyo"]})


# =============================================================================
# READINESS + ADMIN EXPORT
# =============================================================================

@app.route("/api/readiness", methods=["GET"])
def readiness():
    """Non-secret launch-readiness snapshot for checkout, capture, and lifecycle wiring."""
    data_dir_status = {}
    for label, path in {"leads": LEADS_FILE, "interest": INTEREST_FILE, "events": EVENTS_FILE}.items():
        parent = os.path.dirname(path)
        data_dir_status[label] = {
            "path": path,
            "directory_exists": os.path.isdir(parent),
            "directory_writable": os.access(parent if os.path.isdir(parent) else os.path.dirname(parent) or ".", os.W_OK),
            "record_count": len(read_jsonl_tail(path, limit=100000)) if os.path.exists(path) else 0,
        }
    return jsonify({
        "ok": True,
        "domain": YOUR_DOMAIN,
        "payment": {
            "provider": PAYMENT_PROVIDER,
            "provider_status": PAYMENT_PROVIDER_STATUS,
            "manual_payment_instructions": MANUAL_PAYMENT_INSTRUCTIONS,
            "stripe_required": PAYMENT_PROVIDER == "stripe",
            "stripe_secret_key_set": not is_placeholder_secret(stripe.api_key),
            "stripe_publishable_key_set": not is_placeholder_secret(STRIPE_PUBLISHABLE_KEY),
            "stripe_webhook_secret_set": not is_placeholder_secret(STRIPE_WEBHOOK_SECRET),
            "paypal_required": PAYMENT_PROVIDER == "paypal",
            "paypal_environment": PAYPAL_ENV,
            "paypal_sandbox_only_until_approval": not paypal_live_checkout_allowed(),
            "paypal_live_enabled_flag": PAYPAL_LIVE_ENABLED,
            "paypal_live_credentials_verified": PAYPAL_LIVE_CREDENTIALS_VERIFIED,
            "render_access_verified": RENDER_ACCESS_VERIFIED,
            "paypal_live_activation_ready": PAYPAL_ENV == "live" and paypal_credentials_configured() and paypal_live_checkout_allowed(),
            "paypal_client_id_set": bool(PAYPAL_CLIENT_ID) and not is_placeholder_secret(PAYPAL_CLIENT_ID),
            "paypal_client_secret_set": bool(PAYPAL_CLIENT_SECRET) and not is_placeholder_secret(PAYPAL_CLIENT_SECRET),
            "paypal_webhook_id_set": bool(PAYPAL_WEBHOOK_ID) and not is_placeholder_secret(PAYPAL_WEBHOOK_ID),
            "checkout_endpoint": "/api/create-paypal-order" if PAYMENT_PROVIDER == "paypal" else ("/api/create-payment-intent" if PAYMENT_PROVIDER == "stripe" else "disabled_until_processor_selected"),
            "manual_checkout_endpoint": "/api/manual-checkout-intent",
            "webhook_endpoint": "/api/paypal/webhook" if PAYMENT_PROVIDER == "paypal" else ("/api/webhook" if PAYMENT_PROVIDER == "stripe" else "disabled_until_processor_selected"),
            "recommended_checkout_mode": "paypal_checkout_with_manual_invoice_fallback" if PAYMENT_PROVIDER == "paypal" and paypal_credentials_configured() and paypal_live_checkout_allowed() else ("preorder_capture_then_manual_followup" if PAYMENT_PROVIDER != "stripe" else "stripe_payment_intent"),
        },
        "meta_event_map": build_meta_event_map(),
        "capture": {
            "lead_capture_endpoint": "/api/lead-capture",
            "interest_capture_endpoint": "/api/interest-capture",
            "email_required_for_interest": True,
            "sms_requires_explicit_consent": True,
            "local_jsonl_storage": data_dir_status,
        },
        "lifecycle": {
            "klaviyo_api_key_set": bool(os.environ.get("KLAVIYO_PRIVATE_API_KEY", "").strip()),
            "default_list_set": bool(os.environ.get("KLAVIYO_DEFAULT_LIST_ID", "").strip()),
            "sms_list_set": bool(os.environ.get("KLAVIYO_SMS_LIST_ID", "").strip()),
            "back_in_stock_list_set": bool(os.environ.get("KLAVIYO_BACK_IN_STOCK_LIST_ID", "").strip()),
            "preorder_list_set": bool(os.environ.get("KLAVIYO_PREORDER_LIST_ID", "").strip()),
            "purchasers_list_set": bool(os.environ.get("KLAVIYO_PURCHASERS_LIST_ID", "").strip()),
            "high_intent_nonbuyers_list_set": bool(os.environ.get("KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID", "").strip()),
            "brand_profile": SERENITY_BRAND_PROFILE,
            "sms_provider": "Klaviyo SMS list sync when configured",
        },
        "admin_export_enabled": bool(SERENITY_ADMIN_EXPORT_TOKEN),
    })


@app.route("/api/admin/lifecycle-export", methods=["GET"])
def lifecycle_export():
    """Token-gated JSON export for local leads, preorder/waitlist interest, and events."""
    authorized, error = require_admin_export_token()
    if not authorized:
        status = 401 if SERENITY_ADMIN_EXPORT_TOKEN else 503
        return jsonify({"error": error}), status
    limit = min(int(request.args.get("limit", "500") or 500), 5000)
    return jsonify({
        "ok": True,
        "generated_at": iso_now(),
        "leads": read_jsonl_tail(LEADS_FILE, limit=limit),
        "interest": read_jsonl_tail(INTEREST_FILE, limit=limit),
        "events": read_jsonl_tail(EVENTS_FILE, limit=limit),
    })


# =============================================================================
# AGE VERIFICATION
# =============================================================================

@app.route("/api/verify-age", methods=["POST"])
def verify_age():
    """Set a signed cookie confirming age verification."""
    resp = make_response(jsonify({"verified": True}))
    secure_cookie = request.is_secure or os.environ.get("FLASK_ENV") == "production"
    resp.set_cookie(
        "age_verified",
        "true",
        max_age=86400 * 30,
        httponly=True,
        secure=secure_cookie,
        samesite="Strict",
    )
    return resp


@app.route("/api/age-status", methods=["GET"])
def age_status():
    """Check if the user has a valid age verification cookie."""
    verified = request.cookies.get("age_verified") == "true"
    return jsonify({"verified": verified})


@app.route("/api/lead-capture", methods=["GET", "POST"])
def lead_capture():
    """Capture email and/or SMS opt-ins with attribution; SMS unlocks the private offer."""
    data = request.args.to_dict(flat=True) if request.method == "GET" else (request.get_json(silent=True) or {})
    name = normalize_text(data.get("name"), max_length=120)
    email = normalize_email(data.get("email"))
    phone = normalize_phone(data.get("phone"))
    email_consent_requested = truthy(data.get("emailConsent") if data.get("emailConsent") is not None else data.get("email_consent"))
    sms_consent_requested = truthy(data.get("smsConsent") if data.get("smsConsent") is not None else data.get("sms_consent"))

    if not email and not phone:
        return jsonify({"error": "Add an email or mobile number before submitting."}), 400
    if email and not looks_like_email(email):
        return jsonify({"error": "Enter a valid email address, or leave email blank."}), 400
    if not looks_like_phone(phone):
        return jsonify({"error": "Enter a valid phone number."}), 400
    if email and not email_consent_requested and not sms_consent_requested:
        return jsonify({"error": "Choose email updates or SMS updates before submitting."}), 400
    if phone and sms_consent_requested is False and not email_consent_requested:
        return jsonify({"error": "Choose email updates or SMS updates before submitting."}), 400
    if email_consent_requested and not email:
        return jsonify({"error": "Email consent requires a valid email address."}), 400
    if sms_consent_requested and not phone:
        return jsonify({"error": "SMS consent requires a valid mobile number."}), 400

    attribution = collect_attribution(data, request)
    consent = build_consent_record(data, phone)
    email_for_record = email if consent["email_consent"] else ""
    lead = {
        "record_type": "lead_capture",
        "created_at": iso_now(),
        "name": name,
        "email": email_for_record,
        "phone": phone,
        "promo_code": normalize_text(data.get("promoCode") or PROMO_CODE, max_length=80),
        "source_tag": normalize_text(data.get("sourceTag") or data.get("source_tag") or data.get("captureContext") or data.get("capture_context"), max_length=120),
        "product_context": normalize_text(data.get("productContext"), max_length=160),
        "capture_context": normalize_text(data.get("captureContext"), max_length=160),
        "quantity_intent": normalize_text(data.get("quantityIntent"), max_length=80),
        "ip": get_request_ip(request),
        "user_agent": request.headers.get("User-Agent", "")[:500],
        **attribution,
        **consent,
    }
    append_jsonl(LEADS_FILE, lead)
    lifecycle_result = log_lifecycle_event(
        lead,
        "Lead Captured",
        extra={
            "email": email_for_record,
            "phone": phone,
            "email_consent": lead["email_consent"],
            "source_tag": lead["source_tag"],
            "product_context": lead["product_context"],
            "capture_context": lead["capture_context"],
            "promo_code": lead["promo_code"],
            "sms_consent": lead["sms_consent"],
            "affiliate_code": lead.get("affiliate_code", ""),
            "affiliate_source": lead.get("affiliate_source", ""),
        },
    )
    unlocked = bool(lead["sms_consent"])
    if unlocked:
        log_lifecycle_event(
            lead,
            "Promo Unlocked",
            extra={
                "email": email_for_record,
                "phone": phone,
                "promo_code": lead["promo_code"],
                "capture_context": lead["capture_context"],
                "source_tag": lead["source_tag"],
                "affiliate_code": lead.get("affiliate_code", ""),
                "affiliate_source": lead.get("affiliate_source", ""),
            },
        )

    resp = make_response(jsonify({"ok": True, "unlocked": unlocked, "emailCaptured": bool(lead["email_consent"]), "smsCaptured": bool(lead["sms_consent"]), "promoCode": PROMO_CODE if unlocked else "", "klaviyo": lifecycle_result["klaviyo"]}))
    secure_cookie = request.is_secure or os.environ.get("FLASK_ENV") == "production"
    if unlocked:
        resp.set_cookie(
            "serenity_promo_unlocked",
            "true",
            max_age=86400 * 90,
            httponly=True,
            secure=secure_cookie,
            samesite="Lax",
        )
    return resp


@app.route("/api/interest-capture", methods=["POST"])
def interest_capture():
    """Capture sold-out waitlist or preorder demand with SMS/email consent metadata."""
    data = request.get_json(silent=True) or {}
    name = normalize_text(data.get("name"), max_length=120)
    email = normalize_email(data.get("email"))
    phone = normalize_phone(data.get("phone"))
    capture_type = normalize_text(data.get("captureType") or data.get("interestType") or "back_in_stock", max_length=40).lower().replace("-", "_")
    product_id = normalize_text(data.get("productId"), max_length=120)
    product_name = normalize_text(data.get("productName"), max_length=160)

    if capture_type not in {"back_in_stock", "preorder"}:
        return jsonify({"error": "Invalid interest type."}), 400
    if not product_id or not product_name:
        return jsonify({"error": "Missing product context."}), 400
    if not email:
        return jsonify({"error": "Email is required for preorder/restock updates."}), 400
    if not looks_like_email(email):
        return jsonify({"error": "Enter a valid email address."}), 400
    if phone and not looks_like_phone(phone):
        return jsonify({"error": "Enter a valid phone number, or leave phone blank."}), 400

    attribution = collect_attribution(data, request)
    consent = build_consent_record(data, phone)
    record = {
        "record_type": "interest_capture",
        "lead_id": str(uuid.uuid4()),
        "created_at": iso_now(),
        "status": "preorder" if capture_type == "preorder" else "waitlist",
        "email_consent": True,
        "name": name,
        "email": email,
        "phone": phone,
        "capture_type": capture_type,
        "interest_type": capture_type,
        "product_id": product_id,
        "product_context": product_id,
        "product_name": product_name,
        "product_sku": normalize_text(data.get("productSku") or product_id, max_length=120),
        "sku": normalize_text(data.get("productSku") or product_id, max_length=120),
        "product_desc": normalize_text(data.get("productDesc"), max_length=200),
        "product_price": normalize_text(data.get("productPrice"), max_length=40),
        "capture_context": normalize_text(data.get("captureContext") or f"product_detail_{capture_type}", max_length=160),
        "quantity_intent": normalize_text(data.get("quantityIntent"), max_length=80),
        "target_restock_eta": normalize_text(data.get("targetRestockEta"), max_length=120),
        "promo_code": normalize_text(data.get("promoCode") or PROMO_CODE, max_length=80),
        "ip": get_request_ip(request),
        "user_agent": request.headers.get("User-Agent", "")[:500],
        **attribution,
        **consent,
    }
    append_jsonl(INTEREST_FILE, record)
    event_name = "Back In Stock Requested" if capture_type == "back_in_stock" else "Preorder Interest Submitted"
    lifecycle_result = log_lifecycle_event(
        record,
        event_name,
        extra={
            "lead_id": record["lead_id"],
            "status": record["status"],
            "capture_type": capture_type,
            "interest_type": capture_type,
            "product_id": product_id,
            "product_context": product_id,
            "product_name": product_name,
            "email": email,
            "phone": phone,
            "sms_consent": record["sms_consent"],
            "quantity_intent": record["quantity_intent"],
            "promo_code": record["promo_code"],
            "affiliate_code": record.get("affiliate_code", ""),
            "affiliate_source": record.get("affiliate_source", ""),
        },
    )

    message = "You’re on the list. We’ll reach out as soon as it’s available." if capture_type == "back_in_stock" else "Preorder request saved. We’ll follow up with next steps and availability updates."
    return jsonify({"ok": True, "captureType": capture_type, "message": message, "promoCode": record["promo_code"], "klaviyo": lifecycle_result["klaviyo"]})


# =============================================================================
# STRIPE API ENDPOINTS
# =============================================================================
# =============================================================================

@app.route("/api/config", methods=["GET"])
def get_config():
    """Send checkout configuration to frontend without exposing secrets."""
    return jsonify({
        "paymentProvider": PAYMENT_PROVIDER,
        "paymentProviderStatus": PAYMENT_PROVIDER_STATUS,
        "manualPaymentInstructions": MANUAL_PAYMENT_INSTRUCTIONS,
        "publishableKey": STRIPE_PUBLISHABLE_KEY if PAYMENT_PROVIDER == "stripe" else "",
        "paypal": {
            "environment": PAYPAL_ENV,
            "clientIdSet": bool(PAYPAL_CLIENT_ID) and not is_placeholder_secret(PAYPAL_CLIENT_ID),
            "checkoutEndpoint": "/api/create-paypal-order" if PAYMENT_PROVIDER == "paypal" else "",
            "sandboxOnlyUntilApproval": not paypal_live_checkout_allowed(),
            "liveActivationReady": PAYPAL_ENV == "live" and paypal_credentials_configured() and paypal_live_checkout_allowed(),
            "liveCredentialsVerified": PAYPAL_LIVE_CREDENTIALS_VERIFIED,
            "renderAccessVerified": RENDER_ACCESS_VERIFIED,
        },
        "manualCheckoutEndpoint": "/api/manual-checkout-intent",
        "metaEventMap": build_meta_event_map(),
    })


@app.route("/api/meta-event-map", methods=["GET"])
def meta_event_map():
    """Review-only Meta event mapping. Does not dispatch to Meta by default."""
    return jsonify(build_meta_event_map())


@app.route("/api/manual-checkout-intent", methods=["POST"])
def manual_checkout_intent():
    """Capture order intent for manual invoice/payment follow-up without exposing private rails publicly."""
    data = request.get_json(silent=True) or {}
    totals = calculate_checkout_totals(data)
    if "error" in totals:
        return jsonify({"error": totals["error"]}), totals.get("status", 400)

    order_id = f"manual_{uuid.uuid4().hex[:12]}"
    checkout_record = build_checkout_record(
        {
            **data,
            "cartValue": round(totals["subtotal"] / 100, 2),
            "subtotal": round(totals["subtotal"] / 100, 2),
            "shipping": round(totals["shipping"] / 100, 2),
            "discount": round(totals["discount"] / 100, 2),
            "total": round(totals["total"] / 100, 2),
            "orderId": order_id,
        },
        event_name="Started Checkout",
        cart_items=totals["cart_items"],
    )
    event = build_event("Manual Invoice Checkout Intent Captured", checkout_record, request)
    event.update({
        "order_id": order_id,
        "payment_provider": "manual_invoice",
        "payment_preference": checkout_record.get("payment_preference", ""),
        "total": checkout_record["total"],
        "cart_items": checkout_record["cart_items"],
        "email": checkout_record["email"],
    })
    append_jsonl(EVENTS_FILE, event)
    try:
        klaviyo = sync_record_and_event(
            checkout_record,
            "Manual Invoice Checkout Intent Captured",
            event_properties={
                "order_id": order_id,
                "total": checkout_record["total"],
                "cart_items": checkout_record["cart_items"],
                "payment_preference": checkout_record.get("payment_preference", ""),
                "payment_provider_status": PAYMENT_PROVIDER_STATUS,
            },
        )
    except Exception as exc:
        klaviyo = {"profile": {"ok": False, "error": str(exc)}, "event": {"ok": False, "error": str(exc)}}

    return jsonify({
        "ok": True,
        "manualCheckout": True,
        "orderId": order_id,
        "total": totals["total"],
        "discount": totals["discount"],
        "shipping": totals["shipping"],
        "message": MANUAL_PAYMENT_INSTRUCTIONS,
        "publicPaymentDetailsExposed": False,
        "klaviyo": klaviyo,
    })


@app.route("/api/create-paypal-order", methods=["POST"])
def create_paypal_order():
    """Create a PayPal sandbox Checkout order; live mode is disabled until explicit approval."""
    if PAYMENT_PROVIDER != "paypal":
        return jsonify({"error": "PayPal checkout is not the selected payment provider."}), 409
    if not paypal_live_checkout_allowed():
        return jsonify({"error": "Live PayPal checkout is disabled until PAYPAL_LIVE_ENABLED, PAYPAL_LIVE_CREDENTIALS_VERIFIED, and RENDER_ACCESS_VERIFIED are all true."}), 403
    if not paypal_credentials_configured():
        return jsonify({"error": "PayPal credentials are not configured."}), 503

    data = request.get_json(silent=True) or {}
    totals = calculate_checkout_totals(data)
    if "error" in totals:
        return jsonify({"error": totals["error"]}), totals.get("status", 400)

    custom_data = {
        "email": normalize_email(data.get("email")),
        "phone": normalize_phone(data.get("phone")),
        "cart_items": totals["cart_items"],
        "subtotal": round(totals["subtotal"] / 100, 2),
        "shipping": round(totals["shipping"] / 100, 2),
        "discount": round(totals["discount"] / 100, 2),
        "source": normalize_text(data.get("source"), max_length=255),
        "landing_path": normalize_text(data.get("landingPath"), max_length=500),
        "page_title": normalize_text(data.get("pageTitle"), max_length=200),
        "referrer": normalize_text(data.get("referrer"), max_length=500),
        "referrer_domain": normalize_text(data.get("referrerDomain"), max_length=255),
        "utm_source": normalize_text(data.get("utmSource") or query_value(data.get("landingPath", ""), "utm_source"), max_length=120),
        "utm_medium": normalize_text(data.get("utmMedium") or query_value(data.get("landingPath", ""), "utm_medium"), max_length=120),
        "utm_campaign": normalize_text(data.get("utmCampaign") or query_value(data.get("landingPath", ""), "utm_campaign"), max_length=120),
        "utm_content": normalize_text(data.get("utmContent") or query_value(data.get("landingPath", ""), "utm_content"), max_length=120),
        "utm_term": normalize_text(data.get("utmTerm") or query_value(data.get("landingPath", ""), "utm_term"), max_length=120),
        "affiliate_code": normalize_text(data.get("affiliateCode") or data.get("affiliate_code"), max_length=120),
        "affiliate_source": normalize_text(data.get("affiliateSource") or data.get("affiliate_source"), max_length=120),
        "payment_preference": normalize_text(data.get("preferredPayment") or data.get("paymentPreference") or data.get("payment_preference"), max_length=80),
    }
    paypal_reference_id = f"sr_{uuid.uuid4().hex[:24]}"
    order_payload = {
        "intent": "CAPTURE",
        "purchase_units": [{
            "description": "Serenity Research Labs research-use checkout",
            "custom_id": paypal_reference_id,
            "amount": {
                "currency_code": "USD",
                "value": f"{totals['total'] / 100:.2f}",
                "breakdown": {
                    "item_total": {"currency_code": "USD", "value": f"{totals['subtotal'] / 100:.2f}"},
                    "shipping": {"currency_code": "USD", "value": f"{totals['shipping'] / 100:.2f}"},
                    "discount": {"currency_code": "USD", "value": f"{totals['discount'] / 100:.2f}"},
                },
            },
        }],
        "application_context": {
            "brand_name": "Serenity Research Labs",
            "landing_page": "NO_PREFERENCE",
            "user_action": "PAY_NOW",
            "return_url": f"{YOUR_DOMAIN}/checkout/success.html",
            "cancel_url": f"{YOUR_DOMAIN}/checkout/code.html?paypal_cancelled=1",
        },
    }

    try:
        order = paypal_api_request("POST", "/v2/checkout/orders", order_payload)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

    order_id = order.get("id", "")
    approval_url = next((link.get("href") for link in order.get("links", []) if link.get("rel") == "approve"), "")
    checkout_record = build_checkout_record(
        {
            **data,
            "cartValue": round(totals["subtotal"] / 100, 2),
            "subtotal": round(totals["subtotal"] / 100, 2),
            "shipping": round(totals["shipping"] / 100, 2),
            "discount": round(totals["discount"] / 100, 2),
            "total": round(totals["total"] / 100, 2),
            "orderId": order_id,
        },
        event_name="Started Checkout",
        cart_items=totals["cart_items"],
    )
    event_name = "PayPal Sandbox Checkout Started" if PAYPAL_ENV == "sandbox" else "PayPal Live Checkout Started"
    event = build_event(event_name, checkout_record, request)
    event.update({
        "paypal_order_id": order_id,
        "paypal_reference_id": paypal_reference_id,
        "payment_provider": "paypal",
        "payment_environment": PAYPAL_ENV,
        "total": checkout_record["total"],
        "cart_items": checkout_record["cart_items"],
        "email": checkout_record["email"],
        "utm_source": checkout_record.get("utm_source", ""),
        "utm_campaign": checkout_record.get("utm_campaign", ""),
        **custom_data,
    })
    append_jsonl(EVENTS_FILE, event)

    return jsonify({
        "ok": True,
        "sandbox": PAYPAL_ENV == "sandbox",
        "orderId": order_id,
        "approvalUrl": approval_url,
        "total": totals["total"],
        "discount": totals["discount"],
        "shipping": totals["shipping"],
        "message": "PayPal sandbox order created. Purchase only records after server-side capture or verified PayPal webhook confirmation.",
    })


@app.route("/api/capture-paypal-order", methods=["POST"])
def capture_paypal_order():
    """Capture an approved PayPal sandbox order and record server-confirmed Purchase once."""
    if PAYMENT_PROVIDER != "paypal":
        return jsonify({"error": "PayPal checkout is not the selected payment provider."}), 409
    if not paypal_live_checkout_allowed():
        return jsonify({"error": "Live PayPal checkout is disabled until PAYPAL_LIVE_ENABLED, PAYPAL_LIVE_CREDENTIALS_VERIFIED, and RENDER_ACCESS_VERIFIED are all true."}), 403
    if not paypal_credentials_configured():
        return jsonify({"error": "PayPal credentials are not configured."}), 503

    data = request.get_json(silent=True) or {}
    order_id = normalize_text(data.get("orderId") or data.get("token"), max_length=120)
    if not order_id:
        return jsonify({"error": "Missing PayPal order id."}), 400

    checkout_event = find_paypal_checkout_event(order_id)
    if not checkout_event:
        return jsonify({"error": "PayPal checkout event not found for this order id."}), 404

    try:
        capture = paypal_api_request("POST", f"/v2/checkout/orders/{order_id}/capture", {})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

    captures = []
    for unit in capture.get("purchase_units", []) or []:
        payments = unit.get("payments") or {}
        captures.extend(payments.get("captures") or [])
    completed_capture = next((item for item in captures if item.get("status") == "COMPLETED"), captures[0] if captures else {})
    if not completed_capture:
        return jsonify({"error": "PayPal order capture response did not include a capture."}), 502
    completed_capture.setdefault("supplementary_data", {}).setdefault("related_ids", {})["order_id"] = order_id
    purchase_record, created = record_paypal_purchase(completed_capture, "paypal_capture_api")

    return jsonify({
        "ok": True,
        "purchaseRecorded": created,
        "alreadyRecorded": not created,
        "sandbox": PAYPAL_ENV == "sandbox",
        "orderId": order_id,
        "captureId": purchase_record.get("paypal_capture_id", ""),
        "total": purchase_record.get("total", 0),
        "message": "PayPal order captured server-side. Purchase event is recorded once after server confirmation.",
    })


@app.route("/api/paypal/webhook", methods=["POST"])
def paypal_webhook():
    """Handle PayPal webhooks. Purchase only fires after verified PAYMENT.CAPTURE.COMPLETED."""
    payload = request.get_json(silent=True) or {}
    if not verify_paypal_webhook(request.headers, payload):
        return jsonify({"error": "Invalid PayPal webhook signature."}), 400

    if payload.get("event_type") == "PAYMENT.CAPTURE.COMPLETED":
        resource = payload.get("resource") or {}
        record_paypal_purchase(resource, "paypal_webhook")

    return jsonify({"received": True})


@app.route("/api/create-payment-intent", methods=["POST"])
def create_payment_intent():
    """
    Create a Stripe PaymentIntent for the order.
    The frontend sends cart data, we calculate the total server-side
    (NEVER trust client-side totals) and create the intent.
    """
    try:
        data = request.get_json()

        # Server-side product catalog validation. Prices live in PRODUCT_CATALOG
        # so checkout, tests, and future price-sheet updates do not drift.
        PRODUCTS = get_product_catalog()

        # Calculate total from cart items (server-side validation)
        items = data.get("items", [])
        total = 0
        line_items_description = []

        for item in items:
            product_id = item.get("id")
            quantity = item.get("quantity", 1)

            if product_id not in PRODUCTS:
                return jsonify({"error": f"Unknown product: {product_id}"}), 400

            product = PRODUCTS[product_id]
            total += product["price"] * quantity
            line_items_description.append(f"{product['name']} x{quantity}")

        if total == 0:
            return jsonify({"error": "Cart is empty"}), 400

        # Apply promo code if provided
        promo_code = data.get("promoCode", "").strip().upper()
        discount = 0
        if promo_code == PROMO_CODE:
            if request.cookies.get("serenity_promo_unlocked") != "true":
                return jsonify({"error": "SERENITY10 requires SMS opt-in before checkout."}), 403
            discount = int(total * PROMO_DISCOUNT_PERCENT / 100)
            total -= discount

        # Flat rate shipping $7.99
        shipping = 799
        total += shipping

        # Minimum charge is $0.50 (Stripe requirement)
        if total < 50:
            return jsonify({"error": "Order total too low"}), 400

        checkout_record = build_checkout_record(
            {
                **data,
                "cartValue": round((total - shipping + discount) / 100, 2),
                "subtotal": round((total - shipping + discount) / 100, 2),
                "shipping": round(shipping / 100, 2),
                "discount": round(discount / 100, 2),
                "total": round(total / 100, 2),
                "orderId": f"manual_{uuid.uuid4().hex[:12]}",
            },
            event_name="Started Checkout",
            cart_items=compact_cart_items(data.get("cartItems") or items),
        )

        if PAYMENT_PROVIDER != "stripe":
            append_jsonl(EVENTS_FILE, build_event("Manual Checkout Intent Captured", checkout_record, request))
            try:
                klaviyo = sync_record_and_event(
                    checkout_record,
                    "Manual Checkout Intent Captured",
                    event_properties={
                        "order_id": checkout_record["order_id"],
                        "total": checkout_record["total"],
                        "cart_items": checkout_record["cart_items"],
                        "payment_provider_status": PAYMENT_PROVIDER_STATUS,
                    },
                )
            except Exception as exc:
                klaviyo = {"profile": {"ok": False, "error": str(exc)}, "event": {"ok": False, "error": str(exc)}}
            return jsonify({
                "ok": True,
                "manualCheckout": True,
                "orderId": checkout_record["order_id"],
                "total": total,
                "discount": discount,
                "shipping": shipping,
                "message": MANUAL_PAYMENT_INSTRUCTIONS,
                "klaviyo": klaviyo,
            })

        if is_placeholder_secret(stripe.api_key) or is_placeholder_secret(STRIPE_PUBLISHABLE_KEY):
            return jsonify({"error": "Stripe is selected but API keys are not configured."}), 503

        # Create the PaymentIntent
        intent = stripe.PaymentIntent.create(
            amount=total,
            currency="usd",
            # Enable all the payment methods you want
            automatic_payment_methods={"enabled": True},
            metadata={
                "items": json.dumps(line_items_description),
                "cart_items": json.dumps(compact_cart_items(data.get("cartItems") or items)),
                "promo_code": promo_code,
                "discount_cents": str(discount),
                "shipping_cents": str(shipping),
                "cart_value": str(float(data.get("cartValue") or 0)),
                "subtotal": str(float(data.get("subtotal") or 0)),
                "source": normalize_text(data.get("source"), max_length=255),
                "landing_path": normalize_text(data.get("landingPath"), max_length=500),
                "page_title": normalize_text(data.get("pageTitle"), max_length=200),
                "referrer": normalize_text(data.get("referrer"), max_length=500),
                "referrer_domain": normalize_text(data.get("referrerDomain"), max_length=255),
                "utm_source": normalize_text(data.get("utmSource"), max_length=120),
                "utm_medium": normalize_text(data.get("utmMedium"), max_length=120),
                "utm_campaign": normalize_text(data.get("utmCampaign"), max_length=120),
                "utm_content": normalize_text(data.get("utmContent"), max_length=120),
                "utm_term": normalize_text(data.get("utmTerm"), max_length=120),
                "affiliate_code": normalize_text(data.get("affiliateCode") or data.get("affiliate_code"), max_length=120),
                "affiliate_source": normalize_text(data.get("affiliateSource") or data.get("affiliate_source"), max_length=120),
                "phone": normalize_phone(data.get("phone")),
            },
            # Shipping info from the form
            shipping={
                "name": data.get("name", ""),
                "address": {
                    "line1": data.get("address", ""),
                    "city": data.get("city", ""),
                    "state": data.get("state", ""),
                    "postal_code": data.get("zip", ""),
                    "country": "US",
                },
            } if data.get("name") else None,
            receipt_email=data.get("email") if data.get("email") else None,
            description="Serenity Research Labs Order",
        )

        return jsonify({
            "clientSecret": intent.client_secret,
            "total": total,
            "discount": discount,
            "shipping": shipping,
        })

    except stripe.error.StripeError as e:
        return jsonify({"error": str(e.user_message or e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/payment-status/<payment_intent_id>", methods=["GET"])
def payment_status(payment_intent_id):
    """Check the status of a payment (used by the success page)."""
    try:
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        return jsonify({
            "status": intent.status,
            "amount": intent.amount,
            "receipt_email": intent.receipt_email,
        })
    except stripe.error.StripeError as e:
        return jsonify({"error": str(e.user_message or e)}), 400


@app.route("/api/webhook", methods=["POST"])
def stripe_webhook():
    """
    Handle Stripe webhooks for payment confirmations.
    Set this up at: https://dashboard.stripe.com/webhooks
    Endpoint URL: https://yourdomain.com/api/webhook
    Events to listen for: payment_intent.succeeded, payment_intent.payment_failed
    """
    payload = request.data
    sig_header = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return "Invalid payload", 400
    except stripe.error.SignatureVerificationError:
        return "Invalid signature", 400

    # Handle the event
    if event["type"] == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        print(f"✅ Payment succeeded: ${payment_intent['amount'] / 100:.2f}")
        print(f"   Email: {payment_intent.get('receipt_email', 'N/A')}")
        print(f"   Items: {payment_intent['metadata'].get('items', 'N/A')}")
        purchase_record = build_payment_intent_event_record(payment_intent, "Purchase Completed")
        append_jsonl(EVENTS_FILE, {
            "event": "Purchase Completed",
            "created_at": purchase_record["created_at"],
            "source": purchase_record["source"],
            "landing_path": purchase_record["landing_path"],
            "page_title": purchase_record["page_title"],
            "referrer": purchase_record["referrer"],
            "referrer_domain": purchase_record["referrer_domain"],
            "utm_source": purchase_record["utm_source"],
            "utm_medium": purchase_record["utm_medium"],
            "utm_campaign": purchase_record["utm_campaign"],
            "utm_content": purchase_record["utm_content"],
            "utm_term": purchase_record["utm_term"],
            "affiliate_code": purchase_record.get("affiliate_code", ""),
            "affiliate_source": purchase_record.get("affiliate_source", ""),
            "email": purchase_record["email"],
            "payment_intent_id": purchase_record["payment_intent_id"],
            "cart_items": purchase_record["cart_items"],
            "total": purchase_record["total"],
            "discount": purchase_record["discount"],
            "shipping": purchase_record["shipping"],
        })
        try:
            sync_record_and_event(purchase_record, "Purchase Completed", event_properties={
                "payment_intent_id": purchase_record["payment_intent_id"],
                "cart_items": purchase_record["cart_items"],
                "total": purchase_record["total"],
                "discount": purchase_record["discount"],
                "shipping": purchase_record["shipping"],
            })
        except Exception as exc:
            print(f"⚠️ Klaviyo purchase sync failed: {exc}")

    elif event["type"] == "payment_intent.payment_failed":
        payment_intent = event["data"]["object"]
        print(f"❌ Payment failed: {payment_intent.get('last_payment_error', {}).get('message', 'Unknown error')}")
        failed_record = build_payment_intent_event_record(payment_intent, "Order Failed")
        append_jsonl(EVENTS_FILE, {
            "event": "Order Failed",
            "created_at": failed_record["created_at"],
            "source": failed_record["source"],
            "landing_path": failed_record["landing_path"],
            "page_title": failed_record["page_title"],
            "referrer": failed_record["referrer"],
            "referrer_domain": failed_record["referrer_domain"],
            "utm_source": failed_record["utm_source"],
            "utm_medium": failed_record["utm_medium"],
            "utm_campaign": failed_record["utm_campaign"],
            "utm_content": failed_record["utm_content"],
            "utm_term": failed_record["utm_term"],
            "affiliate_code": failed_record.get("affiliate_code", ""),
            "affiliate_source": failed_record.get("affiliate_source", ""),
            "email": failed_record["email"],
            "payment_intent_id": failed_record["payment_intent_id"],
            "failure_stage": "stripe_webhook",
            "failure_reason": failed_record["failure_reason"],
        })
        try:
            sync_record_and_event(failed_record, "Order Failed", event_properties={
                "payment_intent_id": failed_record["payment_intent_id"],
                "failure_stage": "stripe_webhook",
                "failure_reason": failed_record["failure_reason"],
            })
        except Exception as exc:
            print(f"⚠️ Klaviyo failure sync failed: {exc}")

    return jsonify({"received": True})


# =============================================================================
# RUN SERVER
# =============================================================================
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  SERENITY RESEARCH LABS — Payment Server")
    print("=" * 60)

    if "REPLACE" in stripe.api_key:
        print("\n⚠️  WARNING: Using placeholder Stripe keys!")
        print("   The checkout will NOT process real payments.")
        print("   Get your keys at: https://dashboard.stripe.com/apikeys")
        print("   Then update server.py or set environment variables:\n")
        print("   export STRIPE_SECRET_KEY=sk_test_your_key_here")
        print("   export STRIPE_PUBLISHABLE_KEY=pk_test_your_key_here\n")

    print(f"\n🌐 Server running at: {YOUR_DOMAIN}")
    print(f"   Homepage: {YOUR_DOMAIN}/homepage/code.html")
    print(f"   Checkout: {YOUR_DOMAIN}/checkout/code.html")
    print("\n   Press Ctrl+C to stop.\n")

    port = int(os.environ.get("PORT", 8080))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
