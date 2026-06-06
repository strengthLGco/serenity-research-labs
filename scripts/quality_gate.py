#!/usr/bin/env python3
"""Run Serenity's local quality gate before commits or deploys.

This script keeps the default gate dependency-light so it can run on Joshua's
Mac, Render build shells, and CI without Node tooling. It intentionally covers:
- Python unit/contract tests
- public static page link/asset checks
- public compliance copy guardrails
- secret-pattern scanning without printing secret values
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COMMANDS: list[tuple[str, list[str]]] = [
    ("pytest", [sys.executable, "-m", "pytest", "-q"]),
    ("secret-pattern scan", [sys.executable, "scripts/secret_pattern_scan.py", "."]),
]


def run_step(name: str, command: list[str]) -> int:
    print(f"\n==> {name}: {' '.join(command)}", flush=True)
    completed = subprocess.run(command, cwd=ROOT)
    if completed.returncode != 0:
        print(f"\nFAILED: {name}", file=sys.stderr)
    return completed.returncode


def main() -> int:
    failures: list[str] = []
    for name, command in COMMANDS:
        if run_step(name, command) != 0:
            failures.append(name)

    if failures:
        print("\nQuality gate failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("\nQuality gate passed: tests + static/compliance checks + secret scan are green.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
