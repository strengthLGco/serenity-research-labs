# Serenity Meta Launch System — Agency Operating Packet

Created: 2026-06-06 18:43 PDT
Owner: Joshua / Serenity Hermes
Status: internal staging only. No ads launched. No spend authorized. No public/customer-facing dispatch.

## Executive call

Joshua is right: the live push cannot be safely solved from this remote worker alone if GitHub push/deploy access is blocked. The correct move is to verify the local/sandbox state, preserve the ad-launch work internally, and stage the first Meta launch like a serious agency would — but keep it gated until the production funnel and tracking are clean.

## Local verification evidence

Repo: `/Users/joshlemos/Peptides./serenity_website_updated`
Branch: `feat/sms-only-discount-ad-system-20260519`
Remote: `https://github.com/strengthLGco/Serenity-website.git`

Latest local quality gate run:

```text
python3 scripts/quality_gate.py
40 passed in 0.31s
secret-pattern scan passed
Quality gate passed: tests + static/compliance checks + secret scan are green.
```

Dirty-state caution:

- The worktree is large and dirty.
- There are many modified production files and many untracked docs/assets/ad-system files.
- A blind local commit is not the right move because it would mix funnel code, labels, generated assets, docs, and ad-system strategy into one risky blob.
- A targeted commit is possible later, but only after selecting the exact hotfix/ad-system files.

Live-push blocker carried forward from prior check:

- `git push` previously failed with GitHub 403 despite `gh` showing account access.
- Exact missing/blocked system: valid GitHub git HTTPS push credential/token with repository contents write permission, or Joshua manually pushing from his authenticated shell.

## Current production/live funnel risk

From the latest internal live-funnel blocker note, production had these blockers:

- Missing `js/inventory-status.js`.
- Missing `js/preorder-interest.js`.
- `/api/config` exposed placeholder Stripe key: `pk_test_REPLACE_WITH_YOUR_PUBLISHABLE_KEY`.
- `/api/backend-env-inventory` returned 404.
- Production likely does not match the newer local branch.

Ad implication:

Do not send paid Meta traffic yet. A paid click into a broken/mismatched funnel creates bad data, wastes spend, and can poison Meta learning.

## Agency structure tailored to research-chemical niche

### Department 1 — Strategy / Market positioning

Core market:

- Qualified research-use peptide buyers.
- Buyers skeptical of sketchy suppliers.
- Buyers who care about COA, batch documentation, clean labels, trust, and checkout clarity.

Primary first-launch angle:

- COA-first research supply.
- Batch documentation before checkout.
- Cleaner catalog path for qualified research buyers.

Do not lead with:

- Weight loss.
- GLP-1 claims.
- Healing/recovery.
- Anti-aging/skin claims.
- Dosing, injecting, protocols, cycles, body outcomes.

### Department 2 — Compliance / Policy guardrail

Every ad, script, image prompt, landing page, and CTA must pass this frame:

Allowed:

- Research use only.
- Not for human consumption.
- For laboratory research use only.
- COA-first research supply.
- Batch documentation.
- Research-grade peptide materials.
- In vitro / qualified research buyer framing where appropriate.

Banned/high-risk:

- Weight loss, fat loss, appetite, obesity, diabetes.
- Heal, healing, repair, recovery, injury, tendon, pain.
- Anti-aging, skin rejuvenation, muscle growth, libido.
- Dose, dosing, protocol, inject, injection, cycle.
- Before/after bodies, transformation imagery, injection visuals.
- “You” statements tied to body/health outcomes.

### Department 3 — Funnel / CRO

First paid path must be:

```text
compliant Meta ad
-> compliant catalog/product landing page
-> approved PayPal checkout
-> server-confirmed Purchase event
-> retargeting/audience data
-> next creative decisions from real conversion data
```

Destination staged for first packet:

- `https://serenityresearchlabs.com/products_page/code.html`

Reason:

- Safer than product-specific claims for cold traffic.
- Lets the ad sell trust/documentation rather than outcomes.
- Keeps initial policy risk lower than Retatrutide/BPC-specific hooks.

### Department 4 — Creative production

Brand look:

- Premium dark clinical / modern lab aesthetic.
- Navy/black + clean white + Serenity blue accent.
- Vial macros, COA overlays, batch/documentation cards, catalog UI.
- No humans required for first launch.
- No body transformation or medical visuals.

Initial creative pack:

- 5 ad variants already generated in launch packet.
- Format: static/video-ready concepts with primary text, headline, description, CTA, visual prompt, and shot list.

### Department 5 — Media buying

First campaign draft:

- Platform: Meta.
- Campaign: `SRL_META_PROSPECTING_PURCHASE_COA_FIRST_2026Q2`.
- Objective: Sales only after Purchase event is verified.
- Conversion location: Website.
- Optimization event: Purchase only after PayPal capture/webhook confirmation.
- Structure: 1 campaign, 1 broad ad set, 5 ads.
- Targeting posture: broad; creative does the targeting.
- Budget posture: $20–$30/day only after Joshua explicit approval.
- Review cadence: first 72 hours for breakage/rejection only; real read at 5–7 days or meaningful spend.

If Purchase is not verified:

- Do not run Purchase optimization.
- At most stage a draft or run a tiny approved technical smoke test, not a real scaling campaign.

### Department 6 — Measurement / Analytics

Pre-launch event checklist:

- PageView fires on landing page.
- ViewContent fires on product/catalog page if implemented.
- AddToCart fires only on cart add.
- InitiateCheckout fires only when checkout starts.
- Purchase fires only after real PayPal capture/webhook confirmation.
- UTM source/medium/campaign/content persist into checkout lifecycle logs.
- Meta Pixel/CAPI events deduplicate correctly if both are used.

Current missing credentials/systems:

- PayPal sandbox/live client ID.
- PayPal sandbox/live client secret.
- PayPal webhook ID / verification setup.
- Confirmation PayPal/category use is acceptable for Serenity's research-use peptide model.
- Meta Pixel ID.
- Meta Conversions API token.
- Meta verified domain / Events Manager access.
- Meta ad account access.
- GitHub git push credential/token or manual push from Joshua.

## Work staged now

Generated current first-launch packet:

- `/Users/joshlemos/Peptides./serenity_website_updated/ads/launch-packets/2026-06-06/srl_meta_prospecting_purchase_coa_first_2026q2/brief.json`
- `/Users/joshlemos/Peptides./serenity_website_updated/ads/launch-packets/2026-06-06/srl_meta_prospecting_purchase_coa_first_2026q2/approval.md`

This packet uses the corrected destination:

- `https://serenityresearchlabs.com/products_page/code.html`

Internal compliance status:

- `approved_for_internal_packet`
- This does not mean approved for launch.
- Joshua approval is still required before any public/customer-facing use, ad spend, or live campaign setup.

## Immediate next execution order

1. Fix GitHub push/deploy path.
2. Create clean hotfix branch from production/main.
3. Bring in only production funnel blockers:
   - `js/inventory-status.js`
   - `js/preorder-interest.js`
   - checkout/payment copy/config cleanup
   - backend readiness route if required for QA
4. Run quality gate.
5. Deploy only after approval if payment/copy behavior changes.
6. Verify live smoke test.
7. Add PayPal sandbox/live credentials and verify capture/webhook Purchase event.
8. Add Meta Pixel/CAPI credentials and verify event map.
9. Joshua approves launch packet, budget, URL, creative, and timing.
10. Launch controlled first Meta campaign.

## Joshua action required

Highest leverage human action:

```bash
cd '/Users/joshlemos/Peptides./serenity_website_updated'
gh auth refresh -h github.com -s repo
git push origin HEAD
```

If that fails, GitHub git HTTPS push credential/token is still the blocker.

Approval needed before live ads:

- Approve first Meta campaign budget: $20–$30/day or specify another amount.
- Approve destination URL after live funnel passes QA.
- Approve final ad copy/creative packet.
- Provide/confirm Meta Pixel + CAPI access.
- Provide/confirm PayPal sandbox/live credentials and webhook setup.
