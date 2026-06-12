#!/usr/bin/env python3
"""Detect and optionally remove duplicated Serenity research-use compliance banners.

Safe default: dry-run only. Use --write to modify files.
"""
from __future__ import annotations

import argparse
from pathlib import Path

BANNER = '''<section class="bg-white border-b border-black/5 px-6 py-5">
<div class="max-w-5xl mx-auto text-center">
<p class="text-[10px] uppercase tracking-[0.2em] font-extrabold text-black mb-2">Research Use Only</p>
<p class="text-xs sm:text-sm text-gray-600 leading-relaxed max-w-4xl mx-auto">Products on this website are offered only for qualified research use. They are not offered for human consumption, clinical use, diagnostic use, therapeutic use, veterinary use, food use, supplement use, cosmetic use, or household use. Purchasers are responsible for understanding and following all applicable laws, institutional rules, and safety requirements before ordering.</p>
</div>
</section>'''

DOUBLE_BANNER = BANNER + "\n" + BANNER


def candidate_files(root: Path) -> list[Path]:
    ignored = {".git", "node_modules", "outputs", "docs", "labels_v2_40x20"}
    files: list[Path] = []
    for path in root.rglob("*.html"):
        if any(part in ignored for part in path.parts):
            continue
        files.append(path)
    return sorted(files)


def audit_file(path: Path) -> tuple[int, bool]:
    text = path.read_text(encoding="utf-8")
    return text.count(BANNER), DOUBLE_BANNER in text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repo root; default cwd")
    parser.add_argument("--write", action="store_true", help="remove one adjacent duplicate banner per affected file")
    args = parser.parse_args()

    root = args.root.resolve()
    affected: list[Path] = []
    multi_non_adjacent: list[tuple[Path, int]] = []

    for path in candidate_files(root):
        count, adjacent_double = audit_file(path)
        if adjacent_double:
            affected.append(path)
        elif count > 1:
            multi_non_adjacent.append((path, count))

    print(f"repo={root}")
    print(f"affected_adjacent_duplicates={len(affected)}")
    for path in affected:
        print(f"DUPLICATE {path.relative_to(root)}")

    if multi_non_adjacent:
        print(f"multi_non_adjacent={len(multi_non_adjacent)}")
        for path, count in multi_non_adjacent:
            print(f"CHECK {path.relative_to(root)} banners={count}")

    if args.write:
        for path in affected:
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace(DOUBLE_BANNER, BANNER, 1), encoding="utf-8")
        print(f"written_files={len(affected)}")
    else:
        print("dry_run=true; pass --write to apply")

    return 1 if multi_non_adjacent else 0


if __name__ == "__main__":
    raise SystemExit(main())
