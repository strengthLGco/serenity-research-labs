# Serenity website lessons / decisions

Updated: 2026-05-27

## Affiliate platform decision

Decision: do not activate a paid/live affiliate platform tonight. Keep Serenity on private/manual attribution until the ecommerce/payment stack is final, then pick based on the final checkout platform.

If Serenity moves to Shopify: choose GoAffPro first for zero-volume launch testing.

Why:
- GoAffPro pricing page was reachable and explicitly says “Start for FREE,” with Shopify app support.
- It is the lowest-risk zero-volume option if Shopify becomes the store backend.
- It supports the immediate Serenity need: private/manual approval, tracking links/codes, and basic affiliate operations without upfront SaaS cost.

Runner-up:
- UpPromote is Shopify-native and has “Start for free” positioning plus PayPal auto-pay language on its pricing page. It may be stronger if Josh wants a more polished Shopify-native affiliate portal later.

Not picked tonight:
- Refersion. The pricing page was reachable but did not expose enough usable zero-volume cost/payout detail in the fetched page. Do not choose it until pricing and payout support are verified directly.

Payout posture:
- Commission model can be drafted internally at 15–20%, but do not publish or promise commissions until Josh approves the exact terms.
- Crypto payout support was not verified from the fetched public pages. ACH support was not verified either. Treat payouts as manual/admin-reviewed until a platform account confirms supported payout rails.
- AllayPay/payment processor status means the affiliate decision should not assume Stripe-native payout flows.

Implementation posture:
- Current repo attribution scaffolding is safe: `affiliate_code`, `affiliate_source`, UTM persistence, backend lifecycle capture.
- Live signup flow, public affiliate dashboard, payout method, and partner links remain approval-gated.

Exact next-action card if not finished tonight:
- “Verify affiliate payout rails inside selected platform trial: confirm ACH, PayPal, and crypto/manual payout support; screenshot settings; do not invite affiliates.”

## Homepage polish decision

- Age gate should persist first verified entry via `localStorage` key `serenity_age_verified` plus the server `/api/verify-age` cookie path.
- Static/local preview must not re-fire the gate on every page when the age-status API is unavailable, as long as local proof exists.
- Desktop nav spacing should be moderate, not oversized: `clamp(2rem, 3.2vw, 3.75rem)`.
- Hero positioning should explicitly carry: science-first, faith-driven, founder-led.
