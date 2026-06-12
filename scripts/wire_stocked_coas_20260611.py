#!/usr/bin/env python3
from __future__ import annotations

import html
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = Path('/Users/joshlemos/Downloads/Serenity Research Labs - Purity - Endotoxin (2).zip')
COA_DIR = ROOT / 'coa'

PRODUCTS = {
    'tirzepatide': {
        'title': 'Catalog Item RC-102',
        'subtitle': 'Tirzepatide research peptide documentation',
        'zip_name': 'Tirzepatide',
        'detail': ROOT / 'product_detail_tirzepatide' / 'code.html',
    },
    'semaglutide': {
        'title': 'Catalog Item RC-101',
        'subtitle': 'Semaglutide research peptide documentation',
        'zip_name': 'Semaglutide',
        'detail': ROOT / 'product_detail_semaglutide' / 'code.html',
    },
    'retatrutide': {
        'title': 'Catalog Item RC-103',
        'subtitle': 'Retatrutide research peptide documentation',
        'zip_name': 'Retatrutide',
        'detail': ROOT / 'product_detail_retatrutide' / 'code.html',
    },
    'bpc-tb-500': {
        'title': 'Catalog Item RC-203',
        'subtitle': 'BPC-157 + TB-500 blend reference documentation',
        'zip_name': 'BPC-157 + TB-500',
        'detail': ROOT / 'product_detail_bpc_tb500' / 'code.html',
    },
    'ghk-cu': {
        'title': 'Catalog Item RC-105',
        'subtitle': 'GHK-Cu copper peptide complex documentation',
        'zip_name': 'GHK-Cu',
        'detail': ROOT / 'product_detail_ghkcu' / 'code.html',
    },
    'nad-plus': {
        'title': 'Catalog Item RC-106',
        'subtitle': 'NAD+ research reference documentation',
        'zip_name': 'NAD+',
        'detail': ROOT / 'product_detail_nad_plus' / 'code.html',
    },
    'cjc-ipa': {
        'title': 'CJC-1295 / Ipamorelin',
        'subtitle': 'Ipamorelin + CJC-1295 blend reference documentation',
        'zip_name': 'Ipamorelin + CJC-1295',
        'detail': ROOT / 'product_detail_cjcipa' / 'code.html',
    },
}


def normalize(s: str) -> str:
    return re.sub(r'\s+', ' ', s.lower()).strip()


def extract_matching_pdfs() -> None:
    if not ZIP_PATH.exists():
        raise FileNotFoundError(f'Missing ZIP: {ZIP_PATH}')
    with zipfile.ZipFile(ZIP_PATH) as zf:
        names = zf.namelist()
        for slug, meta in PRODUCTS.items():
            zip_product = normalize(meta['zip_name'])
            matched: dict[str, str] = {}
            for name in names:
                lowered = normalize(Path(name).name)
                if not lowered.endswith('.pdf'):
                    continue
                if zip_product not in lowered:
                    continue
                if 'purity' in lowered:
                    matched['purity'] = name
                elif 'endotoxin' in lowered:
                    matched['endotoxin'] = name
            missing = [kind for kind in ('purity', 'endotoxin') if kind not in matched]
            if missing:
                raise RuntimeError(f'{slug} missing {missing} in ZIP')
            for kind in ('purity', 'endotoxin'):
                source_name = matched[kind]
                target = COA_DIR / f'{slug}-{kind}-coa.pdf'
                target.write_bytes(zf.read(source_name))


def render_page(slug: str, meta: dict[str, str]) -> str:
    title = html.escape(meta['title'])
    subtitle = html.escape(meta['subtitle'])
    purity_pdf = f'{slug}-purity-coa.pdf'
    endotoxin_pdf = f'{slug}-endotoxin-coa.pdf'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} COA | Serenity Research Labs</title>
  <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet" />
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet" />
  <link href="../css/serenity.css" rel="stylesheet" />
  <style>
    body {{ font-family: Inter, sans-serif; background:#f8fbff; color:#111827; }}
    .material-symbols-outlined {{ font-variation-settings:'FILL' 0,'wght' 400,'GRAD' 0,'opsz' 24; }}
  </style>
</head>
<body>
<header class="bg-white/90 backdrop-blur border-b border-slate-200 sticky top-0 z-30">
  <nav class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
    <a href="../homepage/code.html" class="font-black tracking-tight text-xl">SERENITY <span class="text-[#0a84ff] text-xs uppercase tracking-[0.22em] align-middle">Research Labs</span></a>
    <div class="hidden md:flex items-center gap-8 text-sm font-semibold text-slate-600">
      <a class="hover:text-[#0a84ff]" href="../homepage/code.html">Home</a>
      <a class="hover:text-[#0a84ff]" href="../products_page/code.html">Catalog</a>
      <a class="text-[#0a84ff]" href="./index.html">COA Library</a>
      <a class="hover:text-[#0a84ff]" href="../faq_page/code.html">Support</a>
    </div>
  </nav>
</header>
<main>
  <section class="bg-slate-950 text-white">
    <div class="max-w-5xl mx-auto px-6 py-16 md:py-24">
      <a href="./index.html" class="text-[#8fc7ff] text-xs uppercase tracking-[0.22em] font-black">← Back to COA Library</a>
      <h1 class="text-4xl md:text-6xl font-black tracking-[-0.05em] leading-none mt-6">{title}</h1>
      <p class="text-slate-300 text-lg mt-5 max-w-2xl">{subtitle}</p>
      <div class="inline-flex border rounded-full px-4 py-2 text-xs font-black uppercase tracking-widest mt-8 bg-emerald-50 text-emerald-700 border-emerald-200">Document links available</div>
    </div>
  </section>
  <section class="max-w-5xl mx-auto px-6 py-14 grid lg:grid-cols-[1fr_0.8fr] gap-8">
    <div class="bg-white border border-slate-200 rounded-3xl p-8 shadow-sm">
      <p class="text-[#0a84ff] text-xs uppercase tracking-[0.2em] font-black mb-3">Certificate of Analysis</p>
      <h2 class="text-3xl font-black tracking-tight mb-4">Current document status</h2>
      <p class="text-slate-600 leading-relaxed mb-6">Current supplier/lab-issued documents attached for the matching stocked product. Review the purity document and endotoxin document separately.</p>
      <div class="grid sm:grid-cols-2 gap-4">
        <a href="./{purity_pdf}" target="_blank" rel="noopener" class="inline-flex items-center justify-center gap-2 rounded-2xl bg-[#0a84ff] px-5 py-4 text-sm font-black text-white hover:bg-blue-600 transition">
          Purity COA <span class="material-symbols-outlined text-base">open_in_new</span>
        </a>
        <a href="./{endotoxin_pdf}" target="_blank" rel="noopener" class="inline-flex items-center justify-center gap-2 rounded-2xl bg-slate-950 px-5 py-4 text-sm font-black text-white hover:bg-slate-800 transition">
          Endotoxin COA <span class="material-symbols-outlined text-base">open_in_new</span>
        </a>
      </div>
      <div class="mt-5 space-y-2 text-xs text-slate-500">
        <p>Current purity file on site: <code>{purity_pdf}</code></p>
        <p>Current endotoxin file on site: <code>{endotoxin_pdf}</code></p>
      </div>
    </div>
    <aside class="bg-slate-950 text-white rounded-3xl p-8">
      <p class="text-xs uppercase tracking-[0.2em] font-black text-[#8fc7ff] mb-4">Research-use limits</p>
      <p class="text-sm text-slate-300 leading-relaxed">Products listed on this website are research materials only. Not for human consumption. Not for clinical use, diagnostic use, therapeutic use, veterinary use, food use, supplement use, cosmetic use, or household use. Statements on this site have not been evaluated by the Food and Drug Administration. Nothing on this site is medical advice.</p>
      <div class="mt-8 grid grid-cols-2 gap-3 text-center">
        <div class="bg-white/5 rounded-2xl p-4"><p class="text-2xl font-black">HPLC</p><p class="text-[10px] uppercase tracking-widest text-slate-400">Purity reference</p></div>
        <div class="bg-white/5 rounded-2xl p-4"><p class="text-2xl font-black">Endotoxin</p><p class="text-[10px] uppercase tracking-widest text-slate-400">Safety screen</p></div>
      </div>
    </aside>
  </section>
</main>
<footer class="bg-slate-950 text-slate-400 py-10"><div class="max-w-7xl mx-auto px-6 text-sm leading-relaxed"><strong class="text-slate-200">Disclaimer:</strong> Products listed on this website are research materials only. Not for human consumption. Not for clinical use, diagnostic use, therapeutic use, veterinary use, food use, supplement use, cosmetic use, or household use. Statements on this site have not been evaluated by the Food and Drug Administration. Nothing on this site is medical advice.</div></footer>
</body>
</html>
'''


def update_pages() -> None:
    for slug, meta in PRODUCTS.items():
        (COA_DIR / f'{slug}.html').write_text(render_page(slug, meta), encoding='utf-8')


def update_index() -> None:
    path = COA_DIR / 'index.html'
    html_text = path.read_text(encoding='utf-8')
    html_text = html_text.replace('<p class="text-3xl font-black">10</p><p class="text-xs uppercase tracking-widest text-slate-400 mt-1">Pages With Docs</p>', '<p class="text-3xl font-black">11</p><p class="text-xs uppercase tracking-widest text-slate-400 mt-1">Pages With Docs</p>')
    for slug in PRODUCTS:
        html_text = re.sub(
            rf'(<a class="group bg-white border border-slate-200 rounded-2xl p-6 hover:border\[\#0a84ff\]/50 hover:shadow-xl transition-all" href="\./{re.escape(slug)}\.html">.*?<p class="text-xs uppercase tracking-widest text-slate-400 mt-5">)(?:Awaiting supplier/lab-issued COA|Document link available)(</p></a>)',
            rf'\1Document link available\2',
            html_text,
            flags=re.S,
        )
    path.write_text(html_text, encoding='utf-8')


def update_product_detail_links() -> None:
    for slug, meta in PRODUCTS.items():
        path = meta['detail']
        text = path.read_text(encoding='utf-8')
        text = text.replace('href="../coa/index.html"', f'href="../coa/{slug}.html"')
        path.write_text(text, encoding='utf-8')


def main() -> None:
    extract_matching_pdfs()
    update_pages()
    update_index()
    update_product_detail_links()


if __name__ == '__main__':
    main()
