# Serenity GTM queued work — 2026-05-27

Kanban destination: serenity-gtm board/lane when Kanban integration is available.

## Queue tonight

1. Affiliate intake v0
   - Build private/admin-only affiliate application intake.
   - Fields: name, email, phone optional, audience/channel, sample content links, intended traffic source, disclosure acknowledgement, banned-claims acknowledgement.
   - No public page and no commission promise.
   - Approval gate: required before any partner receives a live code.

2. Affiliate admin export rollup
   - Add safe internal summary over local lifecycle data by affiliate_code / affiliate_source.
   - Counts only: leads, interest captures, viewed product, added to cart, started checkout, manual checkout intent.
   - No commission math until payout terms are approved.

3. Frontend affiliate attribution regression tests
   - Test first-touch localStorage persistence for affiliate_code / aff / ref and affiliate_source / partner.
   - Verify lead capture, preorder interest, product view/add-to-cart, and checkout intent payloads include affiliateCode and affiliateSource.

4. Product image refresh backlog
   - Replace legacy storefront images for BPC-157, TB-500, IGF-1 LR3, and bacteriostatic water with final premium vial assets when approved assets exist.
   - Do not fabricate lab proof or batch claims.

5. COA status hardening
   - Add visible status chips: Document link available / Awaiting supplier-lab document.
   - Keep copy tied to the COA library; avoid “COA included with every order” until every current batch has a document.

6. Subscription/payment gate cleanup
   - Keep recurring/subscription UI hidden until payment processor and renewal backend are live-tested.
   - Later: implement only after Josh approves processor, recurring terms, refund policy, and compliance review.

## Blockers

- Kanban tool/CLI was not available in this worker environment, so I queued the work in this repo doc instead of creating live cards.
- Public affiliate launch, partner outreach, payouts, ads, or platform purchase still require Josh approval.
