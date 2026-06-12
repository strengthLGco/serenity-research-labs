#!/usr/bin/env python3
"""Remove public-page copy Joshua flagged for attorney review on 2026-06-10.

Scope: local repo only. Does not commit, push, deploy, publish, or contact customers.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

PUBLIC_DIR_NAMES = {
    "homepage",
    "products_page",
    "pricing_stacks",
    "checkout",
    "faq_page",
    "about",
    "terms",
    "refund",
    "shipping",
    "privacy",
    "serenity_research_labs_e_commerce_flow",
}
PRODUCT_PREFIXES = ("product_detail_",)

EXCLUDED_PARTS = {
    ".git",
    ".pytest_cache",
    "__pycache__",
    "docs",
    "content",
    "ads",
    "scripts",
    "labels",
    "labels_v2_40x20",
    "supplier_pack_images",
}

PUBLIC_HTML = []
for path in ROOT.rglob("*.html"):
    parts = set(path.parts)
    if parts & EXCLUDED_PARTS:
        continue
    rel = path.relative_to(ROOT)
    top = rel.parts[0] if rel.parts else ""
    if path.name == "index.html" or top in PUBLIC_DIR_NAMES or top.startswith(PRODUCT_PREFIXES):
        PUBLIC_HTML.append(path)

RISKY_REPLACEMENTS = {
    # exact Joshua list
    "Inject subcutaneously": "",
    "inject subcutaneously": "",
    "Subcutaneously": "",
    "subcutaneously": "",
    "Reconstitute with bacteriostatic water": "",
    "reconstitute with bacteriostatic water": "",
    "Stack with": "Pair catalog review with",
    "stack with": "pair catalog review with",
    "Before and after results": "",
    "before and after results": "",
    "Customers report losing": "",
    "customers report losing": "",
    "Limited stock, transform now": "Catalog availability may change",
    "limited stock, transform now": "catalog availability may change",
    "Safe and effective": "Supplied with available batch documentation",
    "safe and effective": "supplied with available batch documentation",
    "Pharmaceutical grade": "Batch-tested research material",
    "pharmaceutical grade": "batch-tested research material",
    "start your transformation": "review current catalog availability",
    "Start your transformation": "Review current catalog availability",
    "change your body": "review catalog documentation",
    "Change your body": "Review catalog documentation",
    "get results fast": "review available documentation",
    "Get results fast": "Review available documentation",

    # public use/prep language found in current pages
    "Requires bacteriostatic water for reconstitution.": "Batch documentation should be reviewed before ordering.",
    "requires bacteriostatic water for reconstitution.": "batch documentation should be reviewed before ordering.",
    "Bacteriostatic water, saline": "Documentation available upon request",
    "bacteriostatic water, saline": "documentation available upon request",
    "Reconstituted in water": "Documentation available upon request",
    "reconstituted in water": "documentation available upon request",
    "Reconstituted peptides are stable for approximately 30 days refrigerated.": "Storage and handling details require document review before publication.",
    "reconstituted peptides are stable for approximately 30 days refrigerated.": "storage and handling details require document review before publication.",
    "Reconstituted": "Post-preparation",
    "reconstituted": "post-preparation",
}

# Replace public page sections that give preparation/storage specifics.
STORAGE_SECTION_RE = re.compile(
    r'(?P<indent>\s*)<div class="mt-6 p-4 bg-surface-container-low rounded-lg">\s*\n'
    r'\s*<p class="text-\[10px\] font-bold uppercase tracking-widest text-outline mb-3">Storage Requirements</p>\s*\n'
    r'\s*<div class="space-y-2">.*?</div>\s*\n'
    r'\s*</div>',
    flags=re.S,
)
STORAGE_REPLACEMENT = '''\g<indent><div class="mt-6 p-4 bg-surface-container-low rounded-lg">
\g<indent>  <p class="text-[10px] font-bold uppercase tracking-widest text-outline mb-3">Documentation Notice</p>
\g<indent>  <p class="text-xs text-on-surface-variant leading-relaxed">Storage, preparation, and handling details must be reviewed against current batch documentation before publication or use in customer-facing materials.</p>
\g<indent></div>'''

# Replace solubility rows that can imply preparation instructions.
SOLUBILITY_ROW_RE = re.compile(
    r'(?P<indent>\s*)<div class="flex justify-between items-center py-2 border-b border-outline-variant/10">\s*\n'
    r'\s*<span class="text-xs text-on-surface-variant">Solubility</span>\s*\n'
    r'\s*<span class="text-xs font-semibold text-on-surface">.*?</span>\s*\n'
    r'\s*</div>',
    flags=re.S,
)
SOLUBILITY_REPLACEMENT = '''\g<indent><div class="flex justify-between items-center py-2 border-b border-outline-variant/10">
\g<indent>  <span class="text-xs text-on-surface-variant">Documentation</span>
\g<indent>  <span class="text-xs font-semibold text-on-surface">Available upon request</span>
\g<indent></div>'''

changed = []
for path in PUBLIC_HTML:
    text = path.read_text()
    original = text
    for old, new in RISKY_REPLACEMENTS.items():
        text = text.replace(old, new)
    text = STORAGE_SECTION_RE.sub(STORAGE_REPLACEMENT, text)
    text = SOLUBILITY_ROW_RE.sub(SOLUBILITY_REPLACEMENT, text)
    # Remove duplicated whitespace from blanked risky snippets without changing layout materially.
    text = re.sub(r">\s+<", ">\n<", text)
    if text != original:
        path.write_text(text)
        changed.append(str(path.relative_to(ROOT)))

DOC_PATH = ROOT / "docs" / "compliance-risky-phrase-table-2026-06-10.md"
DOC_PATH.write_text("""# Serenity Compliance Risky Phrase Table — 2026-06-10

Joshua supplied these as hard-removal or attorney-review items before public publishing.

| Risky Original Phrase / Page Type | Why It Is Risky | Required Action / Safer Direction |
|---|---|---|
| Inject subcutaneously | Human-use instruction. | Remove. |
| Reconstitute with bacteriostatic water | Use/preparation instruction tied to administration. | Remove from public page; attorney review required. |
| Stack with | Bodybuilding/personal-use implication. | Remove or rewrite as neutral catalog/documentation navigation. |
| Before and after results | Testimonial/result claim. | Remove. |
| Customers report losing | Weight-loss testimonial claim. | Remove. |
| Limited stock, transform now | Drug-like urgency and body-transformation marketing. | Use neutral availability wording only; catalog availability may change. |
| Safe and effective | Drug efficacy/safety claim. | Use supplied with available batch documentation only if true. |
| Pharmaceutical grade | Implies regulated drug quality unless substantiated. | Use batch-tested research material only if substantiated; attorney review recommended. |
| Product detail pages | Highest risk for intended-use claims, dosing language, product identity, and drug comparisons. | Attorney review before publishing. |
| Checkout page | Must avoid completing sales that appear intended for human use. | Attorney review before publishing. |
| FAQ page | Easy place to accidentally provide use, dosing, safety, or legal advice. | Attorney review before publishing. |
| Testimonials/reviews page | Medical, body, weight, recovery, or performance outcomes should not be published. | Do not publish outcome testimonials. |
| Blog/education pages | Articles can create intended-use evidence even if product pages are cleaned up. | Separate from sales; counsel review before publication. |
| Affiliate pages | Affiliates can create claims the company may still be exposed to. | Counsel-approved claim rules required. |
| Ads and landing pages | FTC advertising rules apply to implied claims, not just direct wording. | Approval and compliance review required before launch. |
| Email/SMS flows | Promotional claims and urgency language can create same risk as website copy. | Approval and compliance review required before send. |
| Terms, refund, shipping, and compliance policy pages | Should match actual product category and sales process. | Attorney review before publishing. |

## Hard No List

Do not publish human-use language, dosage language, medical claims, body claims, drug comparisons, testimonials, or misleading urgency.

Examples: take, use, inject, consume, administer, apply, cycle, mg per week, protocol, vial instructions, reconstitution, treats, cures, prevents, diagnoses, mitigates, fat loss, muscle gain, healing, recovery, metabolism, hormones, Ozempic, Wegovy, Mounjaro, Zepbound, FDA-approved alternative, lost weight, healed injury, gained muscle, felt better, start your transformation, change your body, get results fast.

## Final Recommendation

Before launch, remove all public copy that explains what a compound does in the body. Keep public pages limited to catalog identity, documentation, research-use restrictions, eligibility, and checkout compliance confirmations. If educational content is needed, separate it from product sales and have counsel review it before publication.
""")
changed.append(str(DOC_PATH.relative_to(ROOT)))

for item in changed:
    print(item)
print(f"Changed files: {len(changed)}")
