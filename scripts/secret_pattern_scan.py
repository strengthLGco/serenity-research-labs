#!/usr/bin/env python3
"""Tiny local secret-pattern scan for docs/config handoffs.

Reports only path, line number, and pattern label. Never prints matching values.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("stripe_live_secret_key", re.compile(r"sk_live_[A-Za-z0-9]{12,}")),
    ("stripe_live_restricted_key", re.compile(r"rk_live_[A-Za-z0-9]{12,}")),
    ("slack_token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{12,}")),
    ("google_api_key", re.compile(r"AIza[0-9A-Za-z_-]{20,}")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]


def scan(path: Path) -> list[str]:
    findings: list[str] = []
    try:
        lines = path.read_text(errors="replace").splitlines()
    except UnicodeDecodeError:
        return findings
    for line_no, line in enumerate(lines, 1):
        for label, pattern in PATTERNS:
            if pattern.search(line):
                findings.append(f"{path}:{line_no}: {label}")
    return findings


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: secret_pattern_scan.py <path> [<path> ...]", file=sys.stderr)
        return 2

    findings: list[str] = []
    for raw in argv:
        path = Path(raw)
        if path.is_dir():
            for child in path.rglob("*"):
                if child.is_file():
                    findings.extend(scan(child))
        elif path.exists():
            findings.extend(scan(path))
        else:
            findings.append(f"{path}: missing")

    if findings:
        print("secret-pattern scan failed:")
        for finding in findings:
            print(f"- {finding}")
        return 1

    print("secret-pattern scan passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
