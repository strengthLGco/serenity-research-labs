# Serenity GTM + Preorder + Lifecycle System

## Goal
Build a practical system that does 3 things together:
1. drives qualified traffic from ads,
2. captures demand when products are unavailable or a buyer is not ready yet,
3. converts and retains buyers through email + SMS without relying on one-off manual follow-up.

This plan is written against the current Serenity stack:
- custom Flask/HTML storefront on Render
- existing `lead-capture.js` modal
- existing `/api/lead-capture` endpoint with local JSONL backup
- current need for paid traffic readiness, conversion tracking, sold-out capture, and recurring promotions

## Non-Negotiables
- Keep research-use framing and disclaimers on every capture surface.
- Do not launch paid traffic until the paid-ad readiness checklist and website/payment readiness checklist are green enough for controlled testing.
- Keep SMS opt-in explicit, separate, and logged with consent text + timestamp + source.
- Keep local backups of leads/events even if a third-party CRM is added.

## Recommended Stack

### 1) Lifecycle/CRM: **Klaviyo as the main system**
Use Klaviyo as the primary lifecycle engine for both email and SMS.

Why:
- one system for profiles, segments, campaigns, and automations
- supports custom API events from the Flask backend
- handles welcome flows, abandoned checkout, back-in-stock, preorder, promo campaigns, and winback in one place
- easier than stitching Mailchimp + Postscript + spreadsheets together

### 2) SMS fallback if needed: **Twilio only if Klaviyo SMS becomes a blocker**
If there is compliance friction or account setup drag with Klaviyo SMS, keep Klaviyo for email/profiles and use Twilio for transactional or controlled SMS sends.

### 3) Ads
- **Meta** for the clearest conversion path and retargeting later
- **TikTok** for top-of-funnel creative testing and lower-cost attention
- Start with small-budget tests only after pixel/events/landing pages are verified

### 4) Tracking/Attribution
- UTM discipline on every ad
- server-side event logging in Flask
- Klaviyo profile + event sync
- pixel only after privacy/compliance review and landing-page match are ready

## Core System Architecture

### A. Traffic Layer
Ad or organic visitor lands on:
- homepage
- product page
- collection page
- sold-out product page
- checkout

### B. Capture Layer
There should be **three capture modes**, not just one popup.

1. **General lead capture**
   - existing `SERENITY15` modal
   - purpose: first-touch email/SMS capture
   - CTA: updates, documentation, and researcher-only offers

2. **Sold-out / back-in-stock capture**
   - shown on unavailable SKUs
   - CTA: “Get notified when this item is available again”
   - capture fields:
     - email required or phone required
     - optional SMS consent checkbox
     - product/SKU interest stored

3. **Preorder / reserve spot capture**
   - for products intentionally opened before inventory is live
   - CTA: “Reserve your spot” or “Join preorder list”
   - capture fields:
     - email
     - phone optional
     - SMS consent optional
     - product/SKU
     - quantity intent optional
   - phase 1 can be notify-only
   - phase 2 can support actual preorder deposits if payment rail/legal review allows it

### C. Event Layer
Every important action should create both:
- a **local backup event** in Serenity data storage
- a **Klaviyo event/profile update**

Minimum events:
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

### D. Messaging Layer
Flows should branch by:
- source channel
- product interest
- SMS consent
- purchase status
- engagement level

## Funnel Design

### 1. Ads -> Landing/Product Page
Use only a few compliant offers at launch:
- documentation-first education
- COA/process trust
- research-only inventory updates
- first-order incentive only if checkout is operational

Do **not** send paid traffic to generic pages if the ad is SKU-specific.
Every ad should map to:
- one page,
- one CTA,
- one audience intent.

### 2. Page -> Capture
Each page should present the highest-intent next step:
- homepage: lead capture
- product page in stock: add to cart + email/SMS capture if exit intent or delay
- product page sold out: back-in-stock / preorder capture
- checkout: abandoned checkout recovery hooks

### 3. Capture -> Lifecycle
Once captured, contacts enter the correct flow automatically.

## Required Flows

### Flow 1 — Welcome / First-touch
**Trigger:** lead captured from popup, footer form, product form, or ad-specific form

Email/SMS sequence:
1. immediate: welcome + research-only framing + promo if applicable
2. +1 day: documentation/process trust message
3. +3 days: best products / collections / FAQ
4. +5 days: soft conversion nudge

Goal:
- first purchase
- educate before pushing too hard

### Flow 2 — Browse Abandonment
**Trigger:** viewed product or collection, no add-to-cart, known profile

Message ideas:
- product reminder
- documentation/COA angle
- FAQ / trust angle

### Flow 3 — Cart / Checkout Abandonment
**Trigger:** started checkout but no completed purchase

Sequence:
1. 1 hour
2. 20–24 hours
3. 48 hours

Content:
- remind what was left behind
- reinforce documentation / shipping / support
- optionally include offer reminder if already unlocked

### Flow 4 — Sold Out / Back-In-Stock
**Trigger:** back-in-stock request on a specific SKU

Sequence:
1. immediate confirmation
2. restock alert when inventory returns
3. 24-hour urgency follow-up if still in stock

Needs:
- product ID / SKU saved on profile or event
- inventory update trigger from admin/backend

### Flow 5 — Preorder Interest / Reserve Spot
**Trigger:** preorder form submitted

Sequence:
1. immediate confirmation
2. status update when preorder opens
3. reminder before close or before stock lands
4. launch day notification

If real preorder payment is enabled later:
- confirmation
- expected ship window
- update cadence
- delay notice flow

### Flow 6 — Post-Purchase
**Trigger:** purchase completed

Sequence:
1. confirmation
2. shipping / order status
3. trust / support FAQ
4. second-purchase cross-sell after delay

### Flow 7 — Promo / Campaign Broadcasts
Use campaigns, not only automations, for:
- restocks
- new arrivals
- inventory drops
- documentation updates
- holiday/weekend promotions

Segments:
- all email subscribers
- SMS opted-in only
- product-interest segments
- non-buyers
- first-time buyers
- repeat buyers

## Implementation Plan

### Phase 1 — Fix the foundation
**Objective:** make the current capture system usable as a real CRM intake.

Build:
1. keep `/api/lead-capture` local JSONL backup
2. add `consent_timestamp`, `consent_source`, `page_url`, `utm_*`, and `interest_type`
3. sync captured leads into Klaviyo profiles/list
4. standardize form components across homepage, product pages, and footer
5. add hidden UTM capture in frontend JS
6. create a simple admin/inventory config source for `in_stock`, `sold_out`, `preorder_open`

Deliverables:
- clean lead records
- one source of truth for lifecycle triggering
- reliable promo unlock + lead attribution

### Phase 2 — Add sold-out + preorder system
**Objective:** never waste high-intent traffic on dead-end product pages.

Build:
1. product status mapping per SKU
2. conditional CTA swap:
   - in stock -> Add to Cart
   - sold out -> Notify Me
   - preorder -> Reserve Spot / Preorder
3. new backend endpoint, recommended: `/api/interest-capture`
4. payload fields:
   - `interest_type`: `back_in_stock` | `preorder`
   - `product_id`
   - `product_name`
   - `email`
   - `phone`
   - `sms_consent`
   - `source`
   - `utm_campaign`, `utm_source`, `utm_medium`, `utm_content`, `utm_term`
5. trigger Klaviyo events based on interest type
6. create back-in-stock and preorder flows in Klaviyo

Deliverables:
- sold-out recovery system
- SKU-specific waitlist
- zero wasted intent on out-of-stock traffic

### Phase 3 — Conversion tracking + abandoned checkout
**Objective:** recover lost buyers and measure real funnel performance.

Build:
1. identify checkout start event
2. fire `Started Checkout` event to backend/Klaviyo
3. detect purchase success in webhook and push `Purchase Completed`
4. create abandoned checkout flow
5. create purchase confirmation / post-purchase flow
6. log campaign/source attribution on conversion

Deliverables:
- abandoned checkout automation
- purchase event reporting
- usable ad-to-sale visibility

### Phase 4 — Ads launch system
**Objective:** controlled paid traffic with clear routing and measurement.

Build:
1. define campaign naming convention
2. define UTM schema
3. create 2–3 landing page variants aligned to offer angles
4. install approved tracking/pixels
5. log ad performance in tracker
6. small-budget tests only

Suggested first ad angles:
- documentation > hype
- COA/process trust
- inventory/researcher updates

## Data Model

### Lead/Profile fields
- `email`
- `phone`
- `first_name`
- `sms_consent`
- `sms_consent_text`
- `consent_timestamp`
- `consent_source`
- `source_page`
- `utm_source`
- `utm_medium`
- `utm_campaign`
- `utm_content`
- `utm_term`
- `promo_code_unlocked`
- `first_product_interest`
- `last_product_interest`
- `customer_status`

### Event payload fields
- `event_name`
- `timestamp`
- `email`
- `phone`
- `product_id`
- `product_name`
- `interest_type`
- `cart_value`
- `checkout_value`
- `order_id`
- `source_page`
- all UTM fields

## Page-Level Behavior Rules

### Homepage
- general lead capture modal
- sticky CTA into shop or best-sellers
- footer signup

### Product page (in stock)
- add to cart
- optional inline “get updates on this item” form below CTA
- exit-intent or delay capture if visitor hesitates

### Product page (sold out)
- replace add-to-cart with back-in-stock form
- headline: notify me when available
- optional SMS opt-in
- save product-specific interest

### Product page (preorder mode)
- preorder explainer
- reserve spot form or preorder checkout depending on risk tolerance
- set expectation on timing

### Checkout
- checkout start event
- checkout abandonment tracking
- order success event

## Metrics Dashboard
Track these from day one:
- traffic by channel
- lead capture rate
- popup conversion rate
- sold-out capture rate
- preorder capture rate
- add-to-cart rate
- checkout start rate
- purchase conversion rate
- abandoned checkout recovery rate
- revenue per visitor
- revenue per email subscriber
- revenue per SMS subscriber
- first-order conversion by source

## Recommended Immediate Build Order
1. Klaviyo account + list/segment structure
2. extend current lead capture payload + backend storage
3. push lead captures into Klaviyo
4. build sold-out/preorder form component
5. create `/api/interest-capture`
6. create welcome + back-in-stock + preorder flows
7. add checkout start + purchase events
8. add abandoned checkout flow
9. wire UTM tracking throughout
10. only then start paid traffic testing

## Josh Decisions Needed
1. Approve **Klaviyo as the main email + SMS system**.
2. Decide whether preorder should start as:
   - notify-only, or
   - actual preorder deposits later.
3. Approve first ad channels:
   - Meta only first, or
   - Meta + TikTok together.
4. Approve first offer:
   - `SERENITY15`, or
   - no discount / trust-first lead magnet.

## Recommended Default Decision
If we want speed with the least stack sprawl:
- **Klaviyo for email + SMS**
- **notify-only sold-out/preorder in phase 1**
- **Meta first, TikTok second**
- keep existing `SERENITY15` unlock, but test a non-discount trust-first variant later

## Implementation Notes for the Repo
Recommended next code tasks in `serenity_website_updated`:
- create `data/events.jsonl`
- add `utils` or helper functions for event writes + Klaviyo sync
- add `/api/interest-capture`
- add UTM capture helper in `js/lead-capture.js` or shared `js/site.js`
- add product status config file for CTA switching
- add sold-out/preorder UI partial or reusable JS component
- add purchase webhook follow-up hooks for lifecycle events

## Launch Readiness Rule
Ads should not go live just because forms exist.
Green-light launch only when:
- lead capture works
- sold-out capture works
- checkout recovery works
- attribution works
- landing pages match offers
- compliance surfaces are approved enough for controlled traffic
