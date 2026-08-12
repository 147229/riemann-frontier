#!/usr/bin/env python3
"""Compose independently produced block certificates into one range statement.

Input: block JSON files produced by ``verify_block.py``.  This tool performs no
mathematics of its own.  It checks that the blocks tile ``(0, T]`` without gaps or
overlaps, that the Path A counts chain (``n_hi`` of one block is ``n_lo`` of the
next), and that every block certified ``sign_changes == delta_n``.  It then emits a
compact CSV certificate plus an ordered aggregate digest.

A composed range certificate says only that every zero of ``zeta(s)`` with
``0 < Im(s) <= T`` is simple and has real part ``1/2``.  It says nothing about
``Im(s) > T`` and is not evidence for the Riemann Hypothesis as a universal
statement.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

CSV_HEADER = "t_lo,t_hi,n_lo,n_hi,delta_n,sign_changes,max_precision_bits,strategy,evaluations,bracket_digest"


def load_blocks(paths: list[Path]) -> list[dict]:
    blocks = []
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        blocks.append(payload)
    blocks.sort(key=lambda item: item["certificate"]["t_lo"])
    return blocks


def check(blocks: list[dict]) -> tuple[list[str], dict]:
    problems: list[str] = []
    if not blocks:
        return ["no block certificates supplied"], {}

    expected_t = 0
    expected_n = 0
    total_seconds = 0.0
    max_seconds = 0.0
    total_evaluations = 0
    for block in blocks:
        cert = block["certificate"]
        if cert["t_lo"] != expected_t:
            problems.append(
                f"tiling break: expected t_lo={expected_t}, found {cert['t_lo']}"
            )
        if cert["n_lo"] != expected_n:
            problems.append(
                f"count break at t_lo={cert['t_lo']}: expected n_lo={expected_n}, found {cert['n_lo']}"
            )
        if cert["n_hi"] - cert["n_lo"] != cert["delta_n"]:
            problems.append(f"delta mismatch at t_lo={cert['t_lo']}")
        if cert["sign_changes"] != cert["delta_n"]:
            problems.append(
                f"uncertified block ({cert['t_lo']}, {cert['t_hi']}]: "
                f"{cert['sign_changes']} sign changes vs delta_n {cert['delta_n']}"
            )
        if not cert["all_zeros_on_line_and_simple"]:
            problems.append(f"block ({cert['t_lo']}, {cert['t_hi']}] not certified")
        recomputed = hashlib.sha256(
            json.dumps(cert, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        if f"sha256:{recomputed}" != block["certificate_digest"]:
            problems.append(f"digest mismatch at t_lo={cert['t_lo']}")
        expected_t = cert["t_hi"]
        expected_n = cert["n_hi"]
        seconds = float(block.get("scan", {}).get("seconds", 0.0))
        total_seconds += seconds
        max_seconds = max(max_seconds, seconds)
        total_evaluations += int(block.get("scan", {}).get("evaluations", 0))

    aggregate = hashlib.sha256(
        "\n".join(block["certificate_digest"] for block in blocks).encode("utf-8")
    ).hexdigest()
    summary = {
        "t_max": expected_t,
        "n_t_max": expected_n,
        "blocks": len(blocks),
        "zeros_certified_on_line_and_simple": expected_n if not problems else 0,
        "aggregate_digest": f"sha256:{aggregate}",
        "hardy_z_evaluations": total_evaluations,
        "block_cpu_seconds_total": round(total_seconds, 3),
        "block_cpu_seconds_max": round(max_seconds, 3),
    }
    return problems, summary


def to_csv(blocks: list[dict]) -> str:
    rows = [CSV_HEADER]
    for block in blocks:
        cert = block["certificate"]
        scan = block["scan"]
        rows.append(
            ",".join(
                str(cert[key])
                for key in (
                    "t_lo",
                    "t_hi",
                    "n_lo",
                    "n_hi",
                    "delta_n",
                    "sign_changes",
                    "max_precision_bits",
                )
            )
            + f",{scan['strategy']},{scan['evaluations']},"
            + scan["bracket_digest"].removeprefix("sha256:")
        )
    return "\n".join(rows) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blocks", nargs="+", type=Path)
    parser.add_argument("--csv-out")
    parser.add_argument("--summary-out")
    args = parser.parse_args()

    blocks = load_blocks(args.blocks)
    problems, summary = check(blocks)

    if args.csv_out:
        Path(args.csv_out).write_text(to_csv(blocks), encoding="utf-8")
    text = json.dumps({"summary": summary, "problems": problems}, indent=2, sort_keys=True) + "\n"
    if args.summary_out:
        Path(args.summary_out).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
