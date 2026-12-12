#!/usr/bin/env python3
"""
arl_vector_gap.py - structural coverage report for an arl-evidence/2 vector set.

Written by an independent developer, 2026-12-11. No dependencies beyond the
standard library. It does NOT run checkEvidence and does NOT touch an RPC.
It only reads a vectors.json and counts which spec-defined state values are and
are not exercised.

Usage:
    python3 arl_vector_gap.py vectors.json

Verified against:
    armanalabsai/arlcoin.io @ fa603c37
    spec/arl-evidence/v0.2.0/vectors.json  (85,098 bytes)

Output on that file:
    version   : arl-evidence/2
    valid     : 2
    invalid   : 11
    result.outcome: completed 1 / rejected 1 / pending 0
    result.overturned: false 2 / true 0 / absent 11

Expected exit codes: 0 clean, 2 could not read file.
"""

import json
import sys
import collections


def walk_values(obj, target_key, path="", hits=None):
    """Collect (path, value) for every occurrence of target_key, at any depth."""
    if hits is None:
        hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == target_key:
                hits.append((path + "/" + k, v))
            walk_values(v, target_key, path + "/" + k, hits)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_values(v, target_key, path + "[%d]" % i, hits)
    return hits


def walk_keys(obj, acc=None):
    """Every distinct key name anywhere in the structure."""
    if acc is None:
        acc = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            acc.add(k)
            walk_keys(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            walk_keys(v, acc)
    return acc


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            doc = json.load(f)
    except Exception as e:
        print("could not read %s: %s" % (sys.argv[1], e))
        return 2

    if not isinstance(doc, dict):
        print("top level is not an object; this does not look like a vector set")
        return 2

    valid = doc.get("valid") or []
    invalid = doc.get("invalid") or []
    print("version   :", doc.get("version"))
    print("valid     :", len(valid))
    print("invalid   :", len(invalid))
    print("total     :", len(valid) + len(invalid))
    print()

    # 1. What outcome values appear, and in which branch?
    print("=== result.outcome distribution ===")
    dist = collections.Counter()
    for branch, lst in (("valid", valid), ("invalid", invalid)):
        for v in lst:
            res = v.get("result")
            if isinstance(res, dict) and "outcome" in res:
                dist[(branch, res["outcome"])] += 1
    for (branch, outcome), n in sorted(dist.items()):
        print("  %-8s outcome=%-12s %d" % (branch, outcome, n))
    print()

    # 2. The field that matters: overturned.
    print("=== result.overturned distribution ===")
    print("  (README: true means settlement differs from committee decision,")
    print("   which only a ruled dispute can cause)")
    ov = collections.Counter()
    absent = collections.Counter()
    for branch, lst in (("valid", valid), ("invalid", invalid)):
        for v in lst:
            hits = walk_values(v, "overturned")
            if not hits:
                absent[branch] += 1
                continue
            for path, val in hits:
                ov[(branch, json.dumps(val))] += 1
    for (branch, val), n in sorted(ov.items()):
        print("  %-8s overturned=%-8s %d" % (branch, val, n))
    for branch, n in sorted(absent.items()):
        print("  %-8s overturned=(absent)  %d" % (branch, n))
    print()

    # 3. The decisive question.
    positive = []
    for v in valid:
        for path, val in walk_values(v, "overturned"):
            if val is True:
                positive.append((v.get("name") or v.get("id"), path))
    print("=== coverage gap ===")
    print("  valid vectors where a checker must PRODUCE overturned=true: %d"
          % len(positive))
    if len(positive) == 0:
        print("  -> an implementation that mishandles the overturned branch")
        print("     still passes every published vector.")
    print()

    # 4. Is a dispute record even representable?
    print("=== dispute representability ===")
    looks = [k for k in sorted(walk_keys(doc))
             if any(t in k.lower() for t in ("disput", "ruled", "challeng"))]
    print("  dispute-adjacent keys found:", looks or "none")
    settle_keys = set()
    for v in valid:
        ev = v.get("evidence")
        if isinstance(ev, dict) and isinstance(ev.get("settlement"), dict):
            settle_keys |= set(ev["settlement"].keys())
    print("  settlement object keys     :", sorted(settle_keys) or "(none found)")
    print()

    print("NOTE: this is a coverage observation over a file. It is not a")
    print("      checker execution, not an RPC replay, and not a security claim.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
