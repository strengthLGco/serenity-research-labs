# Serenity Research Labs Website

Production storefront and backend for Serenity Research Labs.

## Current architecture

- Flask app in `server.py`
- Static multipage storefront served from repo paths such as `homepage/`, `products_page/`, `product_detail_*`, `checkout/`, `coa/`
- Lifecycle/lead capture helpers in `serenity_lifecycle.py`
- Tests in `tests/`
- Render deployment config in `render.yaml`

## Local setup

```bash
cd '/Users/joshlemos/Peptides./serenity_website_updated'
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest -q
python server.py
```

Local site defaults to `http://localhost:8080` unless `PORT`/`DOMAIN` are set.

## Verification commands

```bash
python3 -m pytest -q
python3 scripts/secret_pattern_scan.py .
python3 scripts/quality_gate.py
```

Expected baseline on 2026-06-06 after scalable testing framework: `40 passed` and `secret-pattern scan passed`.

### Scalable testing framework

Run `python3 scripts/quality_gate.py` before commits, repo cleanup, site polish, or deploy work. It runs the Python test suite, public static link/asset checks, compliance copy guardrails, and secret-pattern scan. Framework notes live in `docs/serenity-scalable-testing-framework-2026-06-06.md`.

## Git recovery status

As of 2026-06-06, fetch works but push is blocked by GitHub 403:

```text
Permission to strengthLGco/Serenity-website.git denied to strengthLGco
```

Required human action:

```bash
gh auth refresh -h github.com -s repo
cd '/Users/joshlemos/Peptides./serenity_website_updated'
git push origin HEAD
```

If that fails, confirm the `strengthLGco` GitHub account has write/admin access to `strengthLGco/Serenity-website`.

## Approval gates

Do not execute without Joshua approval:

- Public/customer-facing messages
- Live ads or budget changes
- Payment processor/live checkout changes
- Credential changes
- Destructive repository cleanup
- Customer/vendor outreach

## Payment posture

Checkout work is currently sandbox/manual-gated. Do not optimize ads for Purchase until PayPal live checkout and server-confirmed Purchase event tracking are verified in production.

## Static serving caution

The Flask app serves files from the repo root. Internal docs, zips, supplier packs, generated assets, and source artifacts can become public if committed/deployed. Keep production static exposure reviewed before merging broad file additions.
