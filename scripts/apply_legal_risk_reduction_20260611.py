#!/usr/bin/env python3
"""Apply Joshua-requested legal-risk reduction copy pass.

Scope: local repo only. Does not commit, push, deploy, publish, or message customers.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "docs" not in p.parts]
PUBLIC_TEXT_FILES = HTML_FILES + [ROOT / "server.py", ROOT / "js" / "chatbot.js", ROOT / "js" / "lead-capture.js"]

RESEARCH_ONLY = (
    "This material is offered strictly as a laboratory research compound. "
    "It is not intended for human consumption, animal use, medical use, diagnostic use, therapeutic use, or veterinary use. "
    "No claims are made regarding safety, efficacy, or suitability for any health-related purpose."
)
SHORT_RUO = "Laboratory research compound only. Not for human consumption, animal use, medical use, diagnostic use, therapeutic use, or veterinary use."

BANNER = f'''<!-- Compliance Banner -->
<div class="bg-black text-white text-center py-2.5 text-[11px] font-medium tracking-[0.15em] uppercase w-full relative overflow-hidden">
<span class="relative z-10 opacity-90">Research Use Only · Laboratory Materials · Not for Human or Animal Use</span>
</div>
<section class="bg-white border-b border-black/5 px-6 py-5">
<div class="max-w-5xl mx-auto text-center">
<p class="text-[10px] uppercase tracking-[0.2em] font-extrabold text-black mb-2">Research-Use-Only Notice</p>
<p class="text-xs sm:text-sm text-gray-600 leading-relaxed max-w-4xl mx-auto">{RESEARCH_ONLY}</p>
</div>
</section>'''

DISCLAIMER = f'''<!-- FDA Disclaimer -->
<section class="bg-slate-50 py-10 px-6 border-t border-slate-100">
<div class="max-w-3xl mx-auto text-center">
<p class="text-xs text-slate-500 leading-relaxed"><strong class="text-slate-600">Research-use-only disclaimer:</strong> {RESEARCH_ONLY}</p>
</div>
</section>'''

CHECKOUT_NOTICE = f'''<section class="bg-white border border-black/10 rounded-2xl p-5 mb-6">
<p class="text-[10px] uppercase tracking-[0.2em] font-extrabold text-sr-text-primary mb-2">Buyer Acknowledgment Required</p>
<p class="text-xs text-sr-text-secondary leading-relaxed">{RESEARCH_ONLY}</p>
</section>'''

# Visible-copy replacements. Avoid changing paths except Retatrutide asset filenames where old filenames still exist.
REPLACEMENTS = [
    ("Retatrutide", "GLP-3RT"),
    ("retatrutide", "glp-3rt"),
    ("Reta", "GLP-3RT"),
    ("Weight Loss", "Research Materials"),
    ("Weight loss", "Research material"),
    ("weight loss", "research material"),
    ("Fat Loss", "Research Materials"),
    ("fat loss", "research material"),
    ("appetite suppression", "receptor-pathway documentation"),
    ("Appetite suppression", "Receptor-pathway documentation"),
    ("metabolic support", "analytical reference documentation"),
    ("Metabolic Support", "Analytical Reference Compounds"),
    ("Metabolic", "Analytical"),
    ("metabolic", "analytical"),
    ("obesity", "published laboratory literature"),
    ("Obesity", "Published laboratory literature"),
    ("glucose control", "receptor-pathway documentation"),
    ("Glucose control", "Receptor-pathway documentation"),
    ("insulin sensitivity", "receptor-pathway documentation"),
    ("Insulin sensitivity", "Receptor-pathway documentation"),
    ("dosing", "documentation"),
    ("Dosing", "Documentation"),
    ("protocol", "documentation record"),
    ("Protocol", "Documentation Record"),
    ("injection", "non-consumption restriction"),
    ("Injection", "Non-Consumption Restriction"),
    ("before/after", "documentation-only"),
    ("Before/After", "Documentation-Only"),
    ("body-composition", "documentation"),
    ("body composition", "documentation"),
    ("transformation", "documentation"),
    ("Transformation", "Documentation"),
    ("testimonials", "documentation notes"),
    ("Testimonials", "Documentation Notes"),
    ("Compound Sets", "Reference Materials"),
    ("The Gym Stack", "Reference Set RS-201"),
    ("Glow Stack", "Reference Set RS-202"),
    ("G-LOW Research Blend", "Reference Set RS-202"),
]

# These terms are OK inside the required legal disclaimer; outside that, soften them.
SOFTEN = [
    ("medicine", "regulated product"),
    ("Medicine", "Regulated Product"),
    ("treatment", "health-related purpose"),
    ("Treatment", "Health-Related Purpose"),
    ("supplement", "regulated consumer product"),
    ("Supplement", "Regulated Consumer Product"),
    ("therapy", "health-related purpose"),
    ("Therapy", "Health-Related Purpose"),
    ("injectable", "laboratory material"),
    ("Injectable", "Laboratory Material"),
]

# Preserve filesystem paths for existing pages/assets after global product-name replacement.
PATH_REPAIRS = [
    ("product_detail_glp-3rt", "product_detail_retatrutide"),
    ("../coa/glp-3rt.html", "../coa/retatrutide.html"),
    ("/coa/glp-3rt", "/coa/retatrutide"),
    ("glp-3rt-5mg.webp", "retatrutide-5mg.webp"),
    ("glp-3rt-endotoxin-coa.pdf", "retatrutide-endotoxin-coa.pdf"),
    ("glp-3rt-purity-coa.pdf", "retatrutide-purity-coa.pdf"),
    ("label_glp-3rt", "label_retatrutide"),
]

PRODUCT_DETAIL_FILES = sorted(ROOT.glob("product_detail_*/code.html"))

changed = []

def normalize_repeated_compliance(text: str) -> str:
    # Remove all current top legal blocks after body, then insert one consistent block.
    text = re.sub(r"\s*<!-- Compliance Banner -->\s*<div[\s\S]*?</section>", "", text, count=1)
    text = re.sub(r"\s*<!-- Compliance Banner -->\s*<div[\s\S]*?</div>", "", text, count=1)
    text = re.sub(r"\s*<section class=\"bg-white border-b border-black/5 px-6 py-5\">[\s\S]*?</section>", "", text, count=2)
    text = text.replace("<body", "@@BODY@@", 1)
    text = text.replace("@@BODY@@", "<body", 1)
    m = re.search(r"(<body[^>]*>)", text)
    if m:
        insert_at = m.end()
        text = text[:insert_at] + "\n" + BANNER + text[insert_at:]
    return text

def replace_fda_disclaimer(text: str) -> str:
    if "<!-- FDA Disclaimer -->" in text:
        return re.sub(r"<!-- FDA Disclaimer -->\s*<section[\s\S]*?</section>", DISCLAIMER, text, count=1)
    return text.replace("</footer>", DISCLAIMER + "\n</footer>", 1) if "</footer>" in text else text

def neutralize_product_page(text: str) -> str:
    # Remove cross-sell/product pairings entirely.
    text = re.sub(r"\s*<!-- Related Catalog Items[\s\S]*?(?=<!-- Safety Profile|<!-- FDA Disclaimer|<!-- Compliance Banner|<footer)", "\n", text, count=1)
    # Remove benefit/mechanism framing and replace with documentation-first framing.
    text = text.replace("Mechanism of Action", "Research Record")
    text = text.replace("Documented Research Observations", "Documentation Notes")
    text = text.replace("Research Applications", "Research Documentation Scope")
    text = text.replace("Safety Profile + Molecular Data + References", "Documentation + Material Data")
    text = text.replace("Compound Characteristics", "Material Characteristics")
    text = text.replace("Molecular Profile", "Material Profile")
    text = text.replace("Key References", "Public Literature Links")
    text = text.replace("Related Catalog Items", "")
    text = re.sub(
        r"<h3 class=\"text-micro font-black text-primary uppercase tracking-\[0\.2em\] mb-4\">Research Documentation Scope</h3>\s*<p[^>]*>.*?</p>",
        '<h3 class="text-micro font-black text-primary uppercase tracking-[0.2em] mb-4">Research Documentation Scope</h3>\n<p class="text-on-surface-variant leading-relaxed font-light">Catalog information is limited to analytical identity, batch documentation status, purity documentation, and published laboratory-reference context. No human, animal, medical, diagnostic, therapeutic, veterinary, dosing, preparation, or outcome guidance is provided.</p>',
        text,
        flags=re.S,
    )
    text = re.sub(
        r"<h3 class=\"text-micro font-black text-primary uppercase tracking-\[0\.2em\] mb-4\">Research Record</h3>\s*<p[^>]*>.*?</p>",
        '<h3 class="text-micro font-black text-primary uppercase tracking-[0.2em] mb-4">Research Record</h3>\n<p class="text-on-surface-variant leading-relaxed font-light">This catalog page identifies a laboratory research material and summarizes documentation available for independent review. The page does not establish intended use for humans or animals and does not provide health, treatment, preparation, administration, or outcome guidance.</p>',
        text,
        flags=re.S,
    )
    text = re.sub(
        r"<h3 class=\"text-micro font-black text-primary uppercase tracking-\[0\.2em\] mb-4\">Documentation Notes</h3>\s*<ul[\s\S]*?</ul>",
        '<h3 class="text-micro font-black text-primary uppercase tracking-[0.2em] mb-4">Documentation Notes</h3>\n<ul class="space-y-4 text-on-surface-variant font-light">\n<li class="flex gap-4"><span class="material-symbols-outlined text-primary text-sm">check_circle</span><span>Batch documentation and COA status are provided for independent research-material review.</span></li>\n<li class="flex gap-4"><span class="material-symbols-outlined text-primary text-sm">check_circle</span><span>Catalog information is limited to identity, form, quantity, purity documentation, and reference-material handling boundaries.</span></li>\n<li class="flex gap-4"><span class="material-symbols-outlined text-primary text-sm">check_circle</span><span>No claims are made regarding safety, efficacy, suitability, or health-related purpose.</span></li>\n</ul>',
        text,
        flags=re.S,
    )
    # Add required exact disclaimer near purchase if not present in hero body after add-to-cart.
    if RESEARCH_ONLY not in text:
        text = text.replace("<!-- Trust Row -->", f'<div class="mb-5 rounded-xl border border-black/10 bg-white p-4 text-xs text-on-surface-variant leading-relaxed"><strong class="text-on-surface">Research-use-only notice:</strong> {RESEARCH_ONLY}</div>\n<!-- Trust Row -->', 1)
    return text

for path in PUBLIC_TEXT_FILES:
    if not path.exists():
        continue
    text = path.read_text()
    original = text
    if path.suffix == ".html":
        text = normalize_repeated_compliance(text)
        text = replace_fda_disclaimer(text)
    for a, b in REPLACEMENTS + SOFTEN:
        text = text.replace(a, b)
    for a, b in PATH_REPAIRS:
        text = text.replace(a, b)
    # Repair required legal disclaimer after softening terms inside it.
    text = text.replace(RESEARCH_ONLY.replace("therapeutic", "health-related purpose").replace("supplement", "regulated consumer product"), RESEARCH_ONLY)
    text = text.replace(SHORT_RUO.replace("therapeutic", "health-related purpose"), SHORT_RUO)

    if path.name == "code.html" and path.parent.name == "products_page":
        text = text.replace('data-filter="metabolic"', 'data-filter="research-materials"')
        text = text.replace('data-category="metabolic"', 'data-category="research-materials"')
        text = text.replace('>Peptides<', '>Research Materials<')
        text = text.replace('>Analytical<', '>Analytical Reference Compounds<')
        text = text.replace('>Essentials<', '>Laboratory Materials<')
        text = text.replace('13 products', '13 catalog items')
    if path in PRODUCT_DETAIL_FILES:
        text = neutralize_product_page(text)
    if path.as_posix().endswith("checkout/code.html"):
        if CHECKOUT_NOTICE not in text:
            text = text.replace("<!-- Legal Section -->", CHECKOUT_NOTICE + "\n<!-- Legal Section -->", 1)
        text = text.replace("Continue Shopping", "Return to Catalog")
        text = text.replace("Order Summary", "Request Summary")
        text = text.replace("with every order", "when available for review")
    if path.as_posix().endswith("server.py"):
        text = text.replace('"retatrutide": {"name": "GLP-3RT", "price": 7999}', '"retatrutide": {"name": "GLP-3RT", "price": 7999}')
        text = text.replace('"gym-stack": {"name": "Reference Set RS-201 (BPC-157 + TB-500 + CJC/Ipa)", "price": 11999}', '"gym-stack": {"name": "Reference Set RS-201", "price": 11999}')
    if text != original:
        path.write_text(text)
        changed.append(path.relative_to(ROOT).as_posix())

# Rename only display text inside COA library pages; keep filenames/links stable.
for path in sorted(ROOT.glob("coa/*.html")):
    text = path.read_text()
    original = text
    for a, b in REPLACEMENTS + SOFTEN:
        text = text.replace(a, b)
    for a, b in PATH_REPAIRS:
        text = text.replace(a, b)
    text = replace_fda_disclaimer(normalize_repeated_compliance(text))
    if text != original:
        path.write_text(text)
        changed.append(path.relative_to(ROOT).as_posix())

print("changed_files=" + str(len(changed)))
for item in changed:
    print(item)
