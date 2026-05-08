# Serenity GTM Preflight Baseline — 2026-05-07

Repo: `/Users/joshlemos/Peptides./serenity_website_updated`
Branch at capture: `serenity-gtm-lifecycle-foundation`
Purpose: record the starting state before GTM/lifecycle work, isolate unrelated packaging/label edits, and capture the current static/app/API baseline.

## Scope guardrails
- Do not mix label, packaging, supplier-pack, or render-artifact work into GTM/lifecycle patches.
- Keep changes narrow to backend lifecycle/event plumbing, capture surfaces, and supporting docs/tests.
- Do not enable live payment, public policy/compliance copy changes, or risky checkout behavior without explicit approval.
- Treat sold-out/preorder work as notify/capture-first unless payment/legal review clears deeper preorder flows.

## Working tree snapshot at preflight
`git status --short --branch` showed the branch was already dirty before any new GTM implementation work.

### Dirty-tree summary
- 52 changed paths total
- 33 packaging/label-oriented paths
- 8 storefront/runtime paths
- 11 other doc/archive/artifact paths

### Packaging/label work to keep isolated
- `docs/label-packaging-concept-pack-2026-05-01.md`
- `docs/label-packaging-system.md`
- `labels/*`
- `labels_v2_40x20/*`
- `supplier_pack_images/*`
- `scripts/generate_3x3_supplier_labels.py`
- `scripts/generate_40x20_label_ready.py`
- `scripts/generate_serenity_mailer_packaging.py`
- `scripts/render_3x3_labels.py`
- `scripts/render_40x20_label_ready.py`
- `serenity_custom_mailer_packaging_concept_2026-05-04.zip`

### Storefront/runtime files already modified before deeper GTM work
- `product_detail_bpc_157/code.html`
- `product_detail_ghkcu/code.html`
- `product_detail_glow/code.html`
- `product_detail_mt2/code.html`
- `product_detail_retatrutide/code.html`
- `product_detail_tb500/code.html`
- `products_page/code.html`
- `server.py`

### GTM docs already present in working tree
- `docs/serenity-gtm-preorder-retention-system-2026-05-07.md`
- `docs/serenity-implementation-master-checklist-2026-05-07.md`

## Current backend route map
Captured from Flask `app.url_map` using the local `.venv` and a temp leads file.

| Route | Methods | Endpoint |
|---|---|---|
| `/` | `GET` | `index` |
| `/<path:filename>` | `GET` | `static` |
| `/<path:path>` | `GET` | `serve_static` |
| `/api/age-status` | `GET` | `age_status` |
| `/api/config` | `GET` | `get_config` |
| `/api/create-payment-intent` | `POST` | `create_payment_intent` |
| `/api/lead-capture` | `POST` | `lead_capture` |
| `/api/payment-status/<payment_intent_id>` | `GET` | `payment_status` |
| `/api/verify-age` | `POST` | `verify_age` |
| `/api/webhook` | `POST` | `stripe_webhook` |

## Smoke baseline
Method: Flask test client in `.venv`, with temp env overrides:
- `SERENITY_LEADS_FILE=<temp file>`
- `STRIPE_SECRET_KEY=sk_test_dummy`
- `STRIPE_PUBLISHABLE_KEY=pk_test_dummy`
- `STRIPE_WEBHOOK_SECRET=whsec_dummy`
- `DOMAIN=http://localhost:8080`

No deploy, push, live Stripe payment, or write to the real `data/leads.jsonl` file was performed.

### Static/app surfaces
| Check | Result |
|---|---:|
| `/` redirect | `302 -> /homepage/code.html` |
| `/homepage/code.html` | `200` |
| `/products_page/code.html` | `200` |
| `/checkout/code.html` | `200` |
| `/shipping/code.html` | `200` |
| `/faq_page/code.html` | `200` |
| `/js/cart.js` | `200` |
| `/js/lead-capture.js` | `200` |

### API surfaces
| Check | Result |
|---|---:|
| `/api/config` | `200` with dummy publishable key |
| `/api/age-status` before verification | `200`, `verified=false` |
| `/api/verify-age` | `200`, age cookie set |
| `/api/age-status` after verification | `200`, `verified=true` |
| `/api/lead-capture` valid payload | `500` |
| `/api/lead-capture` invalid email payload | `500` |
| `/api/create-payment-intent` with locked promo code | `403`, `SERENITY15 requires email signup before checkout.` |

## Preflight findings / blockers
1. `lead_capture()` is currently broken in the checked-out `server.py` state.
   - The route still uses inline `re.match(...)` / `re.sub(...)` validation.
   - `server.py` now imports lifecycle helper functions from `serenity_lifecycle.py`, but it no longer imports `re`.
   - Result: both valid and invalid `/api/lead-capture` submissions currently 500 with `NameError: name 're' is not defined`.
2. This means the branch is not yet at a clean functional baseline for lead capture even before richer GTM metadata is added.
3. Promo gating behavior on `/api/create-payment-intent` is functioning for the locked-cookie case.
4. The checkout/payment path was not driven through a live Stripe `PaymentIntent` in preflight.

## Current data-storage facts
- Existing runtime backup file: `data/leads.jsonl`
- Local line count at preflight: `3`
- `serenity_lifecycle.py` defines additional local-first storage targets that deeper work will likely use:
  - `data/leads.jsonl`
  - `data/interest.jsonl`
  - `data/events.jsonl`
- Render env currently declares:
  - `DOMAIN`
  - `STRIPE_SECRET_KEY`
  - `STRIPE_PUBLISHABLE_KEY`
  - `STRIPE_WEBHOOK_SECRET`
- Render does not yet declare GTM/lifecycle-specific env keys for Klaviyo, local event routing, or separate interest/event file overrides.

## File fingerprints for baseline-sensitive surfaces
| File | SHA256 prefix | Bytes |
|---|---|---:|
| `server.py` | `d5c307a94eab` | 15396 |
| `render.yaml` | `14241f6f9866` | 501 |
| `homepage/code.html` | `675417c10a3e` | 33407 |
| `products_page/code.html` | `13af19954217` | 34975 |
| `checkout/code.html` | `da7a787c0083` | 41258 |
| `js/lead-capture.js` | `3feea5754fe8` | 10950 |
| `js/cart.js` | `1d559fbd6111` | 7054 |

## Recommended next move after preflight
1. Repair the broken `/api/lead-capture` baseline with the smallest possible patch.
2. Only after baseline is green, extend lead capture to the richer lifecycle schema in `serenity_lifecycle.py`.
3. Add `/api/interest-capture` and local event logging without touching packaging/label artifacts.
4. Keep all later diffs scoped to runtime files plus docs/tests tied to this workstream.
