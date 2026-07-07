#!/usr/bin/env python3
"""LazarettoRiskPack — engineered-organism release risk scoring. LazarettoStage parity.

source_project: github.com/sadpig70/LazarettoStage

LazarettoStage (deferred: its risk-scaled SCHEDULE GENERATOR does not fit Certstra's
plan_stages) nonetheless computes a clean single-score risk band up front:
release_risk = clamp(0.46*trait_pressure + 0.38*ecosystem_pressure + 0.16*containment_gap)
-> risk_band (critical/constrained/watched/permissive). That risk-banding is exactly
Scorestra's M15 machine; this pack expresses its weights + band thresholds. The schedule
generation (durations/cadences) built ON TOP of the band is the meta layer, outside the
scoring boundary.
"""

from ._base import band

MANIFEST = {
    "name": "lazaretto-risk", "version": "1.0",
    # LazarettoStage.planner.compute_risk_profile release_risk weights.
    "weights": {"trait_pressure": 0.46, "ecosystem_pressure": 0.38, "containment_gap": 0.16},
    # compute_risk_profile risk_band thresholds.
    "bands": [band(0.75, "critical_lazaretto"), band(0.55, "constrained_lazaretto"),
              band(0.35, "watched_lazaretto"), band(0.0, "permissive_lazaretto")],
    "item_schema": "schemas/item-lazaretto.schema.json",
    "source_project": "github.com/sadpig70/LazarettoStage",
}


def _organism(oid, trait, eco, gap):
    return {"id": oid, "trait_pressure": trait, "ecosystem_pressure": eco, "containment_gap": gap}


SAMPLES = {
    "assess": {"items": [
        _organism("gene-drive-x", 0.9, 0.9, 0.8),   # 0.414+0.342+0.128 = 0.884 -> critical
        _organism("bio-sensor", 0.5, 0.5, 0.4),      # 0.23+0.19+0.064 = 0.484 -> watched
        _organism("lab-yeast", 0.1, 0.1, 0.1),       # 0.046+0.038+0.016 = 0.10 -> permissive
    ]},
}
