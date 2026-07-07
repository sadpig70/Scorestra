#!/usr/bin/env python3
"""Shared helpers for scoring packs.

A Scorestra pack is (almost) pure domain DATA: a MANIFEST declaring `weights`
(factor -> weight) and `bands` (graded tiers), plus SAMPLES. The kernel
(scorestra_core.assess) does the machine: score -> classify -> aggregate. Packs
contribute a domain score formula (as weights) and its tier thresholds — never the
scoring/aggregation logic (that lives once in the kernel).
"""


def band(min_score, tier):
    """One graded band: items with score >= min_score fall in `tier` (unless a higher
    band matches)."""
    return {"min": float(min_score), "tier": str(tier)}
