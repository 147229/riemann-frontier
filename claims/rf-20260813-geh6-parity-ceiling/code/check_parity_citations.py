#!/usr/bin/env python3
"""Citation checker for the Polymath8b GEH/H1<=6 parity-boundary formalization.

Reads the `pdftotext -layout` output of arXiv:1407.4897v4 and asserts that the
exact source statements quoted by the claim are present. It performs no
mathematics beyond string matching: it certifies only that the claim quotes the
registered source, not that the source's theorem is true.

Usage:
    python3 check_parity_citations.py polymath8b-v4.txt
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

REQUIRED = [
    # Theorem 1.4(xii): H1 <= 6 under GEH[theta] for all 0 < theta < 1.
    "H1 <= 6 under the assumption of the generalized Elliott-Halberstam",
    # The parity-barrier ceiling stated in the abstract.
    "H1 <= 6 bound is the best possible that one can obtain from purely sieve-theoretic considerations",
    # Section 8 explicitly labels the argument informal/heuristic.
    "informal and heuristic in nature",
    # Section 8 states that the barrier prohibits stronger-than-6 bounds even on GEH.
    '"parity barrier" of Selberg',
    "from obtaining any bound on H1 that is stronger than H1 <= 6",
    # The twin-prime route is explicitly blocked by the same barrier.
    "prohibit a sieve-theoretic proof of the twin prime conjecture",
    # The escape hatch is bilinear input beyond the "linear" axioms.
    'stronger sieve-theoretic axioms than the "linear" axioms currently available',
]


def normalize(text: str) -> str:
    out = (
        text.replace("\u010f", "<=")  # ď
        .replace("\u011b", ">=")  # ě
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u00a0", " ")
    )
    # Collapse all whitespace so line wrapping cannot hide a phrase, then join
    # hyphen line-breaks back into single words.
    out = " ".join(out.split())
    out = re.sub(r"- +", "-", out)
    return out


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_parity_citations.py <polymath8b-v4.txt>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    raw = path.read_text(encoding="utf-8")
    text = normalize(raw)
    missing = [phrase for phrase in REQUIRED if phrase not in text]
    report = {
        "input_name": path.name,
        "input_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        "required_phrases": len(REQUIRED),
        "present": len(REQUIRED) - len(missing),
        "missing": missing,
        "ok": not missing,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
