#!/usr/bin/env python3
"""Apply Joshua's 2026-06-10 compliance-copy package to static Serenity HTML.

Scope: local repo copy only. Does not deploy or publish.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HTML_FILES = [p for p in ROOT.rglob('*.html') if '.git' not in p.parts]

# Order matters: longer product names first.
PRODUCT_REPLACEMENTS = [
    ('BPC-157/TB-500', 'Catalog Item RC-203'),
    ('BPC-157 / TB-500', 'Catalog Item RC-203'),
    ('CJC-1295/Ipamorelin', 'Catalog Item RC-104'),
    ('CJC/Ipamorelin', 'Catalog Item RC-104'),
    ('Bacteriostatic Water', 'Catalog Item RC-108'),
    ('Semaglutide', 'Catalog Item RC-101'),
    ('Tirzepatide', 'Catalog Item RC-102'),
    ('Retatrutide', 'Catalog Item RC-103'),
    ('GHK-Cu', 'Catalog Item RC-105'),
    ('NAD+', 'Catalog Item RC-106'),
    ('MT-2', 'Catalog Item RC-107'),
    ('BPC-157', 'Catalog Item RC-201'),
    ('TB-500', 'Catalog Item RC-202'),
    ('G-LOW', 'Catalog Item RC-301'),
    ('IGF-1 LR3', 'Catalog Item RC-302'),
]

COPY_REPLACEMENTS = [
    ('Premium research peptides<br class="hidden md:block"/> without the sketchy-storefront feel.',
     'Research Materials for Qualified Laboratory Use'),
    ('A cleaner catalog for <em>in vitro</em> research compounds: visible pricing, batch documentation routes, fast support, backup checkout handling, and strict research-use guardrails before anyone reaches payment.',
     'Cataloged reference materials supplied with documentation for independent research settings. Not for human consumption, clinical use, diagnostic use, veterinary use, or therapeutic use.'),
    ('Shop Research Catalog', 'View Research Catalog'),
    ('Shop More', 'View Catalog'),
    ('Shop</a>', 'Catalog</a>'),
    ('>Shop<', '>Catalog<'),
    ('All Products', 'All Catalog Items'),
    ('13 products', '13 catalog items'),
    ('Product pages now route by catalog, price, vial format, and research category.',
     'Catalog pages now route by internal item code, catalog amount, documentation status, and research category.'),
    ('Find the right research category in 30 seconds.', 'Review the research catalog by category.'),
    ('Not every visitor knows which product page to open first. Route by research category, review documentation, then choose the compound page that matches the study model.',
     'Browse by neutral research category, review documentation, then open the catalog item record that matches the independent study model.'),
    ('Metabolic pathway compounds', 'Metabolic-pathway catalog items'),
    ('metabolic pathway compounds', 'metabolic-pathway catalog items'),
    ('Build the order after proof review.', 'Review documentation before order request.'),
    ('Start with documentation, choose the compound page, then checkout only after the research-use terms are clear.',
     'Start with documentation, choose the catalog item record, then submit an order request only after the research-use terms are clear.'),
    ('Select the research SKU', 'Select the catalog item'),
    ('Before You Add To Cart', 'Before You Submit An Order Request'),
    ('Add to Cart', 'Add to Research Cart'),
    ('Add</button>', 'Add</button>'),
    ('Purchase Type', 'Order Request Type'),
    ('One-time purchase', 'One-time order request'),
    ('Recurring billing stays hidden until a peptide-friendly payment processor and backend renewal logic are live-tested. No fake subscription promise on this page.',
     'Recurring orders are not offered on this page. Each request is reviewed under the current research-use terms.'),
    ('Researchers commonly pair this product with other currently stocked Serenity compounds.',
     'Catalog reviewers often compare this record with other currently stocked Serenity materials.'),
    ('Researchers commonly pair', 'Catalog reviewers often compare'),
    ('Frequently Paired Together', 'Related Catalog Items'),
    ('clinical-grade cost efficiency', 'documentation-forward cost efficiency'),
    ('clinical transparency', 'documentation transparency'),
    ('specific investigative protocols', 'specific independent research categories'),
    ('Data from peer-reviewed research literature. Research findings depend on protocol and model. For research purposes only.',
     'Documentation is provided for independent review. Research findings depend on study model. For research purposes only.'),
    ('No dosing, treatment, human-use, animal-use, or clinical claims are made on this product page.',
     'No dosing instructions, human-use directions, animal-use directions, or outcome claims are made on this catalog page.'),
    ('No human-use claims, dosing language, treatment language, or clinical promises.',
     'No human-use directions, dosing instructions, animal-use directions, or outcome promises.'),
    ('Commercial copy stays aggressive without crossing into treatment, dosing, or human-use claims.',
     'Commercial copy stays documentation-first without crossing into use directions or outcome claims.'),
    ('Image, price, quantity, add-to-cart, and COA link stay in the top decision path.',
     'Image, catalog amount, quantity, research-cart action, and COA link stay in the top review path.'),
    ('Product pages are provided', 'Catalog item pages are provided'),
    ('Product Image', 'Catalog Item Image'),
    ('product vial', 'catalog item vial'),
    ('Product', 'Catalog Item'),
    ('Vial Format', 'Catalog Quantity'),
    ('Format', 'Catalog Format'),
    ('Strength', 'Catalog Quantity'),
    ('Dose', 'Catalog Amount'),
    ('Benefits', 'Item Notes'),
    ('Results', 'Batch Information'),
]

REGEX_REPLACEMENTS = [
    (re.compile(r'\bhow to use\b', re.I), 'Documentation'),
    (re.compile(r'\bprotocols?\b', re.I), 'documentation'),
    # Do not rewrite 'stack' inside filenames such as glow-stack.html or image paths.
    (re.compile(r'(?<![-_/])\bstacks?\b(?![-_.])', re.I), 'catalog groups'),
    (re.compile(r'\bclinical use\b', re.I), 'clinical use'),  # leave restriction language unchanged
]

changed = []
for path in HTML_FILES:
    text = path.read_text()
    original = text
    for old, new in PRODUCT_REPLACEMENTS:
        text = text.replace(old, new)
    for old, new in COPY_REPLACEMENTS:
        text = text.replace(old, new)
    for pattern, repl in REGEX_REPLACEMENTS:
        text = pattern.sub(repl, text)
    # Fix double replacements caused by Product -> Catalog Item after RC labels.
    text = text.replace('Catalog Item pages', 'Catalog item pages')
    text = text.replace('Catalog Item imagery', 'Catalog item imagery')
    text = text.replace('Catalog Item Image', 'Catalog Item Image')
    if text != original:
        path.write_text(text)
        changed.append(str(path.relative_to(ROOT)))

print('\n'.join(changed))
print(f'changed_files={len(changed)}')
