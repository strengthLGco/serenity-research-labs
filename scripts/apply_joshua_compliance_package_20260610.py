#!/usr/bin/env python3
"""Apply Joshua's 2026-06-10 compliance copy package to local Serenity static site.

Scope: local repo only. This script does not commit, push, deploy, or publish.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

FOOTER_DISCLAIMER = (
    "Products listed on this website are research materials only. They are not intended for human consumption, "
    "injection, ingestion, topical use, clinical use, diagnostic use, therapeutic use, veterinary use, food use, "
    "supplement use, cosmetic use, or household use. Statements on this site have not been evaluated by the Food "
    "and Drug Administration. Nothing on this site is medical advice."
)

AGE_GATE = '''<!-- Age Verification Modal -->
<div id="age-gate" class="fixed inset-0 z-[100] flex items-center justify-center" style="background:rgba(0,0,0,0.92);">
  <div class="bg-white rounded-3xl p-10 sm:p-12 max-w-md w-full mx-6 text-center" style="box-shadow: 0 24px 80px rgba(0,0,0,0.4);">
    <div class="mb-8">
      <span class="text-2xl font-extrabold tracking-tight block">SERENITY</span>
      <p class="text-xs uppercase tracking-[0.2em] font-bold text-blue-600 mt-1">Research Labs</p>
    </div>
    <h2 class="text-xl font-bold tracking-tight mb-2">21+ Access Required</h2>
    <p class="text-gray-500 text-sm mb-8 leading-relaxed">This website contains research-material catalog information intended only for adults 21 years of age or older. By entering, you confirm that you are at least 21 and understand that products listed here are not for human or animal use.</p>
    <div class="flex flex-col sm:flex-row gap-3 justify-center">
      <button onclick="verifyAge()" class="flex-1 bg-black text-white py-4 rounded-xl font-bold text-base hover:bg-gray-900 transition-colors">I am 21 or older</button>
      <a href="https://www.google.com/" class="flex-1 border border-gray-200 text-gray-700 py-4 rounded-xl font-bold text-base hover:bg-gray-50 transition-colors">Exit</a>
    </div>
  </div>
</div>
<script>
function verifyAge() {
  var AGE_STORAGE_KEY = 'serenity_age_verified';
  function saveAgeProof(){ try { localStorage.setItem(AGE_STORAGE_KEY, 'true'); } catch(e) {} }
  saveAgeProof();
  var gate = document.getElementById('age-gate');
  if (gate) gate.style.display = 'none';
  document.body.style.overflow = '';
  fetch('/api/verify-age', { method: 'POST', credentials: 'same-origin' });
  window.dispatchEvent(new CustomEvent('serenity:age-verified'));
}
(function initInlineAgeGate() {
  var AGE_STORAGE_KEY = 'serenity_age_verified';
  var gate = document.getElementById('age-gate');
  function hasAgeProof(){ try { return localStorage.getItem(AGE_STORAGE_KEY) === 'true'; } catch(e) { return false; } }
  function hideGate(){ if (gate) gate.style.display = 'none'; document.body.style.overflow = ''; }
  function showGate(){ if (gate) gate.style.display = 'flex'; document.body.style.overflow = 'hidden'; }
  if (hasAgeProof()) { hideGate(); return; }
  fetch('/api/age-status', { credentials: 'same-origin' })
    .then(function(r) { return r.json(); })
    .then(function(d) {
      if (d.verified) {
        try { localStorage.setItem(AGE_STORAGE_KEY, 'true'); } catch(e) {}
        hideGate();
      } else {
        showGate();
      }
    })
    .catch(function() { if (!hasAgeProof()) showGate(); });
})();
</script>'''

COMPLIANCE_BANNER_REPLACEMENT = '''<!-- Compliance Banner -->
<div class="bg-sr-dark text-white text-center py-2.5 text-[11px] font-medium tracking-[0.15em] uppercase w-full relative overflow-hidden">
  <div class="promo-shimmer absolute inset-0"></div>
  <span class="relative z-10 opacity-90">Research Use Only · 21+ Access · Not for Human or Animal Use</span>
</div>
<section class="bg-white border-b border-black/5 px-6 py-5">
  <div class="max-w-5xl mx-auto text-center">
    <p class="text-[10px] uppercase tracking-[0.2em] font-extrabold text-sr-text-primary mb-2">Research Use Only</p>
    <p class="text-xs sm:text-sm text-sr-text-secondary leading-relaxed max-w-4xl mx-auto">Products on this website are offered only for qualified research use. They are not offered for human consumption, clinical use, diagnostic use, therapeutic use, veterinary use, food use, supplement use, cosmetic use, or household use. Purchasers are responsible for understanding and following all applicable laws, institutional rules, and safety requirements before ordering.</p>
  </div>
</section>'''

# Alternate banner classes exist across generated pages; normalize to neutral classes that render on all pages.
COMPLIANCE_BANNER_FALLBACK = '''<!-- Compliance Banner -->
<div class="bg-black text-white text-center py-2.5 text-[11px] font-medium tracking-[0.15em] uppercase w-full relative overflow-hidden">
  <span class="relative z-10 opacity-90">Research Use Only · 21+ Access · Not for Human or Animal Use</span>
</div>
<section class="bg-white border-b border-black/5 px-6 py-5">
  <div class="max-w-5xl mx-auto text-center">
    <p class="text-[10px] uppercase tracking-[0.2em] font-extrabold text-black mb-2">Research Use Only</p>
    <p class="text-xs sm:text-sm text-gray-600 leading-relaxed max-w-4xl mx-auto">Products on this website are offered only for qualified research use. They are not offered for human consumption, clinical use, diagnostic use, therapeutic use, veterinary use, food use, supplement use, cosmetic use, or household use. Purchasers are responsible for understanding and following all applicable laws, institutional rules, and safety requirements before ordering.</p>
  </div>
</section>'''

FAQ_SECTION = '''<!-- FAQ Section (Accordion) -->
<section class="space-y-0">
<div class="faq-item border-b border-outline-variant/20">
<button class="faq-toggle w-full py-10 flex justify-between items-center text-left focus:outline-none">
<span class="text-xl md:text-2xl font-medium tracking-tight text-on-surface hover:text-primary transition-colors">Are these products for human use?</span>
<span class="faq-icon material-symbols-outlined text-outline transition-transform" data-icon="add">add</span>
</button>
<div class="faq-answer overflow-hidden max-h-0 transition-all duration-500 ease-in-out">
<p class="pb-10 text-on-surface-variant leading-relaxed font-body">No. Products listed on this site are not for human consumption, injection, ingestion, topical use, clinical use, therapeutic use, diagnostic use, veterinary use, or personal use.</p>
</div>
</div>
<div class="faq-item border-b border-outline-variant/20">
<button class="faq-toggle w-full py-10 flex justify-between items-center text-left focus:outline-none">
<span class="text-xl md:text-2xl font-medium tracking-tight text-on-surface hover:text-primary transition-colors">Do you provide dosing, protocols, or usage instructions?</span>
<span class="faq-icon material-symbols-outlined text-outline transition-transform" data-icon="add">add</span>
</button>
<div class="faq-answer overflow-hidden max-h-0 transition-all duration-500 ease-in-out">
<p class="pb-10 text-on-surface-variant leading-relaxed font-body">No. We do not provide dosing, protocols, cycle guidance, injection guidance, reconstitution guidance, or personal-use instructions.</p>
</div>
</div>
<div class="faq-item border-b border-outline-variant/20">
<button class="faq-toggle w-full py-10 flex justify-between items-center text-left focus:outline-none">
<span class="text-xl md:text-2xl font-medium tracking-tight text-on-surface hover:text-primary transition-colors">Are these products FDA approved?</span>
<span class="faq-icon material-symbols-outlined text-outline transition-transform" data-icon="add">add</span>
</button>
<div class="faq-answer overflow-hidden max-h-0 transition-all duration-500 ease-in-out">
<p class="pb-10 text-on-surface-variant leading-relaxed font-body">No. Products listed on this site are not represented as FDA-approved drugs, foods, dietary supplements, cosmetics, or medical products.</p>
</div>
</div>
<div class="faq-item border-b border-outline-variant/20">
<button class="faq-toggle w-full py-10 flex justify-between items-center text-left focus:outline-none">
<span class="text-xl md:text-2xl font-medium tracking-tight text-on-surface hover:text-primary transition-colors">Can I compare these items to brand-name drugs?</span>
<span class="faq-icon material-symbols-outlined text-outline transition-transform" data-icon="add">add</span>
</button>
<div class="faq-answer overflow-hidden max-h-0 transition-all duration-500 ease-in-out">
<p class="pb-10 text-on-surface-variant leading-relaxed font-body">No. This site does not market catalog items as alternatives to, substitutes for, or equivalents of brand-name or FDA-approved drugs.</p>
</div>
</div>
<div class="faq-item border-b border-outline-variant/20">
<button class="faq-toggle w-full py-10 flex justify-between items-center text-left focus:outline-none">
<span class="text-xl md:text-2xl font-medium tracking-tight text-on-surface hover:text-primary transition-colors">Who can purchase?</span>
<span class="faq-icon material-symbols-outlined text-outline transition-transform" data-icon="add">add</span>
</button>
<div class="faq-answer overflow-hidden max-h-0 transition-all duration-500 ease-in-out">
<p class="pb-10 text-on-surface-variant leading-relaxed font-body">Purchasers must be adults 21 or older and must confirm that products are being purchased only for qualified research use.</p>
</div>
</div>
<div class="faq-item border-b border-outline-variant/20">
<button class="faq-toggle w-full py-10 flex justify-between items-center text-left focus:outline-none">
<span class="text-xl md:text-2xl font-medium tracking-tight text-on-surface hover:text-primary transition-colors">Do you accept testimonials?</span>
<span class="faq-icon material-symbols-outlined text-outline transition-transform" data-icon="add">add</span>
</button>
<div class="faq-answer overflow-hidden max-h-0 transition-all duration-500 ease-in-out">
<p class="pb-10 text-on-surface-variant leading-relaxed font-body">No. We do not publish testimonials that describe physical, medical, therapeutic, weight loss, bodybuilding, or personal-use outcomes.</p>
</div>
</div>
</section>'''

RISKY_REPLACEMENTS = {
    "Weight loss peptide": "Catalog Item RC-###",
    "Fat loss support": "Research material for qualified laboratory use.",
    "Muscle growth peptide": "Cataloged research compound.",
    "Healing peptide": "Research material supplied with batch documentation.",
    "Recovery support": "Item documentation available upon request.",
    "Anti-aging": "",
    "Improves metabolism": "",
    "Boosts hormones": "",
    "FDA-approved injectable": "",
    "Similar to Ozempic/Wegovy/Mounjaro": "",
    "Helps manage blood sugar": "",
    "Reduces appetite": "",
    "Use once weekly": "",
}

DOC = '''# Serenity Compliance Risky Phrase Table — 2026-06-10

| Risky Original Phrase | Why It Is Risky | Safer Replacement |
|---|---|---|
| Weight loss peptide | Implies a body outcome and drug-like intended use. | Catalog Item RC-### |
| Fat loss support | Implies weight-management benefit. | Research material for qualified laboratory use. |
| Muscle growth peptide | Implies bodybuilding and structure/function effect. | Cataloged research compound. |
| Healing peptide | Implies treatment, recovery, or mitigation. | Research material supplied with batch documentation. |
| Recovery support | Implies physical/therapeutic benefit. | Item documentation available upon request. |
| Anti-aging | Implies health/cosmetic outcome. | Remove. |
| Improves metabolism | Implies body-function effect. | Remove. |
| Boosts hormones | Implies endocrine/body-function effect. | Remove. |
| FDA-approved injectable | References drug approval and human administration. | Remove. |
| Similar to Ozempic/Wegovy/Mounjaro | Brand-name drug comparison creates high FDA/FTC risk. | Remove. |
| Helps manage blood sugar | Disease/condition treatment implication. | Remove. |
| Reduces appetite | Human physiological effect. | Remove. |
| Use once weekly | Dosage instruction. | Remove. |
'''

changed = []

html_files = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "docs" not in p.parts]
for path in html_files:
    text = path.read_text()
    original = text

    text = re.sub(
        r"<!-- Age Verification Modal -->\s*<div id=\"age-gate\".*?</script>",
        AGE_GATE,
        text,
        count=1,
        flags=re.S,
    )

    text = re.sub(
        r"<!-- Compliance Banner -->\s*<div[^>]*>.*?</div>",
        COMPLIANCE_BANNER_FALLBACK,
        text,
        count=1,
        flags=re.S,
    )

    disclaimer_section = '<!-- FDA Disclaimer -->\n<section class="bg-slate-50 py-10 px-6 border-t border-slate-100">\n<div class="max-w-3xl mx-auto text-center">\n  <p class="text-xs text-slate-500 leading-relaxed">\n    <strong class="text-slate-600">Disclaimer:</strong> ' + FOOTER_DISCLAIMER + '\n  </p>\n</div>\n</section>'
    text = re.sub(
        r"<!-- FDA Disclaimer -->\s*<section[^>]*>.*?</section>",
        disclaimer_section,
        text,
        count=1,
        flags=re.S,
    )
    text = re.sub(
        r"<!-- FDA Research Disclaimer -->\s*<section[^>]*>.*?</section>",
        disclaimer_section,
        text,
        count=1,
        flags=re.S,
    )

    # Normalize secondary product warning sections and COA-library disclaimers.
    text = re.sub(
        r"<!-- Compliance Banner -->\s*<section class=\"bg-on-surface py-6\">.*?</section>",
        '<!-- Compliance Banner -->\n<section class="bg-black py-6">\n<div class="max-w-7xl mx-auto px-8 flex flex-col md:flex-row items-center justify-center gap-4">\n  <span class="material-symbols-outlined text-white text-xl" style="font-variation-settings: \'FILL\' 1;">warning</span>\n  <p class="text-[10px] md:text-xs font-bold uppercase tracking-[0.3em] text-white text-center">Research materials only. Not for human or animal use.</p>\n</div>\n</section>',
        text,
        count=1,
        flags=re.S,
    )
    text = text.replace(
        "Serenity Research Labs products are intended for lawful in vitro research, laboratory experimentation, or analytical purposes only. Not for human consumption, clinical use, diagnostic use, or animal use. These statements have not been evaluated by the FDA. Catalog Items are not intended to diagnose, treat, cure, or prevent any disease.",
        FOOTER_DISCLAIMER,
    )
    text = text.replace(
        "This product is intended for research purposes only and is not for human consumption. These statements have not been evaluated by the FDA. This product is not intended to diagnose, treat, cure, or prevent any disease. All compounds are sold strictly as research chemicals. By purchasing, you agree that these products will be used solely for in vitro research, lawful in vitro laboratory experimentation only.",
        FOOTER_DISCLAIMER,
    )
    text = text.replace("Catalog Item RC-1052+", "GHK-Cu2+")

    # Replace compact copyright disclaimer where present.
    text = re.sub(
        r"© 2026 Serenity Research Labs\. For research use only\. Not for human consumption\.",
        "© 2026 Serenity Research Labs. Research materials only. Nothing on this site is medical advice.",
        text,
    )

    for risky, safe in RISKY_REPLACEMENTS.items():
        text = text.replace(risky, safe)

    if path.as_posix().endswith("faq_page/code.html"):
        text = re.sub(
            r"<!-- FAQ Section \(Accordion\) -->\s*<section class=\"space-y-0\">.*?</section>",
            FAQ_SECTION,
            text,
            count=1,
            flags=re.S,
        )

    if path.as_posix().endswith("checkout/code.html"):
        text = text.replace(
            "Payment collection gated until verified",
            "Ordering Notice",
        )
        text = text.replace(
            "No wallet, bank, handle, or alternate payment details are displayed on this page. If PayPal is unavailable, submit the checkout intent and Serenity will follow up privately with the safest approved invoice/payment path for this order.",
            "Online checkout is temporarily unavailable while payment verification is completed. You may submit a documentation request or order-intent form. No order is final until eligibility, payment, and compliance review are completed.",
        )
        text = text.replace(
            "I certify that I am at least <strong class=\"text-sr-text-primary\">18 years of age</strong> and meet the requirements for research chemical acquisition.",
            "I confirm that I am at least <strong class=\"text-sr-text-primary\">21 years old</strong> and that I am purchasing these items only for qualified research use. I understand these items are not intended for human or animal use.",
        )
        text = text.replace(
            "I acknowledge these products are strictly for <strong class=\"text-sr-text-primary\">laboratory research use only</strong> and are not for human consumption.",
            "Before completing this request, I confirm that all items are being purchased only for qualified research use and not for human consumption, injection, ingestion, topical use, clinical use, veterinary use, or therapeutic use.",
        )
        text = text.replace(
            '<span id="btn-text">Submit Inquiry</span>',
            '<span id="btn-text">Submit Order-Intent Request</span>',
        )
        text = text.replace(
            'document.getElementById("btn-text").textContent = "Submit Inquiry";',
            'document.getElementById("btn-text").textContent = "Submit Order-Intent Request";',
        )
        text = text.replace(
            'document.getElementById("btn-text").textContent = isLive ? "Continue to PayPal" : "Continue to PayPal Sandbox";',
            'document.getElementById("btn-text").textContent = isLive ? "Continue to PayPal" : "Continue to PayPal Sandbox";',
        )
        text = text.replace(
            "I acknowledge these products are strictly for laboratory research use only and not for human consumption.",
            "I confirm that I am at least 21 years old and that I am purchasing these items only for qualified research use. I understand these items are not intended for human or animal use.",
        )
        text = text.replace(
            "Payment collection is currently unavailable on the website. Please follow up with compliant ordering instructions once an approved payment rail is available.",
            "Online checkout is temporarily unavailable while payment verification is completed. This is an order-intent/documentation request only; no order is final until eligibility, payment, and compliance review are completed.",
        )

    if text != original:
        path.write_text(text)
        changed.append(path.relative_to(ROOT).as_posix())

risk_doc = ROOT / "docs" / "compliance-risky-phrase-table-2026-06-10.md"
risk_doc.parent.mkdir(parents=True, exist_ok=True)
if not risk_doc.exists() or risk_doc.read_text() != DOC:
    risk_doc.write_text(DOC)
    changed.append(risk_doc.relative_to(ROOT).as_posix())

print("\n".join(changed))
print(f"changed_files={len(changed)}")
