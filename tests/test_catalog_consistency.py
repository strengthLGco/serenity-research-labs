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
    ROOT / "product_detail_glow" / "code.html",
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
    "glow",
    "glow-stack",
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
    "glow",
    "igf1-lr3",
    "mt2",
    "nad-plus",
    "retatrutide",
    "semaglutide",
    "tb-500",
    "tirzepatide",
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
        if "Open current COA document" not in html and page.name != "index.html":
            assert "Awaiting supplier/lab-issued COA" in html or "No supplier/lab-issued document" in html

    index_html = (ROOT / "coa" / "index.html").read_text(encoding="utf-8")
    assert "Awaiting supplier/lab-issued COA" in index_html
    assert "Document link available" in index_html
