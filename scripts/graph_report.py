#!/usr/bin/env python3
"""Print a compact research-graph status report; do not commit generated output."""

from __future__ import annotations

import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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
    return 1 if isolated else 0


if __name__ == "__main__":
    raise SystemExit(main())

