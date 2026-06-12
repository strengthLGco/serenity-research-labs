from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any
from urllib.parse import parse_qs, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEADS_FILE = os.environ.get(
    "SERENITY_LEADS_FILE",
    os.path.join(BASE_DIR, "data", "leads.jsonl"),
)
INTEREST_FILE = os.environ.get(
    "SERENITY_INTEREST_FILE",
    os.path.join(BASE_DIR, "data", "interest.jsonl"),
)
EVENTS_FILE = os.environ.get(
    "SERENITY_EVENTS_FILE",
    os.path.join(BASE_DIR, "data", "events.jsonl"),
)
DEFAULT_SMS_CONSENT_TEXT = (
    "Recurring availability, documentation, and offer reminders. "
    "Reply STOP to opt out."
)
DEFAULT_EMAIL_CONSENT_TEXT = (
    "Email me about research-use order status, availability, documentation, "
    "and Serenity Research Labs updates."
)
KLAVIYO_API_BASE = os.environ.get("KLAVIYO_API_BASE", "https://a.klaviyo.com")
KLAVIYO_PRIVATE_API_KEY = os.environ.get("KLAVIYO_PRIVATE_API_KEY", "").strip()
KLAVIYO_DEFAULT_LIST_ID = os.environ.get("KLAVIYO_DEFAULT_LIST_ID", "").strip()
KLAVIYO_SMS_LIST_ID = os.environ.get("KLAVIYO_SMS_LIST_ID", "").strip()
KLAVIYO_BACK_IN_STOCK_LIST_ID = os.environ.get("KLAVIYO_BACK_IN_STOCK_LIST_ID", "").strip()
KLAVIYO_PREORDER_LIST_ID = os.environ.get("KLAVIYO_PREORDER_LIST_ID", "").strip()
KLAVIYO_PURCHASERS_LIST_ID = os.environ.get("KLAVIYO_PURCHASERS_LIST_ID", "").strip()
KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID = os.environ.get("KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID", "").strip()
KLAVIYO_REVISION = os.environ.get("KLAVIYO_REVISION", "2026-04-15")
SERENITY_BRAND_PROFILE = {
    "brand_name": os.environ.get("SERENITY_BRAND_NAME", "Serenity Research Labs"),
    "domain": os.environ.get("SERENITY_DOMAIN", "serenityresearchlabs.com"),
    "support_email": os.environ.get("SERENITY_SUPPORT_EMAIL", "support@serenityresearchlabs.com"),
    "support_phone": os.environ.get("SERENITY_SUPPORT_PHONE", "(916) 581-2242"),
    "from_name": os.environ.get("SERENITY_FROM_NAME", "Serenity Research Labs"),
    "from_email": os.environ.get("SERENITY_FROM_EMAIL", "support@serenityresearchlabs.com"),
    "reply_to_email": os.environ.get("SERENITY_REPLY_TO_EMAIL", "support@serenityresearchlabs.com"),
    "brand_primary_hex": os.environ.get("SERENITY_BRAND_PRIMARY_HEX", "#0a84ff"),
    "brand_dark_hex": os.environ.get("SERENITY_BRAND_DARK_HEX", "#0a0a0c"),
    "brand_light_hex": os.environ.get("SERENITY_BRAND_LIGHT_HEX", "#f5f5f7"),
    "industry": os.environ.get("SERENITY_INDUSTRY", "Research-use life-science materials / peptide research supplies"),
    "compliance_footer": os.environ.get(
        "SERENITY_COMPLIANCE_FOOTER",
        "For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.",
    ),
}


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize_email(value: Any) -> str:
    return str(value or "").strip().lower()


def normalize_text(value: Any, max_length: int = 300) -> str:
    return str(value or "").strip()[:max_length]


def normalize_phone(value: Any) -> str:
    phone = re.sub(r"[^0-9+().\-\s]", "", str(value or "")).strip()
    return re.sub(r"\s+", " ", phone)


def normalize_phone_e164ish(value: Any) -> str:
    raw = normalize_phone(value)
    if not raw:
        return ""
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return ""
    if raw.startswith("+"):
        return f"+{digits}"
    if len(digits) == 10:
        return f"+1{digits}"
    if len(digits) == 11 and digits.startswith("1"):
        return f"+{digits}"
    return f"+{digits}"


def phone_digits(phone: str) -> str:
    return re.sub(r"\D", "", phone or "")


def looks_like_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


def looks_like_phone(phone: str) -> bool:
    digits_only = phone_digits(phone)
    return not phone or 7 <= len(digits_only) <= 15


def truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "y", "on"}


def get_request_ip(request: Any) -> str:
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.remote_addr or ""


def parse_referrer_domain(referrer: str) -> str:
    if not referrer:
        return ""
    try:
        return urlparse(referrer).netloc[:255]
    except Exception:
        return ""


def clean_utm(value: Any) -> str:
    return normalize_text(value, max_length=120)


def first_present(payload: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        value = payload.get(key)
        if value not in (None, ""):
            return value
    return ""


def query_value(url_or_path: str, name: str) -> str:
    if not url_or_path:
        return ""
    try:
        parsed = urlparse(url_or_path)
        query = parsed.query or (url_or_path.split("?", 1)[1] if "?" in url_or_path else "")
        values = parse_qs(query).get(name) or []
        return values[0] if values else ""
    except Exception:
        return ""


def collect_attribution(payload: dict[str, Any], request: Any) -> dict[str, str]:
    referrer = normalize_text(
        first_present(payload, "referrer", "referer") or request.headers.get("Referer", ""),
        max_length=500,
    )
    landing_path = normalize_text(
        first_present(payload, "landingPath", "landing_path", "landingPage", "landing_page") or request.path,
        max_length=500,
    )
    return {
        "source": normalize_text(first_present(payload, "source", "utm_source_page") or request.path),
        "landing_path": landing_path,
        "page_title": normalize_text(first_present(payload, "pageTitle", "page_title"), max_length=200),
        "referrer": referrer,
        "referrer_domain": normalize_text(
            first_present(payload, "referrerDomain", "referrer_domain") or parse_referrer_domain(referrer),
            max_length=255,
        ),
        "utm_source": clean_utm(first_present(payload, "utmSource", "utm_source") or query_value(landing_path, "utm_source") or query_value(referrer, "utm_source")),
        "utm_medium": clean_utm(first_present(payload, "utmMedium", "utm_medium") or query_value(landing_path, "utm_medium") or query_value(referrer, "utm_medium")),
        "utm_campaign": clean_utm(first_present(payload, "utmCampaign", "utm_campaign") or query_value(landing_path, "utm_campaign") or query_value(referrer, "utm_campaign")),
        "utm_content": clean_utm(first_present(payload, "utmContent", "utm_content") or query_value(landing_path, "utm_content") or query_value(referrer, "utm_content")),
        "utm_term": clean_utm(first_present(payload, "utmTerm", "utm_term") or query_value(landing_path, "utm_term") or query_value(referrer, "utm_term")),
        "affiliate_code": clean_utm(
            first_present(payload, "affiliateCode", "affiliate_code", "referralCode", "referral_code", "partnerCode", "partner_code")
            or query_value(landing_path, "affiliate_code")
            or query_value(landing_path, "aff")
            or query_value(landing_path, "ref")
            or query_value(referrer, "affiliate_code")
            or query_value(referrer, "aff")
            or query_value(referrer, "ref")
        ),
        "affiliate_source": clean_utm(
            first_present(payload, "affiliateSource", "affiliate_source")
            or query_value(landing_path, "affiliate_source")
            or query_value(landing_path, "partner")
            or query_value(referrer, "affiliate_source")
            or query_value(referrer, "partner")
        ),
    }


def build_consent_record(payload: dict[str, Any], phone: str) -> dict[str, Any]:
    email = normalize_email(payload.get("email"))
    email_consent = truthy(first_present(payload, "emailConsent", "email_consent")) and bool(email)
    email_consent_text = normalize_text(
        first_present(payload, "emailConsentText", "email_consent_text") or DEFAULT_EMAIL_CONSENT_TEXT,
        max_length=500,
    )
    email_consent_source = normalize_text(
        first_present(payload, "emailConsentSource", "email_consent_source") or payload.get("source")
    )
    sms_consent = truthy(first_present(payload, "smsConsent", "sms_consent")) and bool(phone)
    consent_text = normalize_text(
        first_present(payload, "smsConsentText", "sms_consent_text") or DEFAULT_SMS_CONSENT_TEXT,
        max_length=500,
    )
    sms_consent_source = normalize_text(
        first_present(payload, "smsConsentSource", "sms_consent_source") or payload.get("source")
    )
    consent_captured_at = normalize_text(first_present(payload, "consentCapturedAt", "consent_captured_at"), max_length=80)
    email_consent_timestamp = consent_captured_at or iso_now()
    sms_consent_timestamp = consent_captured_at or iso_now()
    return {
        "email_consent": email_consent,
        "email_consent_text": email_consent_text if email_consent else "",
        "email_consent_timestamp": email_consent_timestamp if email_consent else "",
        "email_consent_source": email_consent_source if email_consent else "",
        "sms_consent": sms_consent,
        "sms_consent_text": consent_text if sms_consent else "",
        "sms_consent_timestamp": sms_consent_timestamp if sms_consent else "",
        "sms_consent_source": sms_consent_source if sms_consent else "",
    }


def append_jsonl(path: str, record: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def build_event(event_name: str, payload: dict[str, Any], request: Any) -> dict[str, Any]:
    return {
        "event": normalize_text(event_name, max_length=120),
        "created_at": iso_now(),
        "ip": get_request_ip(request),
        "user_agent": request.headers.get("User-Agent", "")[:500],
        **collect_attribution(payload, request),
    }


def split_first_name(name: str) -> str:
    parts = normalize_text(name, max_length=120).split()
    return parts[0] if parts else ""


def split_last_name(name: str) -> str:
    parts = normalize_text(name, max_length=120).split()
    if len(parts) <= 1:
        return ""
    return " ".join(parts[1:])


def compact_cart_items(items: Any) -> list[dict[str, Any]]:
    normalized = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        normalized.append(
            {
                "id": normalize_text(item.get("id"), max_length=120),
                "name": normalize_text(item.get("name"), max_length=160),
                "quantity": int(item.get("quantity") or item.get("qty") or 1),
                "price": float(item.get("price") or 0),
                "subscription": normalize_text(item.get("subscription"), max_length=80),
            }
        )
    return normalized


def build_profile_properties(record: dict[str, Any]) -> dict[str, Any]:
    created_at = normalize_text(record.get("created_at") or iso_now(), max_length=64)
    promo_code = normalize_text(record.get("promo_code"), max_length=80)
    product_context = (
        normalize_text(record.get("product_context"), max_length=160)
        or normalize_text(record.get("product_id"), max_length=160)
    )
    properties: dict[str, Any] = {
        "serenity_first_seen_at": created_at,
        "serenity_last_seen_at": created_at,
        "serenity_source": normalize_text(record.get("source"), max_length=255),
        "serenity_landing_path": normalize_text(record.get("landing_path"), max_length=500),
        "serenity_referrer_domain": normalize_text(record.get("referrer_domain"), max_length=255),
        "serenity_last_product_context": product_context,
        "serenity_last_interest_type": normalize_text(record.get("capture_type") or record.get("interest_type"), max_length=80),
        "serenity_email_consent": bool(record.get("email_consent")),
        "serenity_email_consent_timestamp": normalize_text(record.get("email_consent_timestamp"), max_length=64),
        "serenity_sms_consent": bool(record.get("sms_consent")),
        "serenity_sms_consent_timestamp": normalize_text(record.get("sms_consent_timestamp"), max_length=64),
        "serenity_source_tag": normalize_text(record.get("source_tag"), max_length=120),
        "serenity_promo_unlocked": bool(promo_code),
        "serenity_last_promo_code": promo_code,
        "serenity_capture_context": normalize_text(record.get("capture_context"), max_length=160),
        "serenity_product_name": normalize_text(record.get("product_name"), max_length=160),
        "serenity_product_sku": normalize_text(record.get("product_sku"), max_length=120),
        "serenity_quantity_intent": normalize_text(record.get("quantity_intent"), max_length=80),
        "serenity_utm_source": normalize_text(record.get("utm_source"), max_length=120),
        "serenity_utm_medium": normalize_text(record.get("utm_medium"), max_length=120),
        "serenity_utm_campaign": normalize_text(record.get("utm_campaign"), max_length=120),
        "serenity_utm_content": normalize_text(record.get("utm_content"), max_length=120),
        "serenity_utm_term": normalize_text(record.get("utm_term"), max_length=120),
        "serenity_affiliate_code": normalize_text(record.get("affiliate_code"), max_length=120),
        "serenity_affiliate_source": normalize_text(record.get("affiliate_source"), max_length=120),
    }
    if record.get("record_type"):
        properties["serenity_last_record_type"] = normalize_text(record.get("record_type"), max_length=80)
    return {k: v for k, v in properties.items() if v not in ("", None)}


def build_klaviyo_profile_data(record: dict[str, Any]) -> dict[str, Any]:
    email = normalize_email(record.get("email"))
    phone = normalize_phone_e164ish(record.get("phone"))
    name = normalize_text(record.get("name"), max_length=120)
    attributes: dict[str, Any] = {
        "email": email or None,
        "phone_number": phone or None,
        "first_name": split_first_name(name) or None,
        "last_name": split_last_name(name) or None,
        "properties": build_profile_properties(record),
    }
    return {
        "data": {
            "type": "profile",
            "attributes": {k: v for k, v in attributes.items() if v not in (None, "", {})},
        }
    }


def klaviyo_request(method: str, path: str, payload: dict[str, Any]) -> dict[str, Any]:
    if not KLAVIYO_PRIVATE_API_KEY:
        raise RuntimeError("missing_klaviyo_api_key")
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{KLAVIYO_API_BASE}{path}",
        data=body,
        method=method.upper(),
        headers={
            "Authorization": f"Klaviyo-API-Key {KLAVIYO_PRIVATE_API_KEY}",
            "accept": "application/json",
            "content-type": "application/json",
            "revision": KLAVIYO_REVISION,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"klaviyo_http_{exc.code}:{error_body[:400]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"klaviyo_network_error:{exc.reason}") from exc


def add_profile_to_klaviyo_list(profile_id: str, list_id: str) -> None:
    if not profile_id or not list_id:
        return
    klaviyo_request(
        "POST",
        f"/api/lists/{list_id}/relationships/profiles/",
        {"data": [{"type": "profile", "id": profile_id}]},
    )


def duplicate_profile_id_from_error(error: Exception) -> str:
    match = re.search(r'"duplicate_profile_id"\s*:\s*"([^"]+)"', str(error))
    return match.group(1) if match else ""


def create_or_find_klaviyo_profile(record: dict[str, Any]) -> str:
    payload = build_klaviyo_profile_data(record)
    try:
        response = klaviyo_request("POST", "/api/profiles/", payload)
        return ((response.get("data") or {}).get("id")) if isinstance(response, dict) else ""
    except RuntimeError as exc:
        duplicate_profile_id = duplicate_profile_id_from_error(exc)
        if duplicate_profile_id:
            return duplicate_profile_id
        raise


def sync_klaviyo_profile(record: dict[str, Any], extra_list_ids: list[str] | None = None) -> dict[str, Any]:
    if not KLAVIYO_PRIVATE_API_KEY:
        return {"ok": False, "skipped": "missing_api_key"}
    if not normalize_email(record.get("email")) and not normalize_phone(record.get("phone")):
        return {"ok": False, "skipped": "missing_profile_identifier"}

    profile_id = create_or_find_klaviyo_profile(record)

    desired_list_ids = []
    if bool(record.get("email_consent")) and normalize_email(record.get("email")) and KLAVIYO_DEFAULT_LIST_ID:
        desired_list_ids.append(KLAVIYO_DEFAULT_LIST_ID)
    if bool(record.get("sms_consent")) and normalize_phone(record.get("phone")) and KLAVIYO_SMS_LIST_ID:
        desired_list_ids.append(KLAVIYO_SMS_LIST_ID)
    desired_list_ids.extend([list_id for list_id in (extra_list_ids or []) if list_id])

    list_results = []
    for list_id in list(dict.fromkeys(desired_list_ids)):
        try:
            add_profile_to_klaviyo_list(profile_id or "", list_id)
            list_results.append({"list_id": list_id, "status": "attached"})
        except Exception as exc:
            list_results.append({"list_id": list_id, "status": f"error:{exc}"})

    return {"ok": True, "profile_id": profile_id, "lists": list_results}


def track_klaviyo_event(
    metric_name: str,
    record: dict[str, Any],
    properties: dict[str, Any] | None = None,
    profile_id: str = "",
) -> dict[str, Any]:
    if not KLAVIYO_PRIVATE_API_KEY:
        return {"ok": False, "skipped": "missing_api_key"}
    profile_payload = build_klaviyo_profile_data(record)
    profile_attributes = ((profile_payload.get("data") or {}).get("attributes") or {})
    if not profile_id and not profile_attributes.get("email") and not profile_attributes.get("phone_number"):
        return {"ok": False, "skipped": "missing_profile_identifier"}

    merged_properties = {
        **{k: v for k, v in record.items() if k not in {"user_agent", "ip"}},
        **(properties or {}),
    }
    profile_data: dict[str, Any] = {"type": "profile", "attributes": profile_attributes}
    if profile_id:
        profile_data = {"type": "profile", "id": profile_id}

    payload = {
        "data": {
            "type": "event",
            "attributes": {
                "time": normalize_text(record.get("created_at") or iso_now(), max_length=64),
                "properties": {k: v for k, v in merged_properties.items() if v not in (None, "")},
                "metric": {"data": {"type": "metric", "attributes": {"name": normalize_text(metric_name, max_length=120)}}},
                "profile": {"data": profile_data},
            },
        }
    }
    response = klaviyo_request("POST", "/api/events/", payload)
    return {"ok": True, "event_id": ((response.get("data") or {}).get("id")) if isinstance(response, dict) else None}


def sync_record_and_event(
    record: dict[str, Any],
    metric_name: str,
    *,
    event_properties: dict[str, Any] | None = None,
    extra_list_ids: list[str] | None = None,
) -> dict[str, Any]:
    list_ids = list(extra_list_ids or [])
    capture_type = normalize_text(record.get("capture_type") or record.get("interest_type"), max_length=80)
    if capture_type == "back_in_stock" and KLAVIYO_BACK_IN_STOCK_LIST_ID:
        list_ids.append(KLAVIYO_BACK_IN_STOCK_LIST_ID)
    if capture_type == "preorder" and KLAVIYO_PREORDER_LIST_ID:
        list_ids.append(KLAVIYO_PREORDER_LIST_ID)
    if metric_name == "Purchase Completed" and KLAVIYO_PURCHASERS_LIST_ID:
        list_ids.append(KLAVIYO_PURCHASERS_LIST_ID)
    if metric_name in {"Started Checkout", "Added To Cart", "Promo Unlocked"} and KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID:
        list_ids.append(KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID)

    try:
        profile_result = sync_klaviyo_profile(record, extra_list_ids=list_ids)
    except Exception as exc:
        profile_result = {"ok": False, "error": str(exc)}

    try:
        event_result = track_klaviyo_event(
            metric_name,
            record,
            event_properties,
            profile_id=profile_result.get("profile_id", "") if isinstance(profile_result, dict) else "",
        )
    except Exception as exc:
        event_result = {"ok": False, "error": str(exc)}

    return {"profile": profile_result, "event": event_result}
