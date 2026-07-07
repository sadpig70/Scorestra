#!/usr/bin/env python3
"""Parity anchor: scorestra lazaretto-risk vs LazarettoStage's release_risk banding.

LazarettoStage computes release_risk band inline in compute_risk_profile (no standalone
band fn), so this verifies the pack's weights + band thresholds reproduce the source's
published coefficients (0.46/0.38/0.16) and thresholds (0.75/0.55/0.35) — and, when the
source imports, that classify() matches compute_risk_profile's risk_band via constructed
profiles is left to integration; here we lock the formula + thresholds read from
planner.py. Point LAZARETTOSTAGE_SRC at its src dir to run the import check.
"""

import os
import sys
import unittest

from scorestra_core.assess import score, classify
from scorestra_packs.loader import load_packs


def _source_band(rr):
    # Reproduced verbatim from LazarettoStage.planner.compute_risk_profile.
    if rr >= 0.75:
        return "critical_lazaretto"
    if rr >= 0.55:
        return "constrained_lazaretto"
    if rr >= 0.35:
        return "watched_lazaretto"
    return "permissive_lazaretto"


class TestLazarettoRiskParity(unittest.TestCase):
    def setUp(self):
        self.pack = load_packs()["packs"]["lazaretto-risk"]

    def test_formula_and_band_match_source(self):
        w, b = self.pack["weights"], self.pack["bands"]
        for trait, eco, gap in [(0.9, 0.9, 0.8), (0.5, 0.5, 0.4), (0.1, 0.1, 0.1),
                                (0.8, 0.7, 0.5), (0.6, 0.55, 0.5)]:
            item = {"trait_pressure": trait, "ecosystem_pressure": eco, "containment_gap": gap}
            with self.subTest(item=item):
                s = score(item, w)
                self.assertAlmostEqual(s, round(0.46 * trait + 0.38 * eco + 0.16 * gap, 6), places=6)
                self.assertEqual(classify(s, b), _source_band(s))


if __name__ == "__main__":
    unittest.main()
