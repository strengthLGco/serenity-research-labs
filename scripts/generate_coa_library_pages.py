from __future__ import annotations

from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
COA_DIR = ROOT / "coa"

PRODUCTS = [
    {"id": "bac-water", "name": "Bacteriostatic Water", "detail": "30ml research/lab support solution", "pdf": None},
    {"id": "bpc-157", "name": "BPC-157", "detail": "5mg lyophilized research peptide", "pdf": "bpc-157-coa.pdf"},
    {"id": "bpc-tb-500", "name": "BPC-157 / TB-500", "detail": "Blend reference documentation", "pdf": "bpc-157-coa.pdf", "note": "Reference document available. Batch-specific blend COAs will be posted as supplier/lab-issued documents are received."},
    {"id": "cjc-ipa", "name": "CJC-1295 / Ipamorelin", "detail": "Blend reference documentation", "pdf": "cjc-ipamorelin-coa.pdf"},
    {"id": "ghk-cu", "name": "GHK-Cu", "detail": "50mg copper peptide complex", "pdf": "ghk-cu-coa.pdf"},
    {"id": "glow", "name": "G-LOW Research Blend", "detail": "Blend reference documentation", "pdf": "glow-stack-coa.pdf"},
    {"id": "glow-stack", "name": "G-LOW Research Blend", "detail": "Blend reference documentation", "pdf": "glow-stack-coa.pdf"},
    {"id": "gym-stack", "name": "The Gym Stack", "detail": "BPC-157 + TB-500 + CJC/Ipa research bundle", "pdf": None},
    {"id": "igf1-lr3", "name": "IGF-1 LR3", "detail": "1mg lyophilized research peptide", "pdf": "igf1-lr3-coa.pdf"},
    {"id": "mt2", "name": "Melanotan II", "detail": "10mg lyophilized research peptide", "pdf": "melanotan-ii-coa.pdf"},
    {"id": "nad-plus", "name": "NAD+", "detail": "Research reference documentation", "pdf": None},
    {"id": "retatrutide", "name": "Retatrutide", "detail": "Research peptide reference documentation", "pdf": "retatrutide-coa.pdf"},
    {"id": "semaglutide", "name": "Semaglutide", "detail": "Research peptide reference documentation", "pdf": None},
    {"id": "tb-500", "name": "TB-500", "detail": "10mg lyophilized research peptide", "pdf": "tb-500-coa.pdf"},
    {"id": "tirzepatide", "name": "Tirzepatide", "detail": "Research peptide reference documentation", "pdf": None},
]

BASE_HEAD = """<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
  <title>{title}</title>
  <script src=\"https://cdn.tailwindcss.com?plugins=forms,container-queries\"></script>
  <link rel=\"preconnect\" href=\"https://fonts.googleapis.com\" />
  <link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin />
  <link href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap\" rel=\"stylesheet\" />
  <link href=\"https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap\" rel=\"stylesheet\" />
  <link href=\"../css/serenity.css\" rel=\"stylesheet\" />
  <style>
    body {{ font-family: Inter, sans-serif; background:#f8fbff; color:#111827; }}
    .material-symbols-outlined {{ font-variation-settings:'FILL' 0,'wght' 400,'GRAD' 0,'opsz' 24; }}
  </style>
</head>
"""

HEADER = """<header class=\"bg-white/90 backdrop-blur border-b border-slate-200 sticky top-0 z-30\">
  <nav class=\"max-w-7xl mx-auto px-6 h-20 flex items-center justify-between\">
    <a href=\"../homepage/code.html\" class=\"font-black tracking-tight text-xl\">SERENITY <span class=\"text-[#0a84ff] text-xs uppercase tracking-[0.22em] align-middle\">Research Labs</span></a>
    <div class=\"hidden md:flex items-center gap-8 text-sm font-semibold text-slate-600\">
      <a class=\"hover:text-[#0a84ff]\" href=\"../homepage/code.html\">Home</a>
      <a class=\"hover:text-[#0a84ff]\" href=\"../products_page/code.html\">Shop</a>
      <a class=\"text-[#0a84ff]\" href=\"./index.html\">COA Library</a>
      <a class=\"hover:text-[#0a84ff]\" href=\"../faq_page/code.html\">Support</a>
    </div>
  </nav>
</header>
"""

DISCLAIMER = "Serenity Research Labs products are intended for lawful in vitro research, laboratory experimentation, or analytical purposes only. Not for human consumption, clinical use, diagnostic use, or animal use. These statements have not been evaluated by the FDA. Products are not intended to diagnose, treat, cure, or prevent any disease."

def pdf_exists(product: dict) -> bool:
    return bool(product.get("pdf")) and (COA_DIR / product["pdf"]).exists()

def status_label(product: dict) -> str:
    return "Document link available" if pdf_exists(product) else "Awaiting supplier/lab-issued COA"

def status_class(product: dict) -> str:
    return "bg-emerald-50 text-emerald-700 border-emerald-200" if pdf_exists(product) else "bg-amber-50 text-amber-800 border-amber-200"

def page_for(product: dict) -> str:
    name = escape(product["name"])
    detail = escape(product["detail"])
    status = escape(status_label(product))
    note = escape(product.get("note") or "Batch-specific supplier/lab COAs will be posted here as verified documents are received for the matching SKU/batch.")
    pdf_block = ""
    if pdf_exists(product):
        pdf = escape(product["pdf"])
        pdf_block = f"""
        <a href=\"./{pdf}\" target=\"_blank\" rel=\"noopener\" class=\"inline-flex items-center justify-center gap-2 rounded-full bg-[#0a84ff] px-6 py-3 text-sm font-black text-white hover:bg-blue-600 transition\">
          Open current COA document <span class=\"material-symbols-outlined text-base\">open_in_new</span>
        </a>
        <p class=\"text-xs text-slate-500 mt-3\">Current file on site: <code>{pdf}</code></p>
        """
    else:
        pdf_block = """
        <div class=\"rounded-2xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-900 leading-relaxed\">
          No supplier/lab-issued document is currently attached for this product. This page will be updated when the verified COA or lot record is available.
        </div>
        """
    return BASE_HEAD.format(title=f"{name} COA | Serenity Research Labs") + f"""
<body>
{HEADER}
<main>
  <section class=\"bg-slate-950 text-white\">
    <div class=\"max-w-5xl mx-auto px-6 py-16 md:py-24\">
      <a href=\"./index.html\" class=\"text-[#8fc7ff] text-xs uppercase tracking-[0.22em] font-black\">← Back to COA Library</a>
      <h1 class=\"text-4xl md:text-6xl font-black tracking-[-0.05em] leading-none mt-6\">{name}</h1>
      <p class=\"text-slate-300 text-lg mt-5 max-w-2xl\">{detail}</p>
      <div class=\"inline-flex border rounded-full px-4 py-2 text-xs font-black uppercase tracking-widest mt-8 {status_class(product)}\">{status}</div>
    </div>
  </section>
  <section class=\"max-w-5xl mx-auto px-6 py-14 grid lg:grid-cols-[1fr_0.8fr] gap-8\">
    <div class=\"bg-white border border-slate-200 rounded-3xl p-8 shadow-sm\">
      <p class=\"text-[#0a84ff] text-xs uppercase tracking-[0.2em] font-black mb-3\">Certificate of Analysis</p>
      <h2 class=\"text-3xl font-black tracking-tight mb-4\">Current document status</h2>
      <p class=\"text-slate-600 leading-relaxed mb-6\">{note}</p>
      {pdf_block}
    </div>
    <aside class=\"bg-slate-950 text-white rounded-3xl p-8\">
      <p class=\"text-xs uppercase tracking-[0.2em] font-black text-[#8fc7ff] mb-4\">Research-use limits</p>
      <p class=\"text-sm text-slate-300 leading-relaxed\">{escape(DISCLAIMER)}</p>
      <div class=\"mt-8 grid grid-cols-2 gap-3 text-center\">
        <div class=\"bg-white/5 rounded-2xl p-4\"><p class=\"text-2xl font-black\">HPLC</p><p class=\"text-[10px] uppercase tracking-widest text-slate-400\">Purity reference</p></div>
        <div class=\"bg-white/5 rounded-2xl p-4\"><p class=\"text-2xl font-black\">MS</p><p class=\"text-[10px] uppercase tracking-widest text-slate-400\">Identity reference</p></div>
      </div>
    </aside>
  </section>
</main>
<footer class=\"bg-slate-950 text-slate-400 py-10\"><div class=\"max-w-7xl mx-auto px-6 text-sm leading-relaxed\"><strong class=\"text-slate-200\">Disclaimer:</strong> {escape(DISCLAIMER)}</div></footer>
</body>
</html>
"""

def card(product: dict) -> str:
    return f"""<a class=\"group bg-white border border-slate-200 rounded-2xl p-6 hover:border-[#0a84ff]/50 hover:shadow-xl transition-all\" href=\"./{escape(product['id'])}.html\"><div class=\"flex justify-between gap-4\"><div><p class=\"font-black text-lg\">{escape(product['name'])}</p><p class=\"text-sm text-slate-500 mt-1\">{escape(product['detail'])}</p></div><span class=\"material-symbols-outlined text-[#0a84ff]\">arrow_forward</span></div><p class=\"text-xs uppercase tracking-widest text-slate-400 mt-5\">{escape(status_label(product))}</p></a>"""

def index_page() -> str:
    cards = "\n        ".join(card(product) for product in PRODUCTS)
    available = sum(1 for p in PRODUCTS if pdf_exists(p))
    total = len(PRODUCTS)
    return BASE_HEAD.format(title="Certificates of Analysis | Serenity Research Labs") + f"""
<body>
  {HEADER}
  <main>
    <section class=\"bg-slate-950 text-white\">
      <div class=\"max-w-7xl mx-auto px-6 py-20 md:py-28 grid lg:grid-cols-[1.1fr_0.9fr] gap-12 items-center\">
        <div>
          <p class=\"text-[#8fc7ff] text-xs uppercase tracking-[0.24em] font-black mb-5\">Batch Transparency</p>
          <h1 class=\"text-5xl md:text-7xl font-black tracking-[-0.06em] leading-none mb-7\">Certificates of Analysis</h1>
          <p class=\"text-slate-300 text-lg md:text-xl leading-relaxed max-w-2xl\">Use this library to review Serenity Research Labs COA document status by product. Each product opens a dedicated status page with the current document link when a file is present.</p>
          <p class=\"text-slate-400 text-sm leading-relaxed max-w-2xl mt-5\">{escape(DISCLAIMER)}</p>
        </div>
        <div class=\"bg-white/5 border border-white/10 rounded-3xl p-8\">
          <div class=\"grid grid-cols-2 gap-4\">
            <div class=\"bg-white/5 rounded-2xl p-5\"><p class=\"text-3xl font-black\">{available}</p><p class=\"text-xs uppercase tracking-widest text-slate-400 mt-1\">Pages With Docs</p></div>
            <div class=\"bg-white/5 rounded-2xl p-5\"><p class=\"text-3xl font-black\">{total}</p><p class=\"text-xs uppercase tracking-widest text-slate-400 mt-1\">SKU Pages</p></div>
            <div class=\"bg-white/5 rounded-2xl p-5\"><p class=\"text-3xl font-black\">HPLC</p><p class=\"text-xs uppercase tracking-widest text-slate-400 mt-1\">Purity Reference</p></div>
            <div class=\"bg-white/5 rounded-2xl p-5\"><p class=\"text-3xl font-black\">MS</p><p class=\"text-xs uppercase tracking-widest text-slate-400 mt-1\">Identity Reference</p></div>
          </div>
        </div>
      </div>
    </section>

    <section class=\"max-w-7xl mx-auto px-6 py-16\">
      <div class=\"flex flex-col md:flex-row md:items-end md:justify-between gap-6 mb-10\">
        <div>
          <p class=\"text-[#0a84ff] text-xs uppercase tracking-[0.2em] font-black mb-3\">Current Library</p>
          <h2 class=\"text-3xl md:text-5xl font-black tracking-tight\">Product COA pages</h2>
        </div>
        <div class=\"max-w-xl text-sm text-slate-600 leading-relaxed bg-blue-50 border border-blue-100 rounded-2xl p-5\">
          Documents marked pending will be updated with supplier/lab-issued COAs when matching SKU/batch records are available. This library does not claim verified batch records where documents are missing.
        </div>
      </div>
      <div class=\"grid md:grid-cols-2 lg:grid-cols-3 gap-5\">
        {cards}
      </div>
    </section>

    <section class=\"bg-white border-y border-slate-200\">
      <div class=\"max-w-7xl mx-auto px-6 py-14 grid md:grid-cols-3 gap-8\">
        <div><p class=\"font-black mb-2\">Batch/lot selector ready</p><p class=\"text-sm text-slate-600 leading-relaxed\">When real batch-specific documents arrive, each product page can split into individual lot cards.</p></div>
        <div><p class=\"font-black mb-2\">Compliant copy</p><p class=\"text-sm text-slate-600 leading-relaxed\">Language stays anchored to identity, purity references, documentation status, and research-use limitations.</p></div>
        <div><p class=\"font-black mb-2\">Product page proof</p><p class=\"text-sm text-slate-600 leading-relaxed\">Product detail pages route COA calls-to-action into this library instead of requiring raw PDF links.</p></div>
      </div>
    </section>
  </main>
  <footer class=\"bg-slate-950 text-slate-400 py-10\"><div class=\"max-w-7xl mx-auto px-6 text-sm leading-relaxed\"><strong class=\"text-slate-200\">Disclaimer:</strong> {escape(DISCLAIMER)}</div></footer>
</body>
</html>
"""

def main() -> None:
    COA_DIR.mkdir(exist_ok=True)
    for product in PRODUCTS:
        (COA_DIR / f"{product['id']}.html").write_text(page_for(product), encoding="utf-8")
    (COA_DIR / "index.html").write_text(index_page(), encoding="utf-8")
    print(f"Generated {len(PRODUCTS)} COA product pages plus index in {COA_DIR}")

if __name__ == "__main__":
    main()
