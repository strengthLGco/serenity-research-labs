#!/usr/bin/env python3
"""Round off Serenity storefront + affiliate attribution.

Safe internal cleanup for homepage/products/product detail pages:
- aligns product grid with active sellable catalog SKUs
- removes unsupported subscription UI promises from detail pages
- softens checkout/COA/fulfillment overclaims while payment provider is manual
- fixes bacteriostatic water copied peptide science copy
- persists affiliate/referral params in frontend tracking payloads
"""
from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

SELLABLE_PRODUCTS = [
    {
        "name": "Semaglutide", "slug": "semaglutide", "category": "metabolic",
        "folder": "product_detail_semaglutide", "desc": "GLP-1 receptor agonist research compound for metabolic signaling pathway studies.",
        "strength": "10mg Lyophilized", "price": "69.99", "icon": "monitoring",
        "image": "real-vials/semaglutide-5mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "Tirzepatide", "slug": "tirzepatide", "category": "metabolic",
        "folder": "product_detail_tirzepatide", "desc": "Dual GIP/GLP-1 receptor agonist research compound for metabolic pathway research.",
        "strength": "10mg Lyophilized", "price": "79.99", "icon": "monitoring",
        "image": "real-vials/tirzepatide-5mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "Retatrutide", "slug": "retatrutide", "category": "metabolic",
        "folder": "product_detail_retatrutide", "desc": "Triple agonist targeting GLP-1, GIP, and glucagon receptors for metabolic research.",
        "strength": "5mg Lyophilized", "price": "79.99", "icon": "monitoring",
        "image": "real-vials/retatrutide-5mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "CJC/Ipamorelin", "slug": "cjc-ipa", "category": "peptides",
        "folder": "product_detail_cjcipa", "desc": "CJC-1295/Ipamorelin blend for GH secretagogue and endocrine pathway research.",
        "strength": "20mg Blend Lyophilized", "price": "54.99", "icon": "trending_up",
        "image": "real-vials/cjc-1295-ipamorelin-5mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "GHK-Cu", "slug": "ghk-cu", "category": "peptides",
        "folder": "product_detail_ghkcu", "desc": "Copper-binding tripeptide for extracellular-matrix and fibroblast research models.",
        "strength": "50mg Lyophilized", "price": "39.99", "icon": "science",
        "image": "real-vials/ghk-cu-50mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "MT-2", "slug": "mt2", "category": "peptides",
        "folder": "product_detail_mt2", "desc": "Melanocortin peptide analog for receptor-binding and pigmentation pathway research.",
        "strength": "10mg Lyophilized", "price": "34.99", "icon": "wb_sunny",
        "image": "real-vials/mt-2-10mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "NAD+", "slug": "nad-plus", "category": "peptides",
        "folder": "product_detail_nad_plus", "desc": "Nicotinamide adenine dinucleotide research compound for cellular metabolism studies.",
        "strength": "500mg Lyophilized", "price": "49.99", "icon": "bolt",
        "image": "real-vials/nad-plus-500mg.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "BPC-157/TB-500", "slug": "bpc-tb-500", "category": "peptides",
        "folder": "product_detail_bpc_tb500", "desc": "Dual-compound BPC-157 and TB-500 blend for cytoprotective and cell-migration research.",
        "strength": "Blend Lyophilized", "price": "69.99", "icon": "science",
        "image": "real-vials/bpc-157-tb-500-stack.webp?v=7", "badge": "COA Status",
    },
    {
        "name": "BPC-157", "slug": "bpc-157", "category": "peptides",
        "folder": "product_detail_bpc_157", "desc": "Pentadecapeptide research compound for cytoprotective and soft-tissue signaling literature review.",
        "strength": "5mg Lyophilized", "price": "44.99", "icon": "science",
        "image": "bpc157.webp?v=4", "badge": "Profile Live",
    },
    {
        "name": "TB-500", "slug": "tb-500", "category": "peptides",
        "folder": "product_detail_tb500", "desc": "Thymosin beta-4 fragment research compound for cell-migration and actin-binding pathway studies.",
        "strength": "5mg Lyophilized", "price": "49.99", "icon": "science",
        "image": "tb500.webp?v=4", "badge": "Profile Live",
    },
    {
        "name": "IGF-1 LR3", "slug": "igf1-lr3", "category": "peptides",
        "folder": "product_detail_igf1lr3", "desc": "Long R3 IGF-1 analog for receptor-signaling and cellular-growth pathway research.",
        "strength": "1mg Lyophilized", "price": "69.99", "icon": "biotech",
        "image": "igf1lr3.webp?v=4", "badge": "Profile Live",
    },
    {
        "name": "G-LOW", "slug": "glow", "category": "peptides",
        "folder": "product_detail_glow", "desc": "Research blend positioned for extracellular-matrix, copper-peptide, and cellular-aging literature review.",
        "strength": "Research Blend", "price": "89.99", "icon": "auto_awesome",
        "image": "real-vials/the-glow-stack.webp?v=7", "badge": "Profile Live",
    },
]

ONE_TIME_BLOCK = '''    <!-- Purchase Options -->
    <div class="mb-6">
      <label class="text-[10px] font-bold uppercase tracking-widest text-outline mb-3 block">Purchase Type</label>
      <div class="border border-primary/30 bg-primary/5 rounded-xl p-4 flex items-start gap-3">
        <span class="material-symbols-outlined text-primary mt-0.5" style="font-size:20px">check_circle</span>
        <div>
          <p class="text-sm font-bold text-on-surface">One-time purchase</p>
          <p class="text-xs text-on-surface-variant mt-1 leading-relaxed">Recurring billing stays hidden until a peptide-friendly payment processor and backend renewal logic are live-tested. No fake subscription promise on this page.</p>
        </div>
      </div>
    </div>'''

BAC_WATER_RESEARCH = '''<!-- Research Context Section -->
<section class="py-24 px-8 bg-surface-container-lowest border-y border-outline-variant/10">
  <div class="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-16">
    <div>
      <p class="text-primary font-bold tracking-widest text-xs uppercase mb-4">Research Supply Context</p>
      <h2 class="text-4xl font-bold tracking-tight text-on-surface mb-6">Sterile laboratory diluent for reconstitution workflows.</h2>
      <p class="text-on-surface-variant leading-relaxed">Bacteriostatic Water is listed as an ancillary research supply for laboratory reconstitution handling. It is not positioned as a peptide, therapeutic, diagnostic product, injection product, or clinical-use material.</p>
    </div>
    <div class="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-8">
      <div class="bg-surface-container-lowest p-8 border border-outline-variant/10 rounded-xl">
        <span class="material-symbols-outlined text-primary mb-6" style="font-size:32px">water_drop</span>
        <h3 class="text-xl font-bold text-on-surface mb-4">Composition</h3>
        <p class="text-sm text-on-surface-variant leading-relaxed">Sterile water with 0.9% benzyl alcohol preservative for qualified laboratory workflows.</p>
      </div>
      <div class="bg-surface-container-lowest p-8 border border-outline-variant/10 rounded-xl">
        <span class="material-symbols-outlined text-primary mb-6" style="font-size:32px">inventory_2</span>
        <h3 class="text-xl font-bold text-on-surface mb-4">Use Case</h3>
        <p class="text-sm text-on-surface-variant leading-relaxed">Ancillary supply for research-use-only reconstitution planning, storage, and handling documentation.</p>
      </div>
      <div class="bg-surface-container-lowest p-8 border border-outline-variant/10 rounded-xl">
        <span class="material-symbols-outlined text-primary mb-6" style="font-size:32px">gpp_maybe</span>
        <h3 class="text-xl font-bold text-on-surface mb-4">Restriction</h3>
        <p class="text-sm text-on-surface-variant leading-relaxed">Not for injection, ingestion, human consumption, animal use, clinical use, diagnostic use, or veterinary use.</p>
      </div>
      <div class="bg-surface-container-lowest p-8 border border-outline-variant/10 rounded-xl">
        <span class="material-symbols-outlined text-primary mb-6" style="font-size:32px">fact_check</span>
        <h3 class="text-xl font-bold text-on-surface mb-4">Documentation</h3>
        <p class="text-sm text-on-surface-variant leading-relaxed">Keep supply documentation, lot information, and internal handling notes with the associated research order records.</p>
      </div>
    </div>
  </div>
</section>'''


def product_card(p: dict) -> str:
    href = f"../{p['folder']}/code.html"
    img_class = "w-full h-full object-contain product-img p-4" if "real-vials" in p["image"] else "w-full h-full object-cover product-img"
    return f'''        <!-- {p['name']} -->
        <div class="group fade-up" data-category="{p['category']}">
          <a href="{href}" class="block aspect-square bg-light rounded-2xl overflow-hidden mb-5 hover-lift">
            <img alt="{p['name']} research compound vial" class="{img_class}" src="../images/products/{p['image']}" loading="lazy"/>
          </a>
          <div class="px-1">
            <div class="flex items-start justify-between mb-1.5">
              <a href="{href}"><h3 class="text-lg font-bold text-heading track-tight">{p['name']}</h3></a>
              <span class="text-[9px] uppercase tracking-[0.1em] text-brand font-bold bg-brand/8 px-2 py-1 rounded-full whitespace-nowrap mt-0.5">{p['badge']}</span>
            </div>
            <p class="text-body text-[13px] leading-relaxed mb-4 line-clamp-2">{p['desc']}</p>
            <div class="flex items-center justify-between gap-3">
              <span class="text-lg font-semibold text-heading">${p['price']}</span>
              <div class="flex items-center gap-2">
                <a href="{href}" class="text-brand text-xs font-semibold hover:text-brand-dark transition-colors">Details</a>
                <button data-add-to-cart data-product-id="{p['slug']}" data-product-name="{p['name']}" data-product-desc="{p['strength']}" data-product-price="{p['price']}" data-product-icon="{p['icon']}" class="bg-heading text-white text-[10px] font-bold uppercase tracking-widest px-4 py-2 rounded-full hover:bg-brand active:scale-[0.97] transition-all">Add</button>
              </div>
            </div>
          </div>
        </div>'''


def rewrite_products_page() -> None:
    path = ROOT / "products_page" / "code.html"
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        "Every compound third-party tested via HPLC &amp; Mass Spectrometry. Certificate of Analysis included with every order.",
        "Premium research-use catalog with clear pricing, product profiles, and a COA library that shows current documentation status without overpromising pending batch documents.",
    )
    text = re.sub(r">\d+ products</span>", f">{len(SELLABLE_PRODUCTS) + 1} products</span>", text)
    cards = "\n\n".join(product_card(p) for p in SELLABLE_PRODUCTS)
    pattern = re.compile(
        r'(<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-6 gap-y-14">\n)(.*?)(\n\s*</div>\n\s*</div>\n\s*</section>\n\n\s*<!-- ======================================================================\n\s*SECTION 4: BAC WATER)',
        re.S,
    )
    text, count = pattern.subn(r"\1\n" + cards + r"\3", text, count=1)
    if count != 1:
        raise RuntimeError("Could not replace products grid")
    text = text.replace("<p class=\"text-[10px] uppercase tracking-[0.25em] font-semibold mb-6\" style=\"color:#4da3ff;\">Save 18–20%</p>",
                        "<p class=\"text-[10px] uppercase tracking-[0.25em] font-semibold mb-6\" style=\"color:#4da3ff;\">Research Sets</p>")
    text = text.replace("Curated compound combinations based on the most common research protocols. Purpose-built, discounted, ready to go.",
                        "Curated compound combinations for researchers who want a simpler ordering path. Final discounts and availability stay tied to live catalog review.")
    text = text.replace("<p class=\"text-sm font-semibold text-heading mb-1\">99%+ Purity</p>\n          <p class=\"text-muted text-xs\">HPLC verified</p>",
                        "<p class=\"text-sm font-semibold text-heading mb-1\">Batch Standards</p>\n          <p class=\"text-muted text-xs\">COA status visible</p>")
    text = text.replace("<p class=\"text-sm font-semibold text-heading mb-1\">COA Included</p>\n          <p class=\"text-muted text-xs\">Every order</p>",
                        "<p class=\"text-sm font-semibold text-heading mb-1\">COA Library</p>\n          <p class=\"text-muted text-xs\">Status posted</p>")
    text = text.replace("<p class=\"text-sm font-semibold text-heading mb-1\">Secure Checkout</p>\n          <p class=\"text-muted text-xs\">Stripe encrypted</p>",
                        "<p class=\"text-sm font-semibold text-heading mb-1\">Order Review</p>\n          <p class=\"text-muted text-xs\">Manual payment follow-up</p>")
    text = text.replace("Required for reconstitution of all lyophilized peptide preparations. Sterile filtered with 0.9% benzyl alcohol preservative.",
                        "Ancillary laboratory supply for research-use-only reconstitution workflows. Sterile water with 0.9% benzyl alcohol preservative; not for injection, clinical use, or animal use.")
    path.write_text(text, encoding="utf-8")


def clean_detail_pages() -> None:
    detail_paths = sorted(ROOT.glob("product_detail_*/code.html"))
    purchase_pattern = re.compile(r"    <!-- Purchase Options -->\n    <div class=\"mb-6\">.*?\n    </div>\n    <!-- Price -->", re.S)
    research_pattern = re.compile(r"<!-- Research Context Section -->\n<section class=\"py-24 px-8 bg-surface-container-lowest border-y border-outline-variant/10\">.*?</section>", re.S)
    for path in detail_paths:
        text = path.read_text(encoding="utf-8")
        text = purchase_pattern.sub(ONE_TIME_BLOCK + "\n    <!-- Price -->", text, count=1)
        # Align trust row with manual payment + COA status reality.
        text = re.sub(r"<span class=\"text-xs font-medium\">COA included with every order</span>",
                      '<span class="text-xs font-medium">COA library/status available for review</span>', text)
        text = re.sub(r"<span class=\"text-xs font-medium\">Secure checkout &middot; 256-bit SSL</span>",
                      '<span class="text-xs font-medium">Secure order intent capture; manual payment follow-up</span>', text)
        text = text.replace("Every order same-day processing", "Careful order review before fulfillment")
        text = text.replace("Fast fulfillment", "Clear fulfillment communication")
        text = text.replace("animal model studies only", "lawful in vitro laboratory research only")
        text = text.replace("animal model studies", "controlled laboratory literature")
        text = text.replace("animal model systems", "controlled laboratory systems")
        text = text.replace("laboratory and animal model systems", "lawful in vitro laboratory systems")
        text = text.replace("laboratory experimentation, or other lawful non-clinical purposes", "lawful in vitro laboratory experimentation only")
        if path.parent.name == "product_detail_bacwater":
            text = text.replace("99%+ Purity", "Sterile Diluent")
            text = text.replace("Research Grade", "Research Supply")
            text = research_pattern.sub(BAC_WATER_RESEARCH, text, count=1)
        path.write_text(text, encoding="utf-8")


def soften_homepage() -> None:
    path = ROOT / "homepage" / "code.html"
    text = path.read_text(encoding="utf-8")
    text = text.replace("fast US fulfillment", "clear fulfillment communication")
    text = text.replace("US-based testing documentation", "batch documentation pathway")
    text = text.replace("US supplied &amp; fulfilled", "US-based storefront")
    text = text.replace("Clear docs, fast shipping", "Clear docs, careful review")
    text = text.replace("discreet packaging", "protective packaging")
    path.write_text(text, encoding="utf-8")


def add_affiliate_attribution_to_js() -> None:
    helper = '''  const AFFILIATE_ATTRIBUTION_KEY = "serenity_affiliate_attribution";

  function getStoredAffiliateAttribution() {
    try { return JSON.parse(localStorage.getItem(AFFILIATE_ATTRIBUTION_KEY) || "{}"); } catch (_) { return {}; }
  }

  function storeAffiliateAttribution(values) {
    if (!values.affiliateCode && !values.affiliateSource) return values;
    try { localStorage.setItem(AFFILIATE_ATTRIBUTION_KEY, JSON.stringify(values)); } catch (_) {}
    return values;
  }

  function getAffiliateAttributionPayload() {
    const stored = getStoredAffiliateAttribution();
    const values = {
      affiliateCode: getQueryParam("affiliate_code") || getQueryParam("aff") || getQueryParam("ref") || stored.affiliateCode || "",
      affiliateSource: getQueryParam("affiliate_source") || getQueryParam("partner") || stored.affiliateSource || "",
    };
    return storeAffiliateAttribution(values);
  }
'''
    for rel in ["js/lead-capture.js", "js/preorder-interest.js"]:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        if "getAffiliateAttributionPayload" not in text:
            text = text.replace("  function getAttributionPayload() {", helper + "\n  function getAttributionPayload() {")
            text = text.replace("      utmTerm: getQueryParam(\"utm_term\"),\n", "      utmTerm: getQueryParam(\"utm_term\"),\n      ...getAffiliateAttributionPayload(),\n")
            path.write_text(text, encoding="utf-8")

    path = ROOT / "js/cart.js"
    text = path.read_text(encoding="utf-8")
    if "AFFILIATE_ATTRIBUTION_KEY" not in text:
        text = text.replace('  const NAME_KEY = "serenity_lead_name";\n', '  const NAME_KEY = "serenity_lead_name";\n  const AFFILIATE_ATTRIBUTION_KEY = "serenity_affiliate_attribution";\n')
        text = text.replace('  function getContact() {\n', '''  function getStoredAffiliateAttribution() {
    try { return JSON.parse(localStorage.getItem(AFFILIATE_ATTRIBUTION_KEY) || "{}"); } catch (_) { return {}; }
  }

  function storeAffiliateAttribution(values) {
    if (!values.affiliateCode && !values.affiliateSource) return values;
    try { localStorage.setItem(AFFILIATE_ATTRIBUTION_KEY, JSON.stringify(values)); } catch (_) {}
    return values;
  }

  function getAffiliateAttributionPayload() {
    const stored = getStoredAffiliateAttribution();
    const values = {
      affiliateCode: getQueryParam("affiliate_code") || getQueryParam("aff") || getQueryParam("ref") || stored.affiliateCode || "",
      affiliateSource: getQueryParam("affiliate_source") || getQueryParam("partner") || stored.affiliateSource || "",
    };
    return storeAffiliateAttribution(values);
  }

  function getContact() {
''')
        text = text.replace('      utmTerm: getQueryParam("utm_term"),\n', '      utmTerm: getQueryParam("utm_term"),\n      ...getAffiliateAttributionPayload(),\n')
        path.write_text(text, encoding="utf-8")


def main() -> None:
    rewrite_products_page()
    clean_detail_pages()
    soften_homepage()
    add_affiliate_attribution_to_js()
    print("Rounded off storefront product grid, detail-page claims, homepage copy, bac-water copy, and affiliate attribution persistence.")


if __name__ == "__main__":
    main()
