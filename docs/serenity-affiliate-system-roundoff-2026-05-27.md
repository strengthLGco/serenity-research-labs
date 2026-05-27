# Serenity affiliate system round-off — 2026-05-27

## Decision

Keep the affiliate program approval-gated and private until Josh approves public recruitment, payout terms, platform selection, and compliance review.

This update rounds off the safe internal layer: attribution capture, launch criteria, platform recommendation, compliance controls, and queued next work. No public affiliate launch, live links, commission promises, or payouts are approved by this document.

## What is now safe to build around

### Attribution parameters

Use these on internal/private test links now:

- `utm_medium=affiliate`
- `affiliate_code=<approved-internal-code>`
- `affiliate_source=<manual_seed|discord|creator|email|partner>`

Examples:

- `/homepage/code.html?utm_source=x&utm_medium=affiliate&utm_campaign=affiliate_seed&affiliate_code=labpartner7&affiliate_source=manual_seed`
- `/products_page/code.html?utm_source=discord&utm_medium=affiliate&utm_campaign=batch_docs&affiliate_code=partner_alpha&affiliate_source=discord`

The backend preserves affiliate fields through local lead/event capture, and the frontend now persists first-touch affiliate/referral parameters into safe localStorage so multi-page browsing does not drop private partner attribution before lead, interest, cart, or checkout events fire. This supports dry-run attribution without issuing live payout promises.

### Current allowed posture

Allowed now:

1. Collect internal/private affiliate attribution on leads and lifecycle events.
2. Draft affiliate applications, terms checklist, disclosure copy, banned-claims policy, and fraud review SOP.
3. Manually review potential partners before giving any code.
4. Use affiliate codes internally for tracking dry runs only.
5. Compare platforms after checkout/payment stack is chosen.

Blocked until Josh approval:

1. Public recruitment page or public Discord/social affiliate announcement.
2. Live affiliate links/codes given to partners.
3. Commission percentages, recurring commission promises, payouts, or payout schedule.
4. Any partner/customer/vendor outreach.
5. Any public affiliate terms or compliance policy publication.

## Platform recommendation

Short version: do not buy an affiliate platform yet. Keep manual/private attribution until the payment processor and ecommerce checkout path are locked.

When ready, evaluate in this order:

1. FirstPromoter — best fit if Serenity ends up with subscription/recurring revenue and needs manual approval controls.
2. Tapfiliate — strong general SaaS/ecommerce affiliate tracking, flexible with coupon codes and manual partner approval.
3. Refersion — stronger ecommerce orientation, useful if the store migrates to a more standard commerce stack.
4. Rewardful — good for Stripe/SaaS style recurring subscriptions, but less useful if Stripe is not the final processor.
5. GoAffPro — cheap and Shopify-friendly; only consider if the stack moves to Shopify or a Shopify-like backend.

Current no-go: choose nothing until payment processor compatibility is known. Payment/subscription decisions are still gated.

## Compliance controls for affiliates

Every affiliate must accept these before live approval:

- Clear compensation disclosure near every link/code: “I may earn a commission if you order through this link/code.”
- No human-use, dosing, injection, protocol, cycle, medical, disease, treatment, cure/prevention, safety, side-effect, before/after, body-transformation, recovery, fat-loss, muscle-growth, hormone, anti-aging, or personal-use testimonial claims.
- No unsupported purity, testing, sterility, origin, or manufacturing claims. Link batch documentation instead.
- No spam, risky DMs, brand-term bidding, fake scarcity, fake reviews, or resale positioning.
- Serenity can pause/revoke codes and hold review of commissions after banned claims, refunds, chargebacks, fraud flags, or compliance violations.

## Draft commission model for later approval only

Do not publish these yet. Use for internal margin planning:

- Conservative seed: 10% first order only.
- Growth test: 12% first order, no recurring until retention/refunds are known.
- VIP/creator: 15% first order only after proof of compliant content.
- Recurring/subscription commissions should stay blocked until payment processor, subscription margins, refund policy, and compliance monitoring are real.

## Next implementation queue

1. Build affiliate application intake as a private/internal form or admin-only endpoint.
2. Add exported fields in admin lifecycle export review flow: affiliate_code, affiliate_source, utm_medium, lead/order intent totals.
3. Add regression tests for persisted frontend attribution across lead capture, preorder/restock interest, product view, add-to-cart, and checkout intent payloads.
4. Draft affiliate terms checklist and one-page banned-claims acknowledgement.
5. Create approved copy bank: COA/library angle, batch documentation angle, research-supply transparency angle, restock alert angle.
6. Decide platform only after processor/ecommerce stack is final.

## Evidence / code linkage

Code updates made in this round:

- `js/lead-capture.js`, `js/preorder-interest.js`, and `js/cart.js` now persist first-touch affiliate/referral parameters and attach `affiliateCode` / `affiliateSource` to frontend event payloads.
- `serenity_lifecycle.py` extracts `affiliate_code` and `affiliate_source` from payloads, landing URLs, or referrers.
- `server.py` carries affiliate attribution into lead capture, interest capture, lifecycle events, and Stripe metadata/webhook records when Stripe is eventually approved.
- `tests/test_lifecycle_events.py` verifies affiliate attribution survives lead capture and event backup.

## Approval needed before launch

Exact approval phrase Josh can use later:

`Approved: launch affiliate program privately with manual approval only, commission model <model>, disclosure rules from docs/serenity-affiliate-system-roundoff-2026-05-27.md, and no public recruitment until separate approval.`
