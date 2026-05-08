# Serenity lifecycle data contract — 2026-05-07

Purpose: define the shared local-storage schema, consent metadata, event names, and environment contract for the Serenity lifecycle system before deeper Klaviyo sync and sold-out/preorder capture work lands.

## Decisions

- Klaviyo is the primary lifecycle platform for both email and SMS.
- Flask remains the source that writes local JSONL backup records first.
- Every important lifecycle action should be representable as:
  1. a local JSONL record
  2. a normalized event payload
  3. a future Klaviyo profile/event sync payload
- SMS consent is explicit, optional, and only true when a phone number is present.
- Attribution fields are shared across lead capture, preorder capture, sold-out capture, checkout events, and purchase events.

## Local file contract

Default storage files:

- `SERENITY_LEADS_FILE` → lead capture backups
- `SERENITY_INTEREST_FILE` → sold-out / preorder / waitlist backups
- `SERENITY_EVENTS_FILE` → normalized lifecycle event log

Recommended Render values:

- `/var/data/serenity/leads.jsonl`
- `/var/data/serenity/interest.jsonl`
- `/var/data/serenity/events.jsonl`

All files are append-only JSONL. One JSON object per line.

## Shared field groups

### 1) Contact identity

Used anywhere a person can identify themselves.

- `name` string, max 120
- `email` string, normalized lowercase
- `phone` string, normalized flexible international-ish format

### 2) Attribution

Used across all captures and events.

- `source` string — logical source path or route
- `landing_path` string — path plus query string where capture started
- `page_title` string
- `referrer` string
- `referrer_domain` string
- `utm_source` string
- `utm_medium` string
- `utm_campaign` string
- `utm_content` string
- `utm_term` string

### 3) Consent metadata

Used whenever SMS consent can be captured.

- `sms_consent` boolean
- `sms_consent_text` string
- `sms_consent_timestamp` ISO-8601 string or empty string
- `sms_consent_source` string

Rules:

- `sms_consent` must be false when `phone` is empty.
- `sms_consent_text` and `sms_consent_timestamp` are only populated when `sms_consent` is true.
- Consent copy should remain stable unless legal/compliance approves a change.

### 4) Request metadata

Used on server-side records and events.

- `created_at` ISO-8601 string
- `ip` string
- `user_agent` string

## Lead capture record schema

File: `SERENITY_LEADS_FILE`

Current canonical record shape:

```json
{
  "record_type": "lead_capture",
  "created_at": "2026-05-07T16:00:00+00:00",
  "name": "Jane Doe",
  "email": "jane@example.com",
  "phone": "+1 916 555 0101",
  "promo_code": "SERENITY15",
  "product_context": "bpc-157",
  "capture_context": "general_lead_modal",
  "quantity_intent": "",
  "ip": "203.0.113.10",
  "user_agent": "Mozilla/5.0 ...",
  "source": "/homepage/code.html",
  "landing_path": "/homepage/code.html?utm_source=meta&utm_campaign=launch",
  "page_title": "Serenity Research Labs",
  "referrer": "https://instagram.com/...",
  "referrer_domain": "instagram.com",
  "utm_source": "meta",
  "utm_medium": "paid_social",
  "utm_campaign": "launch",
  "utm_content": "video_a",
  "utm_term": "",
  "sms_consent": true,
  "sms_consent_text": "Text me recurring availability, documentation, and offer reminders from Serenity Research Labs. Consent is not required to purchase. Msg/data rates may apply. Reply STOP to opt out.",
  "sms_consent_timestamp": "2026-05-07T16:00:00+00:00",
  "sms_consent_source": "/homepage/code.html"
}
```

Notes:

- `product_context` is optional for general modal capture but should be filled for product-specific entry points.
- `capture_context` distinguishes modal/footer/product-page/preorder/back-in-stock surfaces.
- `quantity_intent` is reserved for future high-intent product forms.

## Interest capture record schema

File: `SERENITY_INTEREST_FILE`

This is the contract for the upcoming `/api/interest-capture` work.

```json
{
  "record_type": "interest_capture",
  "created_at": "2026-05-07T16:05:00+00:00",
  "interest_type": "back_in_stock",
  "product_context": "tb-500",
  "product_name": "TB-500",
  "sku": "tb-500",
  "variant": "10mg",
  "quantity_intent": "1_vial",
  "name": "Jane Doe",
  "email": "jane@example.com",
  "phone": "+1 916 555 0101",
  "ip": "203.0.113.10",
  "user_agent": "Mozilla/5.0 ...",
  "source": "/product_detail_tb500/code.html",
  "landing_path": "/product_detail_tb500/code.html?utm_source=google",
  "page_title": "TB-500",
  "referrer": "https://google.com/...",
  "referrer_domain": "google.com",
  "utm_source": "google",
  "utm_medium": "cpc",
  "utm_campaign": "tb500-restock",
  "utm_content": "ad_1",
  "utm_term": "tb500 peptide",
  "sms_consent": false,
  "sms_consent_text": "",
  "sms_consent_timestamp": "",
  "sms_consent_source": "",
  "notes": ""
}
```

Allowed `interest_type` values:

- `back_in_stock`
- `preorder`
- `waitlist`
- `reserve_spot`

## Normalized lifecycle event schema

File: `SERENITY_EVENTS_FILE`

Every lifecycle event should share this base shape:

```json
{
  "event": "Lead Captured",
  "created_at": "2026-05-07T16:00:00+00:00",
  "ip": "203.0.113.10",
  "user_agent": "Mozilla/5.0 ...",
  "source": "/homepage/code.html",
  "landing_path": "/homepage/code.html?utm_source=meta&utm_campaign=launch",
  "page_title": "Serenity Research Labs",
  "referrer": "https://instagram.com/...",
  "referrer_domain": "instagram.com",
  "utm_source": "meta",
  "utm_medium": "paid_social",
  "utm_campaign": "launch",
  "utm_content": "video_a",
  "utm_term": "",
  "email": "jane@example.com",
  "phone": "+1 916 555 0101",
  "product_context": "bpc-157",
  "capture_context": "general_lead_modal"
}
```

Minimum lifecycle event names:

- `Lead Captured`
- `Promo Unlocked`
- `Viewed Product`
- `Added To Cart`
- `Started Checkout`
- `Checkout Abandoned`
- `Back In Stock Requested`
- `Preorder Interest Submitted`
- `Purchase Completed`
- `Order Failed`
- `Product Restocked`

Event-specific extensions:

- lead events: `promo_code`, `sms_consent`
- product interest events: `interest_type`, `sku`, `variant`, `quantity_intent`
- checkout events: `cart_value`, `cart_items`, `promo_code`
- purchase events: `order_id`, `payment_intent_id`, `subtotal`, `shipping`, `discount`, `total`
- failure events: `failure_stage`, `failure_reason`

## Klaviyo profile property contract

Future profile sync should keep these properties aligned:

- `serenity_first_seen_at`
- `serenity_last_seen_at`
- `serenity_source`
- `serenity_landing_path`
- `serenity_referrer_domain`
- `serenity_last_product_context`
- `serenity_last_interest_type`
- `serenity_sms_consent`
- `serenity_sms_consent_timestamp`
- `serenity_promo_unlocked`
- `serenity_last_promo_code`

## Klaviyo event mapping contract

Map local events to matching Klaviyo metric names with the same human-readable names when possible:

- local `Lead Captured` → Klaviyo `Lead Captured`
- local `Promo Unlocked` → Klaviyo `Promo Unlocked`
- local `Back In Stock Requested` → Klaviyo `Back In Stock Requested`
- local `Preorder Interest Submitted` → Klaviyo `Preorder Interest Submitted`
- local `Started Checkout` → Klaviyo `Started Checkout`
- local `Purchase Completed` → Klaviyo `Purchase Completed`

## Environment variable contract

### Existing commerce/runtime env vars

- `DOMAIN`
- `STRIPE_SECRET_KEY`
- `STRIPE_PUBLISHABLE_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `PROMO_CODE`
- `PROMO_DISCOUNT_PERCENT`
- `FLASK_DEBUG`
- `PYTHON_VERSION`

### Local lifecycle storage env vars

- `SERENITY_LEADS_FILE`
- `SERENITY_INTEREST_FILE`
- `SERENITY_EVENTS_FILE`

### Klaviyo env vars

- `KLAVIYO_PRIVATE_API_KEY` — backend server key for profile/event sync
- `KLAVIYO_PUBLIC_API_KEY` — public key reserved for future frontend-safe integrations if needed
- `KLAVIYO_DEFAULT_LIST_ID` — default main email list for general lead capture
- `KLAVIYO_SMS_LIST_ID` — SMS-capable list for opted-in phone contacts
- `KLAVIYO_BACK_IN_STOCK_LIST_ID` — product recovery demand list
- `KLAVIYO_PREORDER_LIST_ID` — preorder demand list

## Implementation status on 2026-05-07

Implemented now:

- `serenity_lifecycle.py` helper layer for normalization, attribution, consent, and event building
- richer `/api/lead-capture` payload normalization in `server.py`
- lead capture frontend now sends UTMs, referrer, landing path, capture context, and consent copy
- lead capture writes a normalized backup lead record plus a `Lead Captured` event backup
- Render env contract updated in `render.yaml`

Still pending in later tasks:

- `/api/interest-capture`
- actual Klaviyo API sync implementation
- checkout and purchase event logging
- dedupe rules for repeated submissions
- end-to-end QA for local backup files and Klaviyo sync
