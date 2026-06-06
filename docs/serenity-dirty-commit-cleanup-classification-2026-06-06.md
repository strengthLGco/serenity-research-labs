# Serenity Dirty Repo Cleanup Classification

Created: 2026-06-06
Repo: `/Users/joshlemos/Peptides./serenity_website_updated`

## Immediate state

- Current branch: `feat/sms-only-discount-ad-system-20260519`
- Local branch is ahead of remote, but GitHub push is blocked by 403.
- Quality gate added in commit `test: add scalable website quality gate`.
- Verified command: `python3 scripts/quality_gate.py`
- Verified result: `40 passed`; secret-pattern scan passed.

## Classifications

### P0 — production site code, polish before broad commit

Files include homepage, product pages, checkout success, COA pages, lead capture JS, server, lifecycle code, and product pricing data.

Action:
- Review as a single revenue-funnel polish package.
- Keep only changes that improve conversion, compliance, tracking, or product clarity.
- Run quality gate after each chunk.
- Do not deploy live checkout or public ads without approval.

### P0 — GitHub access blocker

Issue: `git push origin HEAD` returns GitHub 403.
Impact: no backup/review of local commits or new testing gate.
Exact action needed:

```bash
gh auth refresh -h github.com -s repo
cd '/Users/joshlemos/Peptides./serenity_website_updated'
git push origin HEAD
```

If still blocked: confirm `strengthLGco` has write/admin access to `strengthLGco/Serenity-website`.
Expected outcome: branch pushes; future commits can be protected by GitHub/CI.

### P1 — tests and quality system

Includes existing modified tests plus new quality framework.

Action:
- Keep test changes that map directly to contracts: lead capture, lifecycle consent, PayPal capture, ads brief generation, static page quality.
- Avoid brittle visual/aesthetic tests until browser tooling is added.
- Add image-budget and catalog-parity tests next.

### P1 — brand assets, labels, generated images

Includes label SVG changes, generated supplier packs, 40x20 labels, product image prepass, and generation scripts.

Action:
- Keep source inputs + final optimized assets.
- Do not commit raw experiments, duplicated labels, or supplier zip archives unless clearly needed.
- Product images should be rerun/cleaned, compressed to `.webp`, and mapped into product pages.
- COAs should become product-page linked files once Joshua sends final COAs.

### P1 — ads/GTM strategy

Includes Meta ad system docs, ad packets, Klaviyo/SMS lifecycle docs, ad brief generator, and product-angle strategy.

Action:
- Keep as internal strategy/docs until public ad approval.
- Ads remain research-use-only and must avoid direct human-use, disease, weight-loss guarantee, healing, or outcome claims.
- Build Meta output around compliant study/literature framing and conversion path readiness.

### P2 — operator docs/backlog

Large volume of untracked docs from prior autonomous runs.

Action:
- Move durable SOPs into docs or Obsidian once vault path is available.
- Compress duplicate nightly reports/backlogs into one living operating-system note.
- Delete/archive stale duplicates only after GitHub push access is fixed or a local backup is created.

### P2 — archive zips/generated packs

Includes supplier pack zip files and packaging archives.

Action:
- Do not commit by default.
- Move to external storage or a clearly ignored local archive.
- Keep only final production-ready assets in repo.

## Obsidian blocker

The configured/fallback Obsidian path resolved to:

`/Users/joshlemos/.hermes/profiles/serenity-local/home/Documents/Obsidian Vault`

That path does not exist in this worker environment, so I could not stash notes directly into Obsidian. I created this repo doc as the fallback record.

## Next revealed tasks

1. HUMAN ACTION REQUIRED: fix GitHub push access.
2. Add image-budget/catalog-parity tests.
3. Add `.gitignore` rules for local runtime data, archives, generated experiments, and cache folders.
4. Consolidate duplicate docs into one Serenity operating-system SOP.
5. Build COA ingestion workflow once Joshua sends final COA files.
6. Create Meta organic/ad content production calendar from the existing ads strategy files.
