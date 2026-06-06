# Serenity Scalable Testing Framework

Created: 2026-06-06
Owner: Serenity Research Labs operator system
Repo: `/Users/joshlemos/Peptides./serenity_website_updated`

## Purpose

Stop dirty commits from silently degrading the site. The gate is designed to protect:

- revenue conversion path: lead capture, checkout intent, PayPal sandbox capture, Purchase event mapping
- compliance posture: research-use-only language, no unqualified human outcome claims
- brand authority: public links/assets do not break after polish passes
- operational leverage: one command before every commit/deploy

## Current command

```bash
python3 scripts/quality_gate.py
```

The script currently runs:

1. `python3 -m pytest -q`
2. `python3 scripts/secret_pattern_scan.py .`

## Current automated coverage

- Backend env/route contract inventory
- Lifecycle consent rules
- Lead capture contract, attribution, and SMS/email consent separation
- PayPal sandbox order creation and capture behavior
- Purchase event de-duplication
- Meta Purchase mapping documented but disabled by default
- Static public page internal link/asset resolution
- Public compliance disclaimer presence
- Public copy scan for unqualified outcome claims
- Secret-pattern scan that reports pattern labels without printing secret values

## Expansion ladder

### P0 — every commit

- Run quality gate.
- Fix failures before staging.
- Do not commit `.env`, local data exports, supplier zips, or raw credential/access packets.

### P1 — before site polish PR

- Add screenshot smoke test for homepage, product page, checkout, and COA index.
- Add image budget checks for product images: require `.webp`, max dimensions, and max file size.
- Add catalog parity test: visible product cards, checkout catalog IDs, COA pages, and product detail pages must agree.

### P2 — before ads point to site

- Add Meta UTM landing smoke tests.
- Add server-confirmed event fixture for ViewContent, Lead, InitiateCheckout, Purchase.
- Add page-speed budget check using Lighthouse/PageSpeed once Node/browser tooling is approved.

### P3 — before live checkout optimization

- Add PayPal live-mode approval fixture.
- Add webhook verification integration test using sandbox webhook sample payloads.
- Add production readiness test that fails if Purchase optimization is enabled without confirmed PayPal capture/webhook tracking.

## Human required

Issue: GitHub push is blocked by 403.
Impact: local commits and the new testing framework cannot be backed up or reviewed in GitHub.
Exact action needed: refresh GitHub repo credentials or grant write access to `strengthLGco/Serenity-website`, then run:

```bash
gh auth refresh -h github.com -s repo
cd '/Users/joshlemos/Peptides./serenity_website_updated'
git push origin HEAD
```

Expected outcome: branch `feat/sms-only-discount-ad-system-20260519` pushes successfully and GitHub can receive the polished testing-framework commit afterward.

## Continuous improvement loop

After every completed repo task, answer:

- What did we learn?
- What should be documented?
- What should be automated?
- What should become an SOP?
- What new task has been revealed?

Then create follow-up work instead of letting the insight die in chat.
