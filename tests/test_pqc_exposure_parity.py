#!/usr/bin/env python3
"""Parity anchor: scorestra pqc-exposure vs the real ForgeQuarantine exposure score.

ForgeQuarantine is an independent repo (github.com/sadpig70/ForgeQuarantine); it is not
vendored in Scorestra. When its source is importable in a dev checkout, this test asserts
the kernel's score() + the pack's bands reproduce ForgeQuarantine's exposure score formula
and its _priority band thresholds. In CI (source absent) it skips.

Point FORGEQUARANTINE_SRC at the project's ``src`` dir to run it, e.g.
    FORGEQUARANTINE_SRC=D:/IdeaFirst/forgequarantine/src python -m unittest tests.test_pqc_exposure_parity
"""

import os
import sys
import unittest

from scorestra_core.assess import score, classify
from scorestra_packs.loader import load_packs


def _load_forgequarantine():
    candidates = [os.environ.get("FORGEQUARANTINE_SRC")]
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates += [
        os.path.join(here, "..", "forgequarantine", "src"),
        "D:/IdeaFirst/forgequarantine/src",
    ]
    for cand in candidates:
        if cand and os.path.isdir(cand) and cand not in sys.path:
            sys.path.insert(0, cand)
    try:
        from forgequarantine.compiler import _priority  # noqa: WPS433
        from forgequarantine.validate import clamp  # noqa: WPS433
        return _priority, clamp
    except Exception:  # noqa: BLE001 — source simply not present here
        return None, None


_PRIORITY, _CLAMP = _load_forgequarantine()

# Factor-value items covering every band.
_ITEMS = [
    {"id": "a", "crypto_risk": 1.0, "criticality": 0.9, "service_overlap": 0.5,
     "update_friction": 0.8, "qualification": 0.6, "gap_pressure": 0.5},   # urgent
    {"id": "b", "crypto_risk": 1.0, "criticality": 0.5, "service_overlap": 0.2,
     "update_friction": 0.2, "qualification": 0.4, "gap_pressure": 0.2},   # monitor
    {"id": "c", "crypto_risk": 0.7, "criticality": 0.9, "service_overlap": 0.6,
     "update_friction": 0.4, "qualification": 0.5, "gap_pressure": 0.6},   # high
    {"id": "d", "crypto_risk": 0.0, "criticality": 0.3, "service_overlap": 0.0,
     "update_friction": 0.1, "qualification": 0.2, "gap_pressure": 0.0},   # archive
]


@unittest.skipUnless(_PRIORITY is not None, "ForgeQuarantine source not importable (independent repo)")
class TestPqcExposureParity(unittest.TestCase):
    def setUp(self):
        self.pack = load_packs()["packs"]["pqc-exposure"]

    def test_score_and_band_match_source(self):
        weights, bands = self.pack["weights"], self.pack["bands"]
        for item in _ITEMS:
            with self.subTest(item=item["id"]):
                s = score(item, weights)
                # score formula matches ForgeQuarantine.compile_records (same weights, clamped)
                expected_score = round(_CLAMP(
                    0.30 * item["crypto_risk"] + 0.20 * item["criticality"]
                    + 0.16 * item["service_overlap"] + 0.14 * item["update_friction"]
                    + 0.10 * item["qualification"] + 0.10 * item["gap_pressure"]), 6)
                self.assertAlmostEqual(s, expected_score, places=6)
                # band classification matches ForgeQuarantine._priority thresholds
                self.assertEqual(classify(s, bands), _PRIORITY(s))


if __name__ == "__main__":
    unittest.main()
