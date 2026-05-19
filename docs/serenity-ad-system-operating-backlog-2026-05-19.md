# Serenity Ads + Organic Growth Operating Backlog

Created: 2026-05-19 00:45 PDT
Owner: Harry / Serenity Hermes
Business goal: build a compliant, repeatable ad and organic-content system that beats smaller peptide competitors without making prohibited human-use or medical claims.

## Operating thesis

Meta/TikTok/YouTube/X/Reddit distribution is not won by one clever ad. It is won by a system:

1. Compliance-first offer architecture.
2. Fast creative testing with tight feedback loops.
3. UTM/event tracking from first impression through lead capture and checkout intent.
4. Competitor/ad-library monitoring.
5. Organic content volume before scaling paid spend.
6. Paid testing at controlled spend only after tracking and claim QA are green.

## Compliance rails for all channels

Allowed:
- Research-use framing.
- Published-study education.
- COA/testing/purity documentation when accurate.
- Inventory, fulfillment, founder story, lab-quality positioning.
- Private SMS/email opt-in offer language.

Avoid/remove:
- Human-use dosing or protocol guidance.
- Disease treatment, prevention, diagnosis, recovery, fat-loss, muscle-gain, anti-aging, injury-healing, brain-enhancement, libido, tanning, or transformation claims tied to product purchase.
- Fake testimonials or seeded comments pretending to be customers.
- Public sitewide discount claims outside owned opt-in channels.
- Reddit astroturfing. We can participate transparently as Serenity; we should not pretend to be random buyers.

Required footer/disclaimer where practical:
- For laboratory research use only. Not for human consumption, therapeutic use, or diagnostic use.

## Phase 1 — foundation before paid spend

Status: queued/partially implemented.

Tasks:
1. Confirm Meta Business Manager access and ad account ID.
2. Confirm Meta Pixel ID and CAPI access token.
3. Confirm TikTok Business Center/ad account/pixel access.
4. Confirm Google/YouTube access: Google Ads customer ID, GA4 property ID, GTM container ID, YouTube channel manager access.
5. Confirm X API or xurl auth for organic posting.
6. Confirm Reddit account/API path if we are posting transparently as Serenity.
7. Add/verify standard UTM taxonomy:
   - utm_source = meta | instagram | tiktok | youtube | x | reddit | google
   - utm_medium = organic | paid_social | paid_search | community
   - utm_campaign = yyyy-mm-offer-or-theme
   - utm_content = creative_angle_variant
   - utm_term = audience_or_keyword when applicable
8. Verify site lifecycle capture stores:
   - lead capture
   - promo unlock
   - product view
   - add to cart
   - checkout intent

Acceptance gate:
- Local QA green.
- Production `/api/readiness` green after deploy.
- No public medical/human-use claims in creative or landing pages.

## Phase 2 — organic content engine

Daily output target before paid scale:
- 2 short-form vertical videos/day.
- 1 founder/story/BTS post/day.
- 1 study/commentary post/day for X.
- 3-5 transparent Reddit/community replies/week only where useful and compliant.

Content buckets:
1. COA/purity trust: how to read a COA, why testing matters.
2. Compound education: mechanism/research context without human outcomes.
3. Founder/build-in-public: building a research supply company the right way.
4. Compliance education: why research-use language matters.
5. Product availability/inventory notes without human-use claims.

Initial 7 organic video prompts:
1. "What a COA actually tells you before you trust a research supplier."
2. "Why Serenity keeps discounts private to opted-in researchers instead of blasting public coupon codes."
3. "How peptide research suppliers should talk about compounds without crossing into human-use claims."
4. "BPC-157/TB-500: what researchers usually look for in documentation — not human protocols."
5. "GHK-Cu research: copper peptide basics and why purity documentation matters."
6. "Retatrutide research interest is exploding — here is how to evaluate suppliers responsibly."
7. "Building Serenity Research Labs: no shortcuts, just COAs, compliance, and better systems."

## Phase 3 — controlled paid test

Joshua-approved initial budget concept:
- $25/day on Instagram/Facebook once Meta credentials and tracking are live.

Starting structure:
- Campaign objective: traffic or leads, depending on policy review and pixel readiness.
- Budget: $25/day total.
- Audience: broad 21+/35+ splits depending channel and creative angle; avoid sensitive-health targeting.
- Placements: Advantage+ placements initially, then inspect delivery by placement.
- Creative: 3-5 variants max at first.
- Landing path: compliant education/product page or SMS opt-in capture, not aggressive medical claim page.

Test rules:
- Do not judge before meaningful spend/data.
- Kill only obvious compliance risk or clear non-delivery issues early.
- Track creative angle, hook, hold rate if available, CTR, lead capture rate, checkout-intent rate, and comments/compliance risk.

## Phase 4 — competitor intelligence

Recurring checks:
1. Meta Ad Library for peptide/research competitors.
2. TikTok Creative Center/search for compliant-adjacent angles.
3. Reddit search for supplier pain points and trust objections.
4. Google search/SERP monitoring for brand/category terms.
5. X search for peptide research conversations.

Competitor analysis fields:
- Competitor/brand.
- Channel.
- Hook.
- Offer.
- Landing page angle.
- Compliance risk.
- What we can ethically beat.

## Credential checklist Joshua needs to send

Do not paste secrets into random chats if a secure secret manager is available. If Telegram is the only option, send one credential group at a time and I will tell you exactly when it is received/configured.

Meta/Facebook/Instagram:
- Business Manager access or invitation to Serenity account.
- Ad Account ID.
- Page ID and Instagram account connected to the business.
- Meta Pixel ID.
- Meta CAPI access token.
- Dataset/Test Event code if available.

TikTok:
- TikTok Business Center access.
- TikTok Ads account ID.
- TikTok Pixel ID.
- TikTok access token/events API credentials if available.
- Organic account login/access path if you want posting automated.

Google/YouTube:
- Google Ads customer ID.
- GA4 measurement ID/property access.
- GTM container ID/access.
- YouTube channel manager access.
- Google Ads conversion action IDs/labels once created.

X:
- X account access, or xurl OAuth/API credentials.
- App API key/secret/access token if using API automation.

Reddit:
- Approved account/subreddit strategy.
- API client ID/secret only if we automate.
- Rule: transparent posting only; no fake buyer persona posting.

PayPal:
- PayPal Developer app client ID.
- PayPal client secret.
- Webhook ID.
- Environment: sandbox first, then live only after test checkout works.
- Confirmation that account/category is allowed for research-use peptide sales.

Klaviyo/SMS:
- Klaviyo private API key.
- Klaviyo public/site ID.
- SMS list ID.
- A2P/10DLC/SMS compliance status if using SMS sends.

## Overnight operator queue

1. Audit current site copy for discount/compliance leakage.
2. Build first 14-day organic content calendar.
3. Build Meta $25/day test launch packet, but do not launch without credentials and final approval.
4. Build Reddit transparent participation SOP and first 10 safe comment templates.
5. Build competitor monitoring template.
6. Verify production readiness once deployment is complete.
