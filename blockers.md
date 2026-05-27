# Serenity website polish blockers

Updated: 2026-05-27

## Phase 1 — Homepage

- Pull blocker: repo is on branch `feat/sms-only-discount-ad-system-20260519` with substantial existing dirty/untracked work and no upstream tracking branch. I did not force-pull or reset because that could overwrite prior local work.
- Before screenshot blocker: no clean pre-change local baseline was available after the repo opened dirty. After screenshots were generated instead at `docs/screenshots/homepage-after-mobile-first-load.png`, `docs/screenshots/homepage-after-mobile-verified.png`, `docs/screenshots/homepage-after-desktop-first-load.png`, and `docs/screenshots/homepage-after-desktop-verified.png`.
- Test tooling blocker: `python3 -m pytest -q` failed because pytest is not installed in this Python environment. I ran the catalog test functions directly as a fallback and they passed.

## Phase 2 — Product SKU audit blockers

Source of truth issue:
- No master price sheet file was found in the repo (`master`, `price`, `SKU`, csv, xlsx searches did not surface one). I used `server.py::PRODUCT_CATALOG` only as the internal checkout source of truth, not as an external/master-sheet replacement.

SKU findings from the requested 10:

| Requested SKU | Page found | Current primary product image | Price status vs server catalog | Compliance status | Blocker |
|---|---:|---|---|---|---|
| BPC-157 | Yes: `product_detail_bpc_157/code.html` | `../images/products/bpc157.webp?v=4` | $44.99 matches server catalog | Has research-use-only + PubMed | Needs image confirmation: not mapped to current `images/products/real-vials/manifest.json` minimalist vial set. |
| TB-500 | Yes: `product_detail_tb500/code.html` | `../images/products/tb500.webp?v=4` | $49.99 matches server catalog | Has research-use-only + PubMed | Needs image confirmation: not mapped to current real-vials manifest. |
| GHK-Cu | Yes: `product_detail_ghkcu/code.html` | `../images/products/real-vials/ghk-cu-50mg.webp?v=7` | $39.99 matches server catalog | Has research-use-only + PubMed | No master sheet available to verify against external price authority. |
| GLOW | Yes: `product_detail_glow/code.html` | `../images/products/real-vials/the-glow-stack.webp?v=7` | $89.99 matches server catalog | Has research-use-only + PubMed | No master sheet available to verify against external price authority. |
| Retatrutide | Yes: `product_detail_retatrutide/code.html` | `../images/products/real-vials/retatrutide-5mg.webp?v=7` | $79.99 matches server catalog | Has research-use-only + PubMed | No master sheet available to verify against external price authority. |
| TrueTide | Mapped to `product_detail_tirzepatide/code.html` only by likely intent; not explicitly named TrueTide in the page path | `../images/products/real-vials/tirzepatide-5mg.webp?v=7` | $79.99 matches server catalog for `tirzepatide` | Has research-use-only; PubMed marker not found | Need Josh/master-sheet confirmation that TrueTide = Tirzepatide and cite block needs audit. |
| CJC-1295/Ipa | Yes: `product_detail_cjcipa/code.html` | `../images/products/real-vials/cjc-1295-ipamorelin-5mg.webp?v=7` | $54.99 matches server catalog | Has research-use-only + PubMed | No master sheet available to verify against external price authority. |
| CJC-1295 No DAC | No page found | None | Not in server catalog | Not verifiable | Missing SKU/page/catalog mapping. Do not guess. |
| MT-II | Yes: `product_detail_mt2/code.html` | `../images/products/real-vials/mt-2-10mg.webp?v=7` | $34.99 matches server catalog | Has research-use-only + PubMed | Page contains sensitive words in context/disclaimers; needs human/FDA claims audit before public launch. |
| BAC Water | Yes: `product_detail_bacwater/code.html` | `../images/products/bacwater.webp?v=6` | $9.99 matches server catalog | Has research-use-only + PubMed | Needs image confirmation: not mapped to current real-vials manifest. |

Phrase scan note:
- Raw prohibited-term scan found words like `treat`, `cure`, `diagnose`, `human use`, `inject`, and `dose` on some pages. Some are inside negative disclaimers such as “not intended to diagnose/treat/cure/prevent.” These still need a proper compliance read; I did not auto-edit claims without the master sheet/legal source.

## Phase 3 — Affiliate system blockers

- Public affiliate signup, live affiliate links, commission promises, dashboard access for partners, payout setup, and partner outreach remain approval-gated.
- Current repo has internal attribution scaffolding (`affiliate_code`, `affiliate_source`, frontend persistence, backend event capture), but no approved live platform credentials or payout account.
- AllayPay/processor situation is not enough to assume ACH or crypto payout support through an affiliate platform. Platform payout method must be verified during account setup before public launch.

## Phase 4 — Existing tracked blocked items

Confirmed existing tracking/artifacts exist; I did not duplicate:

- FDA/public revenue/legal/compliance approval gate: `docs/serenity-human-attn-public-revenue-approvals-task-t_a54d8f74-2026-05-26.md`
- Credential/access gate including affiliate/payment/legal sections: `docs/serenity-private-credential-access-handoff-2026-05-20.md`
- Kanban queued work artifact: `docs/serenity-gtm-kanban-queued-work-2026-05-27.md`
- Affiliate private/internal roundoff artifact: `docs/serenity-affiliate-system-roundoff-2026-05-27.md`
