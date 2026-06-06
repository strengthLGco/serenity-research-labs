from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PAGE_GLOBS = [
    "homepage/code.html",
    "products_page/code.html",
    "checkout/code.html",
    "checkout/success.html",
    "about/code.html",
    "faq_page/code.html",
    "shipping/code.html",
    "refund/code.html",
    "privacy/code.html",
    "terms/code.html",
    "pricing_stacks/code.html",
    "product_detail_*/code.html",
    "coa/*.html",
]
SKIP_STATIC_PREFIXES = ("docs/", "tests/", "scripts/", "ads/", "personal-brand/", "assets/product-image-generation/")
REQUIRED_COMPLIANCE_PATTERNS = (
    re.compile(r"research"),
    re.compile(r"not for human(?: consumption)?"),
)
UNQUALIFIED_FORBIDDEN_CLAIMS = (
    "heals ",
    "healing ",
    "cures ",
    "treats ",
    "fat loss",
    "weight loss",
    "muscle growth",
)
SAFE_CLAIM_CONTEXT = (
    "not intended",
    "not for",
    "no dosing",
    "no human-use",
    "without crossing",
    "research literature",
    "research use only",
    "not approved",
)


class AssetLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self.images: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        href = attrs.get("href")
        src = attrs.get("src")
        if tag == "a" and href:
            self.links.append(("href", href))
        if tag in {"img", "source", "script"} and src:
            self.images.append(("src", src))
        if tag == "link" and href:
            self.images.append(("href", href))


def public_pages() -> list[Path]:
    pages: list[Path] = []
    for pattern in PUBLIC_PAGE_GLOBS:
        pages.extend(ROOT.glob(pattern))
    return sorted({path for path in pages if path.is_file()})


def normalize_public_path(page: Path, raw_url: str) -> Path | None:
    raw_url = raw_url.strip()
    if not raw_url or raw_url.startswith(("#", "mailto:", "tel:", "sms:", "javascript:", "data:")):
        return None
    parsed = urlparse(raw_url)
    if parsed.scheme or parsed.netloc:
        return None
    path = parsed.path
    if not path:
        return None
    if path.startswith("/"):
        candidate = ROOT / path.lstrip("/")
    else:
        candidate = page.parent / path
    return candidate.resolve()


def is_allowed_missing(candidate: Path) -> bool:
    try:
        rel = candidate.relative_to(ROOT).as_posix()
    except ValueError:
        return False
    return rel.startswith(SKIP_STATIC_PREFIXES)


def test_public_static_pages_resolve_internal_links_and_assets():
    missing: list[str] = []
    for page in public_pages():
        parser = AssetLinkParser()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        for attr, raw_url in parser.links + parser.images:
            candidate = normalize_public_path(page, raw_url)
            if candidate is None or is_allowed_missing(candidate):
                continue
            if not candidate.exists():
                rel_page = page.relative_to(ROOT).as_posix()
                missing.append(f"{rel_page}: missing {attr} target {raw_url}")
    assert not missing, "Broken public static links/assets:\n" + "\n".join(sorted(missing)[:80])


def test_public_pages_keep_research_use_disclaimers_visible():
    missing: list[str] = []
    for page in public_pages():
        text = re.sub(r"\s+", " ", page.read_text(encoding="utf-8", errors="replace").lower())
        if not all(pattern.search(text) for pattern in REQUIRED_COMPLIANCE_PATTERNS):
            missing.append(page.relative_to(ROOT).as_posix())
    assert not missing, "Public pages missing research-use-only / not-for-human-consumption language: " + ", ".join(missing)


def test_public_copy_avoids_unqualified_human_outcome_claims():
    findings: list[str] = []
    for page in public_pages():
        for line_no, raw_line in enumerate(page.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            line = re.sub(r"\s+", " ", raw_line.strip().lower())
            if not line:
                continue
            if any(term in line for term in UNQUALIFIED_FORBIDDEN_CLAIMS) and not any(context in line for context in SAFE_CLAIM_CONTEXT):
                findings.append(f"{page.relative_to(ROOT).as_posix()}:{line_no}: {line[:180]}")
    assert not findings, "Potential unqualified outcome claims found:\n" + "\n".join(findings[:80])
