#!/usr/bin/env python3
"""Read block certificates for both strategies and report the allocation profile."""
import json, sys, statistics
from pathlib import Path

def load(d):
    out = []
    for p in sorted(Path(d).glob("*.json")):
        b = json.loads(p.read_text())
        out.append(b)
    out.sort(key=lambda x: x["certificate"]["t_lo"])
    return out

def profile(name, blocks):
    init = sum(b["scan"]["initial_grid_evaluations"] for b in blocks)
    refi = sum(b["scan"]["refinement_evaluations"] for b in blocks)
    tot = init + refi
    zeros = sum(b["certificate"]["delta_n"] for b in blocks)
    # zeros found by initial grid = sign changes present before refinement is unknown
    # per block; derive from refinement: each successful bisection adds 2 to `found`
    # from a gap that previously contributed 0, i.e. adds 1 net zero bracketed.
    evals = [b["scan"]["evaluations"] for b in blocks]
    secs = [b["scan"]["seconds"] for b in blocks]
    depths = [b["scan"]["max_bisection_depth_used"] for b in blocks]
    hist = {}
    for d in depths:
        hist[d] = hist.get(d, 0) + 1
    print(f"--- {name} ---")
    print(f"  total evaluations      {tot}")
    print(f"  initial grid           {init}  ({100*init/tot:.1f}%)")
    print(f"  refinement             {refi}  ({100*refi/tot:.1f}%)")
    print(f"  zeros certified        {zeros}")
    print(f"  evals/zero             {tot/zeros:.2f}")
    print(f"  eval per block  max {max(evals)}  mean {statistics.mean(evals):.0f}  imbalance {max(evals)/statistics.mean(evals):.2f}")
    print(f"  sec  per block  max {max(secs):.1f}  mean {statistics.mean(secs):.1f}  imbalance {max(secs)/statistics.mean(secs):.2f}")
    print(f"  depth histogram        {dict(sorted(hist.items()))}")
    print(f"  max precision bits     {max(b['certificate']['max_precision_bits'] for b in blocks)}")
    return {"total": tot, "init": init, "refi": refi, "max_sec": max(secs), "sum_sec": sum(secs)}

g = load(sys.argv[1]); p = load(sys.argv[2])
assert [b["certificate"] for b in g] == [b["certificate"] for b in p], "certificates differ between strategies"
print("certificates identical across strategies: yes")
bg = profile("global", g)
bp = profile("priority", p)
print("--- comparison ---")
print(f"  total evaluations  {bg['total']} -> {bp['total']}  ({100*(bg['total']-bp['total'])/bg['total']:.1f}% saved)")
print(f"  refinement only    {bg['refi']} -> {bp['refi']}  ({100*(bg['refi']-bp['refi'])/bg['refi']:.1f}% saved)")
print(f"  slowest block sec  {bg['max_sec']:.1f} -> {bp['max_sec']:.1f}  ({100*(bg['max_sec']-bp['max_sec'])/bg['max_sec']:.1f}% saved)")
# brackets: do the two strategies bracket the zeros identically?
same = sum(1 for a, b in zip(g, p) if a["scan"]["bracket_digest"] == b["scan"]["bracket_digest"])
print(f"  blocks with identical bracket sets: {same}/{len(g)}")
