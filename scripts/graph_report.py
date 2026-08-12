#!/usr/bin/env python3
"""Print a compact research-graph status report; do not commit generated output."""

from __future__ import annotations

import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RH_TRACKS = [
    "rh-zero-location", "rh-zero-density", "rh-zero-free-regions",
    "rh-explicit-bounds", "rh-computation", "rh-equivalent-criteria",
    "rh-formalization",
]
TRACKS = RH_TRACKS + ["prime-correlations", "infrastructure"]
OPEN_STATUSES = {"open", "active", "proposed"}
FRONTIER_TYPES = {"question", "obstruction"}


def baseline_tracks() -> dict[str, str]:
    baseline = json.loads((ROOT / "frontier/baseline.json").read_text(encoding="utf-8"))
    return {item["id"]: item.get("track", "") for item in baseline["baselines"]}


def leverage(node: dict, tracks: dict[str, str]) -> tuple[int, int]:
    """Score a node as (RH movement, adjacent movement).

    Only a baseline registered on a primary RH track counts toward the first
    number, so listing more adjacent baselines cannot lift a node above an RH
    one; it only makes the second number larger. Unlocked nodes are counted as
    adjacent movement because unlocking a node is not itself a moved number.
    """
    resolved = node.get("if_resolved") or {}
    rh = adjacent = 0
    for baseline_id in resolved.get("moves_baseline", []):
        if tracks.get(baseline_id) in RH_TRACKS:
            rh += 1
        else:
            adjacent += 1
    return rh, adjacent + len(resolved.get("unlocks", []))


def print_frontier_queue(nodes: list[dict]) -> None:
    """Rank open questions and obstructions by what resolving them would move.

    Leverage is declared, not inferred: it counts the entries an author wrote in
    if_resolved. An unscored node is not a low-value node, it is an unmeasured
    one, so the two are reported separately rather than ranked together.
    """
    tracks = baseline_tracks()
    candidates = [
        node for node in nodes
        if node["type"] in FRONTIER_TYPES and node.get("status") in OPEN_STATUSES
    ]
    scored = [n for n in candidates if n.get("if_resolved")]
    unscored = [n for n in candidates if not n.get("if_resolved")]
    actionable = [n for n in scored if (n["if_resolved"]).get("actionable", True)]
    parked = [n for n in scored if not (n["if_resolved"]).get("actionable", True)]

    print()
    print("open frontier queue (RH baselines moved, then adjacent movement):")
    if not actionable:
        print("  none")
    for node in sorted(actionable, key=lambda n: (-leverage(n, tracks)[0], -leverage(n, tracks)[1], n["id"])):
        resolved = node["if_resolved"]
        rh, adjacent = leverage(node, tracks)
        moves = ", ".join(resolved.get("moves_baseline", [])) or "no baseline"
        unlocks = ", ".join(resolved.get("unlocks", [])) or "nothing declared"
        print(f"  [rh {rh:2d} | adj {adjacent:2d}] {node['id']}")
        print(f"       moves: {moves}")
        print(f"       unlocks: {unlocks}")
    if parked:
        print("non-actionable by declaration: " + ", ".join(n["id"] for n in parked))
    print("unscored open nodes (no if_resolved): "
          + (", ".join(n["id"] for n in unscored) if unscored else "none"))


def print_track_coverage() -> None:
    """Show which tracks carry a registered number and which carry nothing."""
    baseline = json.loads((ROOT / "frontier/baseline.json").read_text(encoding="utf-8"))
    per_track = collections.Counter(
        item["track"] for item in baseline["baselines"] if item.get("track")
    )
    untracked = sum(1 for item in baseline["baselines"] if not item.get("track"))
    claims_root = ROOT / "claims"
    claim_tracks: collections.Counter[str] = collections.Counter()
    for directory in sorted(claims_root.iterdir()) if claims_root.is_dir() else []:
        claim_file = directory / "claim.json"
        if directory.is_dir() and claim_file.is_file():
            claim = json.loads(claim_file.read_text(encoding="utf-8"))
            if claim.get("track"):
                claim_tracks[claim["track"]] += 1

    print()
    print("track coverage (baselines / claims); !! marks a primary RH track with no number:")
    for track in TRACKS:
        marker = "!!" if track in RH_TRACKS and not per_track[track] else "  "
        print(f"  {marker} {track:24s} {per_track[track]:2d} / {claim_tracks[track]:2d}")
    empty = [t for t in RH_TRACKS if not per_track[t]]
    if empty:
        print("  RH tracks with no registered baseline: " + ", ".join(empty))
    if untracked:
        print(f"  baselines with no track field: {untracked}")


def main() -> int:
    graph = json.loads((ROOT / "frontier/graph.json").read_text(encoding="utf-8"))
    nodes = graph["nodes"]
    edges = graph["edges"]
    node_types = collections.Counter(node["type"] for node in nodes)
    statuses = collections.Counter(node["status"] for node in nodes)
    edge_types = collections.Counter(edge["type"] for edge in edges)
    incoming = collections.Counter(edge["to"] for edge in edges)
    outgoing = collections.Counter(edge["from"] for edge in edges)

    print(f"graph version: {graph['schema_version']} updated {graph['updated_at']}")
    print(f"nodes: {len(nodes)}  edges: {len(edges)}")
    print("node types: " + ", ".join(f"{k}={v}" for k, v in sorted(node_types.items())))
    print("statuses: " + ", ".join(f"{k}={v}" for k, v in sorted(statuses.items())))
    print("edge types: " + ", ".join(f"{k}={v}" for k, v in sorted(edge_types.items())))
    isolated = [node["id"] for node in nodes if not incoming[node["id"]] and not outgoing[node["id"]]]
    print("isolated nodes: " + (", ".join(isolated) if isolated else "none"))
    print_frontier_queue(nodes)
    print_track_coverage()
    return 1 if isolated else 0


if __name__ == "__main__":
    raise SystemExit(main())
