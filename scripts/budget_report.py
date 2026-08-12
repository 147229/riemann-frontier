#!/usr/bin/env python3
"""Report bounded-growth repository budgets using only the Python standard library."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def iter_files():
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        yield path


def main() -> int:
    budget = json.loads((ROOT / "governance/storage-budgets.json").read_text())
    files = sorted(((p.stat().st_size, p.relative_to(ROOT)) for p in iter_files()), reverse=True)
    total = sum(size for size, _ in files)
    print(f"tracked-like payload: {total:,} / {budget['max_repository_bytes']:,} bytes")
    print(f"file count: {len(files)}")
    print("largest files:")
    for size, path in files[:10]:
        print(f"  {size:>9,}  {path}")
    warning = total >= budget["max_repository_bytes"] * budget["warning_fraction"]
    if warning:
        print("WARNING: repository payload has crossed the archival review threshold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
