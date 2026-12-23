#!/usr/bin/env python3
"""Check an AI editor's shot decisions against one saved footage inventory."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import sys

FIELDS = ("source_id", "decision", "source_in_s", "source_out_s",
          "reel_in_s", "reel_out_s", "role", "reason")


def interval(row, prefix, limit):
    start = float(row[prefix + "_in_s"])
    end = float(row[prefix + "_out_s"])
    if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end):
        raise ValueError(f"invalid {prefix} interval")
    if limit is not None and end > limit:
        raise ValueError(f"{prefix} out {end:g} exceeds {limit:g} s")
    return start, end


def verify(report, rows, selects_only=False):
    if report.get("schema_version") != 1 or not report.get("clips"):
        raise ValueError("expected a nonempty version 1 inventory")
    if report.get("errors"):
        raise ValueError("incomplete inventory, review directory errors first")
    clips = {clip["source_id"]: clip for clip in report["clips"]}
    if len(clips) != len(report["clips"]):
        raise ValueError("duplicate inventory IDs")
    if not rows.fieldnames or not set(FIELDS).issubset(rows.fieldnames):
        raise ValueError("expected CSV columns " + ",".join(FIELDS))
    decisions = {}
    picks = []
    for number, row in enumerate(rows, 2):
        try:
            if None in row or any(row[key] is None for key in FIELDS):
                raise ValueError("wrong column count, quote reasons containing commas")
            item = {k: row[k].strip() for k in FIELDS}
            key, action = item["source_id"], item["decision"]
            if key not in clips:
                raise ValueError(f"unknown source {key!r}")
            clip = clips[key]
            if "filename" in row and row["filename"] != clip.get("path"):
                raise ValueError(f"{key} filename does not match the inventory path")
            if not item["reason"]:
                raise ValueError(f"{key} needs a reason")
            if key in decisions and not (action == decisions[key] == "use"):
                raise ValueError(f"conflicting decisions for {key}")
            expected = ("duplicate" if clip.get("duplicate_of") else
                        "unreadable" if clip.get("error") else None)
            if expected and action != expected:
                raise ValueError(f"{key} must be marked {expected}")
            if not expected and action not in {"use", "alternate", "skip", "unreadable"}:
                raise ValueError(f"invalid decision {action!r} for {key}")
            decisions[key] = action
            if action in {"use", "alternate"}:
                if not item["role"]:
                    raise ValueError("missing story role")
                interval(item, "source", clip.get("duration_seconds"))
            elif item["source_in_s"] or item["source_out_s"]:
                raise ValueError("leave source times empty for unused files")
            if action == "use" and not selects_only:
                start, end = interval(item, "reel", 30)
                picks.append((start, end, key))
            elif item["reel_in_s"] or item["reel_out_s"]:
                raise ValueError("unexpected reel times for this decision or mode")
        except ValueError as exc:
            raise ValueError(f"row {number} — {exc}") from exc
    missing = sorted(set(clips) - decisions.keys())
    if missing:
        raise ValueError("missing decisions for " + ", ".join(missing))
    if "use" not in decisions.values():
        raise ValueError("no selected shot, report why the edit is blocked")
    unknown = [key for key in sorted(decisions)
               if decisions[key] in {"use", "alternate"} and clips[key].get("duration_seconds") is None]
    result = {"sources": len(clips), "source_decisions": dict(Counter(decisions.values())),
              "unverified_source_lengths": unknown}
    if not selects_only:
        result.update(shots=len(picks), last_picture_out_s=max(end for _, end, _ in picks),
                      order=[key for _, _, key in sorted(picks)])
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory", type=Path)
    p.add_argument("selects", type=Path)
    p.add_argument("--selects-only", action="store_true", help="check choices before sequencing, with blank reel times")
    args = p.parse_args()
    try:
        report = json.loads(args.inventory.read_text(encoding="utf-8-sig"))
        with args.selects.open(encoding="utf-8-sig", newline="") as f:
            result = verify(report, csv.DictReader(f, strict=True), args.selects_only)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error) as error:
        sys.exit(f"FAIL  {error}")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
