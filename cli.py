#!/usr/bin/env python3
"""Scorestra CLI — pack registry, assess a batch, determinism boundary."""

import argparse
import json
import sys

from scorestra_packs.loader import load_packs, run_assess
from scorestra_core.determinism import check_tree


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_pack(args, reg):
    print(json.dumps({
        "packs": [{"name": p["name"], "version": p["version"], "fingerprint": p["fingerprint"],
                   "tiers": [b["tier"] for b in p["bands"]], "source_project": p["source_project"]}
                  for p in reg["packs"].values()],
        "dropped": reg["dropped"], "errors": reg["errors"],
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_assess(args, reg):
    pack = reg["packs"].get(args.pack)
    if pack is None:
        print(f"unknown pack: {args.pack}", file=sys.stderr)
        return 2
    inputs = _load_json(args.input) if args.input else pack["samples"].get("assess", {"items": []})
    print(json.dumps(run_assess(pack, inputs, now=args.now), indent=2, ensure_ascii=False))
    return 0


def cmd_determinism(args, reg):
    import os
    report = check_tree(os.path.dirname(os.path.abspath(__file__)))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["clean"] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="scorestra")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--now", default="")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("pack", parents=[common], help="list loaded scoring packs")
    a = sub.add_parser("assess", parents=[common], help="score+classify+aggregate a batch")
    a.add_argument("--pack", required=True)
    a.add_argument("--input", help="JSON batch {items:[...]} (default: pack sample)")
    sub.add_parser("determinism", parents=[common], help="scan kernel+packs for boundary violations")

    args = parser.parse_args(argv)
    registry = load_packs()
    dispatch = {"pack": cmd_pack, "assess": cmd_assess, "determinism": cmd_determinism}
    return dispatch[args.cmd](args, registry)


if __name__ == "__main__":
    raise SystemExit(main())
