#!/usr/bin/env python3
"""Bootstrap Serenity Klaviyo lists and print Render env mappings.

Requires:
  export KLAVIYO_PRIVATE_API_KEY=...

Safe behavior:
- Creates only missing lists by name.
- Prints IDs; does not create flows automatically because Klaviyo flow APIs/UI
  can vary by account capabilities and should be compliance-reviewed before live.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

API_BASE = os.environ.get("KLAVIYO_API_BASE", "https://a.klaviyo.com").rstrip("/")
REVISION = os.environ.get("KLAVIYO_REVISION", "2026-04-15")
API_KEY = os.environ.get("KLAVIYO_PRIVATE_API_KEY", "").strip()

LISTS = {
    "KLAVIYO_DEFAULT_LIST_ID": "Serenity - Main Email Subscribers",
    "KLAVIYO_SMS_LIST_ID": "Serenity - SMS Subscribers",
    "KLAVIYO_BACK_IN_STOCK_LIST_ID": "Serenity - Back In Stock / Restock Alerts",
    "KLAVIYO_PREORDER_LIST_ID": "Serenity - Preorder Interest",
    "KLAVIYO_PURCHASERS_LIST_ID": "Serenity - Purchasers",
    "KLAVIYO_HIGH_INTENT_NONBUYERS_LIST_ID": "Serenity - High Intent Nonbuyers",
}


def request_json(method: str, path: str, payload: dict | None = None) -> dict:
    if not API_KEY:
        raise SystemExit("Missing KLAVIYO_PRIVATE_API_KEY")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{API_BASE}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Klaviyo-API-Key {API_KEY}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "revision": REVISION,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} failed: HTTP {exc.code}: {body}") from exc


def all_lists() -> dict[str, str]:
    by_name: dict[str, str] = {}
    path = "/api/lists/"
    while path:
        data = request_json("GET", path)
        for item in data.get("data", []):
            attrs = item.get("attributes", {})
            name = attrs.get("name")
            if name:
                by_name[name] = item.get("id")
        next_url = data.get("links", {}).get("next")
        if next_url and next_url.startswith(API_BASE):
            path = next_url[len(API_BASE):]
        else:
            path = next_url or ""
    return by_name


def create_list(name: str) -> str:
    payload = {"data": {"type": "list", "attributes": {"name": name}}}
    data = request_json("POST", "/api/lists/", payload)
    return data["data"]["id"]


def main() -> int:
    existing = all_lists()
    results: dict[str, str] = {}
    for env_name, list_name in LISTS.items():
        list_id = existing.get(list_name)
        action = "existing"
        if not list_id:
            list_id = create_list(list_name)
            action = "created"
        results[env_name] = list_id
        print(f"{action}: {list_name} -> {env_name}={list_id}")

    print("\nRender env vars to set:")
    for env_name, list_id in results.items():
        print(f"{env_name}={list_id}")

    print("\nNext: build flows from docs/klaviyo-flow-build-plan-2026-05-07.md and keep draft until test events are verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
