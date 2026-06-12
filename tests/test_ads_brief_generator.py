import json
from pathlib import Path

from scripts.ads_generate_brief import generate_brief, review_copy, write_launch_packet


def test_review_copy_blocks_banned_human_outcome_claims():
    result = review_copy("Retatrutide for weight loss, appetite control, and weekly injection protocol.")

    assert result["status"] == "blocked"
    assert "weight loss" in result["banned_hits"]
    assert "injection" in result["banned_hits"]


def test_generate_brief_outputs_compliant_coa_first_meta_variants():
    brief = generate_brief(
        product_family="catalog-trust",
        platform="meta",
        avatar="documentation-first-research-buyer",
        angle="coa-first",
        destination_url="https://serenityresearchlabs.com/products.html",
    )

    assert brief["approval_status"] == "approved_for_internal_packet"
    assert brief["campaign_name"] == "SRL_META_PROSPECTING_PURCHASE_COA_FIRST_2026Q2"
    assert len(brief["variants"]) == 5
    assert all("research use" in variant["primary_text"].lower() for variant in brief["variants"])
    assert all(variant["compliance_review"]["status"] == "approved_for_internal_packet" for variant in brief["variants"])
    joined = json.dumps(brief).lower()
    assert "weight loss" not in joined
    assert "injection" not in joined
    assert "heal" not in joined


def test_write_launch_packet_creates_json_and_markdown(tmp_path):
    brief = generate_brief(
        product_family="catalog-trust",
        platform="meta",
        avatar="documentation-first-research-buyer",
        angle="coa-first",
        destination_url="https://serenityresearchlabs.com/products.html",
    )

    output = write_launch_packet(brief, tmp_path)

    assert output["json_path"].exists()
    assert output["markdown_path"].exists()
    markdown = output["markdown_path"].read_text()
    assert "Joshua approval required before launch" in markdown
    assert "No ads launched by this packet" in markdown
    assert "Research use only" in markdown
