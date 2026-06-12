#!/usr/bin/env python3
"""Generate internal Serenity ad launch packets.

No external API calls. No publishing. No spend. Draft packets only.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Dict, Iterable, List

REPO_ROOT = Path(__file__).resolve().parents[1]
STRATEGY_DIR = REPO_ROOT / "ads" / "strategy"

DEFAULT_CAMPAIGN_NAME = "SRL_META_PROSPECTING_PURCHASE_COA_FIRST_2026Q2"
APPROVED_INTERNAL = "approved_for_internal_packet"
BLOCKED = "blocked"
NEEDS_REVIEW = "needs_human_review"


def _load_json(name: str) -> dict:
    return json.loads((STRATEGY_DIR / name).read_text())


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def review_copy(copy: str) -> Dict[str, object]:
    rules = _load_json("compliance_rules.json")
    normalized = _normalize(copy)
    hits = [phrase for phrase in rules["banned_phrases"] if phrase in normalized]
    has_research_use = "research use" in normalized or "laboratory research" in normalized
    has_not_human = "not for human consumption" in normalized

    if hits:
        status = BLOCKED
    elif not has_research_use or not has_not_human:
        status = NEEDS_REVIEW
    else:
        status = APPROVED_INTERNAL

    return {
        "status": status,
        "banned_hits": hits,
        "required_phrase_checks": {
            "research_use_present": has_research_use,
            "not_for_human_consumption_present": has_not_human,
        },
        "notes": "Internal review only. Joshua approval required before public use or launch.",
    }


def _variant(primary_text: str, headline: str, description: str, visual_prompt: str, video_shot_list: List[str]) -> dict:
    combined = "\n".join([primary_text, headline, description, visual_prompt, " ".join(video_shot_list)])
    return {
        "primary_text": primary_text,
        "headline": headline,
        "description": description,
        "cta": "View Catalog",
        "visual_prompt": visual_prompt,
        "video_shot_list": video_shot_list,
        "compliance_review": review_copy(combined),
    }


def generate_brief(product_family: str, platform: str, avatar: str, angle: str, destination_url: str) -> Dict[str, object]:
    avatars = _load_json("avatars.json")
    product_angles = _load_json("product_angles.json")

    if avatar not in avatars:
        raise ValueError(f"Unknown avatar: {avatar}")
    if product_family not in product_angles:
        raise ValueError(f"Unknown product_family: {product_family}")
    if angle not in product_angles[product_family]["safe_angles"]:
        raise ValueError(f"Angle {angle!r} is not approved for {product_family!r}")

    platform_slug = platform.lower().replace(" ", "-")
    variants = [
        _variant(
            "For qualified research buyers: review Serenity Research Labs materials with clear research-use limitations, documentation status, and catalog links before checkout. Research use only. Not for human consumption.",
            "Documentation-first research supply",
            "Review product documentation before checkout. Research use only.",
            "Premium dark clinical product desk, vial silhouettes, COA/documentation overlay, Serenity blue accent, no humans, no body outcomes, no medical imagery.",
            ["Macro product desk", "COA/library overlay", "Catalog page scroll", "Research-use limitation card", "Serenity logo end card"],
        ),
        _variant(
            "A cleaner buying path for qualified research-material shoppers: catalog clarity, documentation status, and research-use boundaries up front. Research use only. Not for human consumption.",
            "Verify paperwork before checkout",
            "COA/status-aware catalog flow for research materials.",
            "Split-screen style: vague supplier page versus clean Serenity documentation checklist, no competitor names, no human-use visuals.",
            ["Sketchy generic web blur", "Serenity checklist", "COA status marker", "Checkout path preview", "Research-use disclaimer"],
        ),
        _variant(
            "Research-grade peptide materials should not feel like a guessing game. Start with documentation status, clear limitations, and a clean catalog path. Research use only. Not for human consumption.",
            "Research materials, paperwork up front",
            "Built around documentation-first review.",
            "Minimal luxury-tech lab scene, product labels partially visible, documentation cards layered behind vials, no instruction or outcome language.",
            ["Dark lab tabletop", "Documentation cards", "Product card UI", "COA/library cue", "Logo/disclaimer"],
        ),
        _variant(
            "Before a research-material order, verify the basics: product page, documentation status, research-use limitations, and checkout path. Research use only. Not for human consumption.",
            "Verify the batch before checkout",
            "Cleaner research supply review path.",
            "Animated checklist over Serenity catalog UI: documentation, status, limitations, checkout, no human imagery.",
            ["Checklist intro", "Catalog UI", "Documentation status", "Limitations card", "CTA end card"],
        ),
        _variant(
            "Serenity Research Labs is building a documentation-first catalog experience for qualified research buyers — clear pages, clear limits, and a cleaner review path. Research use only. Not for human consumption.",
            "COA-first catalog experience",
            "Documentation-first, research-use-only positioning.",
            "Founder-free brand ad: premium vial macro, clean COA overlay, catalog screen, Serenity blue accent, no body or clinical outcome visuals.",
            ["Vial macro", "COA overlay", "Catalog card", "Research-use warning", "View catalog CTA"],
        ),
    ]

    overall_status = APPROVED_INTERNAL if all(v["compliance_review"]["status"] == APPROVED_INTERNAL for v in variants) else NEEDS_REVIEW

    return {
        "generated_on": date.today().isoformat(),
        "campaign_name": DEFAULT_CAMPAIGN_NAME,
        "platform": platform_slug,
        "product_family": product_family,
        "avatar": avatar,
        "angle": angle,
        "destination_url": destination_url,
        "utm": {
            "source": platform_slug,
            "medium": "paid_social",
            "campaign": DEFAULT_CAMPAIGN_NAME,
            "content_pattern": "coa_first_v{variant_number}",
        },
        "approval_status": overall_status,
        "budget_request": "$20–$30/day only after Joshua explicit approval; no spend authorized here.",
        "launch_gate": "Joshua must approve platform, URL, copy, creative, budget, and launch date before any public/customer-facing use.",
        "variants": variants,
    }


def write_launch_packet(brief: Dict[str, Any], output_root: Path | str) -> Dict[str, Path]:
    output_root = Path(output_root)
    generated_on = str(brief["generated_on"])
    campaign_name = str(brief["campaign_name"])
    packet_dir = output_root / generated_on / campaign_name.lower()
    packet_dir.mkdir(parents=True, exist_ok=True)

    json_path = packet_dir / "brief.json"
    markdown_path = packet_dir / "approval.md"

    json_path.write_text(json.dumps(brief, indent=2) + "\n")

    variants = list(brief["variants"])
    lines = [
        f"# {campaign_name} approval packet",
        "",
        "Status: internal draft only.",
        "No ads launched by this packet.",
        "Joshua approval required before launch.",
        "Research use only. Not for human consumption.",
        "",
        f"Platform: {brief['platform']}",
        f"Destination: {brief['destination_url']}",
        f"Approval status: {brief['approval_status']}",
        f"Budget request: {brief['budget_request']}",
        "",
        "## Variants",
    ]
    for index, variant in enumerate(brief["variants"], start=1):
        lines.extend(
            [
                "",
                f"### Variant {index}",
                f"Primary text: {variant['primary_text']}",
                f"Headline: {variant['headline']}",
                f"Description: {variant['description']}",
                f"CTA: {variant['cta']}",
                f"Compliance status: {variant['compliance_review']['status']}",
                f"Visual prompt: {variant['visual_prompt']}",
                "Shot list:",
            ]
        )
        lines.extend([f"- {shot}" for shot in variant["video_shot_list"]])
    markdown_path.write_text("\n".join(lines) + "\n")

    return {"json_path": json_path, "markdown_path": markdown_path}


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate an internal Serenity ad launch packet.")
    parser.add_argument("--product-family", default="catalog-trust")
    parser.add_argument("--platform", default="meta")
    parser.add_argument("--avatar", default="documentation-first-research-buyer")
    parser.add_argument("--angle", default="coa-first")
    parser.add_argument("--destination-url", default="https://serenityresearchlabs.com/products.html")
    parser.add_argument("--output-root", default=str(REPO_ROOT / "ads" / "launch-packets"))
    args = parser.parse_args(list(argv) if argv is not None else None)

    brief = generate_brief(args.product_family, args.platform, args.avatar, args.angle, args.destination_url)
    output = write_launch_packet(brief, args.output_root)
    print(f"Wrote {output['json_path']}")
    print(f"Wrote {output['markdown_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
