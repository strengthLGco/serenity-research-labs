# Serenity Research Labs — Klaviyo Flow Build Plan

Created: 2026-05-07
Status: ready to configure in Klaviyo once API key/list IDs are available

## Brand/account settings
- Brand: Serenity Research Labs
- Industry: Research-use life-science materials / peptide research supplies
- Website: https://serenityresearchlabs.com
- Production app: https://serenity-research-labs.onrender.com
- From name: Serenity Research Labs
- From/reply-to: support@serenityresearchlabs.com
- Support phone: (916) 581-2242
- Primary color: #0a84ff
- Dark: #0a0a0c
- Light: #f5f5f7

## Compliance footer to include in every message
For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.

Avoid: human dosing, treatment, cures, weight-loss/body-transformation promises, disease/condition claims, or anything implying use in people.

## Required Klaviyo lists/segments
Create these lists first, then put IDs into Render env vars:

1. `Serenity - Main Email Subscribers`
   - env: `KLAVIYO_DEFAULT_LIST_ID`
   - source: promo unlocks, general capture, consented email leads

2. `Serenity - SMS Subscribers`
   - env: `KLAVIYO_SMS_LIST_ID`
   - source: records where `sms_consent=true` and phone present

3. `Serenity - Back In Stock / Restock Alerts`
   - env: `KLAVIYO_BACK_IN_STOCK_LIST_ID`
   - source: `/api/interest-capture` with `captureType=restock` or `waitlist`

4. `Serenity - Preorder Interest`
   - env: `KLAVIYO_PREORDER_LIST_ID`
   - source: `/api/interest-capture` with `captureType=preorder`

5. `Serenity - Purchasers`
   - env: `KLAVIYO_PURCHASERS_LIST_ID`
   - source: Stripe webhook/checkout `Purchase Completed`

6. `Serenity - High Intent Nonbuyers`
   - env: `KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID`
   - source: `Started Checkout`, `Added To Cart`, `Promo Unlocked`

## Events already emitted by the site/backend
- `Lead Captured`
- `Promo Unlocked`
- `Product Interest Captured`
- `Started Checkout`
- `Purchase Completed`
- `Order Failed`

Core event/profile properties:
- email, phone, name
- sms_consent, email_consent, consent_timestamp
- product_id, product_name, product_context, capture_type
- cart_items, cart_value, subtotal, shipping, discount, total
- utm_source, utm_medium, utm_campaign, utm_content, utm_term
- landing_path, page_title, referrer, referrer_domain

## Flow 1 — Preorder/waitlist confirmation
Trigger: metric `Product Interest Captured`
Filter: `capture_type equals preorder` OR profile is in `Serenity - Preorder Interest`
Timing:
- Email 1: immediately
- SMS 1: immediately only if SMS consent true
- Email 2: 48 hours later if no purchase

Email 1 subject options:
- `You’re on the Serenity preorder list`
- `Preorder interest confirmed`
- `We saved your spot for {{ event.product_name|default:'this research product' }}`

Email 1 body:
```
You’re on the list.

We recorded your interest in {{ event.product_name|default:'this Serenity research product' }} and will email you when preorder inventory is available.

What to expect:
- Batch/COA transparency when available
- Clear inventory updates
- Research-use only product information

For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.
```

SMS 1:
```
Serenity Research Labs: your preorder interest is confirmed. We’ll text only important inventory updates. Research use only. Reply STOP to opt out.
```

Email 2 subject: `How Serenity handles batch transparency`
Email 2: short educational note about COAs, batch-specific documentation, and checking product documentation before ordering.

## Flow 2 — Restock/back-in-stock alert
Trigger: profile enters `Serenity - Back In Stock / Restock Alerts` OR manual campaign to product-specific segment
Timing:
- Email/SMS at restock open
- Email reminder 24h later if no purchase

Email subject options:
- `Restock alert: {{ event.product_name|default:'Serenity inventory' }} is available`
- `Inventory update from Serenity Research Labs`

Email body:
```
Inventory update: {{ event.product_name|default:'a requested Serenity item' }} is now available or open for preorder.

View product: {{ event.product_url|default:'https://serenityresearchlabs.com' }}

Availability may be limited while batches are verified and catalog inventory is updated.

For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.
```

SMS:
```
Serenity inventory update: requested item is available/open for preorder. View: https://serenityresearchlabs.com Research use only. STOP to opt out.
```

## Flow 3 — Promo unlock / welcome
Trigger: metric `Promo Unlocked` or `Lead Captured` with promo_code `SERENITY15`
Timing:
- Email immediately
- Email after 24h if no checkout/purchase

Email 1 subject options:
- `SERENITY15 is unlocked`
- `Your Serenity code is ready`

Email 1 body:
```
Your SERENITY15 code is unlocked.

Use it at checkout for 15% off eligible Serenity Research Labs products.

Shop: https://serenityresearchlabs.com

For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.
```

Email 2 subject: `Still deciding? Check batch and product details first`
Email 2: remind them to review product details, COA/batch documents when posted, and reach out with research-use catalog questions.

## Flow 4 — Abandoned checkout
Trigger: metric `Started Checkout`
Flow filter: no `Purchase Completed` since starting checkout
Timing:
- Email 1 after 1 hour
- Email 2 after 20 hours
- SMS after 2 hours only if SMS consent true and no purchase

Email 1 subject options:
- `You left Serenity items in checkout`
- `Finish your Serenity Research Labs order`

Email 1 body:
```
You started checkout but did not finish your order.

Your selected items: {{ event.cart_items|default:'Serenity catalog items' }}

Return to checkout: https://serenityresearchlabs.com/checkout/code.html

For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.
```

SMS:
```
Serenity Research Labs: your checkout is still open. Complete here: https://serenityresearchlabs.com/checkout/code.html Research use only. STOP to opt out.
```

## Flow 5 — Purchase/post-purchase research-use follow-up
Trigger: metric `Purchase Completed`
Timing:
- Email immediately
- Email 3 days after fulfillment/update if no issue
- Email 14 days later for catalog education/cross-sell (compliant only)

Email 1 subject: `Serenity order confirmed`
Email 1 body:
```
Your Serenity Research Labs order is confirmed.

Order/payment reference: {{ event.payment_intent_id|default:'see receipt' }}

We’ll send shipping and batch documentation updates as they become available.

For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.
```

Email 2 subject: `Batch documentation and storage notes`
Email 2: educational, non-medical, research-use language around checking COA/batch labels and storing according to product documentation.

Email 3 subject: `Explore Serenity catalog updates`
Email 3: direct to catalog/restock list, no usage claims.

## Flow 6 — Order failed/payment issue
Trigger: metric `Order Failed`
Timing:
- Email immediately if email available

Email subject: `There was an issue with your Serenity checkout`
Body: payment failed, try again or contact support. Avoid urgency/manipulation.

## Manual campaign segments
- Preorder interest by product_id
- Restock interest by product_id
- Promo unlocked but no purchase
- Started checkout but no purchase
- Purchasers by product/category
- SMS consented subscribers only

## Setup sequence in Klaviyo UI
1. Verify sender domain and from email.
2. Create six lists above.
3. Add list IDs to Render env vars.
4. Confirm `/api/readiness` shows all Klaviyo list booleans true.
5. Create metric-triggered flows using templates above.
6. Keep all flows in draft until test events appear.
7. Trigger local/production test events, inspect profiles/events in Klaviyo.
8. Turn flows live after compliance review.
