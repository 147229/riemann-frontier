#!/usr/bin/env python3
"""Create a compact, non-overwriting Riemann Frontier claim scaffold."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates/claim"
ID_RE = re.compile(r"^rf-[0-9]{8}-[a-z0-9-]+$")
TRACKS = {
    "rh-zero-location", "rh-zero-density", "rh-zero-free-regions",
    "rh-explicit-bounds", "rh-computation", "rh-equivalent-criteria",
    "rh-formalization", "prime-correlations", "infrastructure",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--track", required=True, choices=sorted(TRACKS))
    parser.add_argument("--author", required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not ID_RE.fullmatch(args.id):
        raise SystemExit("claim id must match rf-YYYYMMDD-short-slug")
    target = ROOT / "claims" / args.id
    if target.exists():
        raise SystemExit(f"refusing to overwrite existing claim: {target}")

    run_id = f"run-{args.id}-{re.sub(r'[^a-z0-9-]+', '-', args.author.lower()).strip('-')}"
    replacements = {
        "{{CLAIM_ID}}": args.id,
        "{{TITLE}}": args.title,
        "{{TRACK}}": args.track,
        "{{AUTHOR}}": args.author,
        "{{RUN_ID}}": run_id,
        "{{STARTED_AT}}": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
    }
    for source in TEMPLATE.rglob("*"):
        if not source.is_file():
            continue
        destination = target / source.relative_to(TEMPLATE)
        destination.parent.mkdir(parents=True, exist_ok=True)
        text = source.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        destination.write_text(text, encoding="utf-8")
    print(target.relative_to(ROOT))
    print("Scaffold created. Replace every SCAFFOLD marker before requesting review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

