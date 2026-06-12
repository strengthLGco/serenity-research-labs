import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCT_DETAIL_FILES = [
    ROOT / "product_detail_bpc_157" / "code.html",
    ROOT / "product_detail_bpc_tb500" / "code.html",
    ROOT / "product_detail_tirzepatide" / "code.html",
    ROOT / "product_detail_semaglutide" / "code.html",
    ROOT / "product_detail_retatrutide" / "code.html",
    ROOT / "product_detail_cjcipa" / "code.html",
    ROOT / "product_detail_igf1lr3" / "code.html",
    ROOT / "product_detail_mt2" / "code.html",
    ROOT / "product_detail_nad_plus" / "code.html",
    ROOT / "product_detail_tb500" / "code.html",
    ROOT / "product_detail_bacwater" / "code.html",
    ROOT / "product_detail_ghkcu" / "code.html",
]

EXPECTED_PRODUCT_IDS = {
    "bac-water",
    "bpc-157",
    "bpc-tb-500",
    "cjc-ipa",
    "ghk-cu",
    "gym-stack",
    "igf1-lr3",
    "mt2",
    "nad-plus",
    "retatrutide",
    "semaglutide",
    "tb-500",
    "tirzepatide",
}

EXPECTED_COA_PAGE_IDS = EXPECTED_PRODUCT_IDS
EXPECTED_STOREFRONT_GRID_IDS = {
    "bac-water",
    "bpc-157",
    "bpc-tb-500",
    "cjc-ipa",
    "ghk-cu",
    "igf1-lr3",
    "mt2",
    "nad-plus",
    "retatrutide",
    "semaglutide",
    "tb-500",
    "tirzepatide",
}

EXPECTED_STOCKED_COA_DOCS = {
    "tirzepatide": ["tirzepatide-purity-coa.pdf", "tirzepatide-endotoxin-coa.pdf"],
    "semaglutide": ["semaglutide-purity-coa.pdf", "semaglutide-endotoxin-coa.pdf"],
    "retatrutide": ["retatrutide-purity-coa.pdf", "retatrutide-endotoxin-coa.pdf"],
    "bpc-tb-500": ["bpc-tb-500-purity-coa.pdf", "bpc-tb-500-endotoxin-coa.pdf"],
    "ghk-cu": ["ghk-cu-purity-coa.pdf", "ghk-cu-endotoxin-coa.pdf"],
    "nad-plus": ["nad-plus-purity-coa.pdf", "nad-plus-endotoxin-coa.pdf"],
    "cjc-ipa": ["cjc-ipa-purity-coa.pdf", "cjc-ipa-endotoxin-coa.pdf"],
}


def load_server_module():
    spec = importlib.util.spec_from_file_location("server", ROOT / "server.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_server_catalog_exposes_all_active_frontend_products():
    server = load_server_module()
    catalog = server.get_product_catalog()

    assert EXPECTED_PRODUCT_IDS.issubset(catalog.keys())


def test_product_detail_price_markers_match_server_catalog():
    server = load_server_module()
    catalog = server.get_product_catalog()

    for path in PRODUCT_DETAIL_FILES:
        html = path.read_text(encoding="utf-8")
        for product_id, product in catalog.items():
            marker = f'data-product-id="{product_id}"'
            if marker not in html:
                continue
            expected_price = f'{product["price"] / 100:.2f}'
            assert f'data-product-id="{product_id}"' in html
            assert f'data-product-price="{expected_price}"' in html


def test_products_page_exposes_current_sellable_grid_ids():
    html = (ROOT / "products_page" / "code.html").read_text(encoding="utf-8")
    product_ids = set(re.findall(r'data-product-id="([^"]+)"', html))

    assert EXPECTED_STOREFRONT_GRID_IDS.issubset(product_ids)


def test_products_page_referenced_images_exist():
    html = (ROOT / "products_page" / "code.html").read_text(encoding="utf-8")

    for src in re.findall(r'src="\.\./images/products/([^"?]+)', html):
        assert (ROOT / "images" / "products" / src).exists(), f"missing product image {src}"


def test_product_detail_pages_do_not_advertise_unsupported_checkout_promises():
    blocked_phrases = [
        "Every 30 days",
        "Save 20%",
        "Stripe encrypted",
        "Secure checkout &middot; 256-bit SSL",
    ]

    for path in PRODUCT_DETAIL_FILES:
        html = path.read_text(encoding="utf-8")
        for phrase in blocked_phrases:
            assert phrase not in html, f"{path} still includes unsupported promise: {phrase}"


def test_frontend_affiliate_attribution_persistence_hooks_exist():
    for relative_path in ["js/lead-capture.js", "js/preorder-interest.js", "js/cart.js"]:
        source = (ROOT / relative_path).read_text(encoding="utf-8")
        assert "serenity_affiliate_attribution" in source
        assert "affiliateCode" in source
        assert "affiliateSource" in source


def test_coa_library_has_page_for_each_catalog_product():
    index_html = (ROOT / "coa" / "index.html").read_text(encoding="utf-8")

    for product_id in EXPECTED_COA_PAGE_IDS:
        page = ROOT / "coa" / f"{product_id}.html"
        assert page.exists(), f"missing COA page for {product_id}"
        assert f'./{product_id}.html' in index_html
        page_html = page.read_text(encoding="utf-8")
        assert "Research Labs" in page_html
        assert "Not for human consumption" in page_html


def test_coa_library_pdf_links_exist_or_are_marked_pending():
    for page in (ROOT / "coa").glob("*.html"):
        html = page.read_text(encoding="utf-8")
        for pdf in re.findall(r'href="\./([^"]+\.pdf)"', html):
            assert (ROOT / "coa" / pdf).exists(), f"{page.name} links missing PDF {pdf}"
        has_document_link = "Open current COA document" in html or "Purity COA" in html or "Endotoxin COA" in html
        if not has_document_link and page.name != "index.html":
            assert "Awaiting supplier/lab-issued COA" in html or "No supplier/lab-issued document" in html

    index_html = (ROOT / "coa" / "index.html").read_text(encoding="utf-8")
    assert "Awaiting supplier/lab-issued COA" in index_html
    assert "Document link available" in index_html


def test_stocked_coa_pages_expose_matching_purity_and_endotoxin_documents():
    for slug, docs in EXPECTED_STOCKED_COA_DOCS.items():
        page = ROOT / "coa" / f"{slug}.html"
        html = page.read_text(encoding="utf-8")
        assert "Awaiting supplier/lab-issued COA" not in html
        assert "Purity COA" in html
        assert "Endotoxin COA" in html
        for doc in docs:
            assert (ROOT / "coa" / doc).exists(), f"missing stocked COA file {doc}"
            assert f'href="./{doc}"' in html, f"{page.name} does not link {doc}"


def test_stocked_coa_index_cards_are_marked_available():
    index_html = (ROOT / "coa" / "index.html").read_text(encoding="utf-8")
    for slug in EXPECTED_STOCKED_COA_DOCS:
        card = re.search(
            rf'href="\./{re.escape(slug)}\.html".*?<p class="text-xs uppercase tracking-widest text-slate-400 mt-5">(.*?)</p></a>',
            index_html,
            re.S,
        )
        assert card, f"missing index card for {slug}"
        assert card.group(1).strip() == "Document link available", f"{slug} index card not marked available"


def test_product_detail_pages_link_to_matching_coa_pages():
    detail_by_slug = {
        "tirzepatide": ROOT / "product_detail_tirzepatide" / "code.html",
        "semaglutide": ROOT / "product_detail_semaglutide" / "code.html",
        "retatrutide": ROOT / "product_detail_retatrutide" / "code.html",
        "bpc-tb-500": ROOT / "product_detail_bpc_tb500" / "code.html",
        "ghk-cu": ROOT / "product_detail_ghkcu" / "code.html",
        "nad-plus": ROOT / "product_detail_nad_plus" / "code.html",
        "cjc-ipa": ROOT / "product_detail_cjcipa" / "code.html",
    }
    for slug, path in detail_by_slug.items():
        html = path.read_text(encoding="utf-8")
        assert f'href="../coa/{slug}.html"' in html
