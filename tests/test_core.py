#!/usr/bin/env python3
"""Scorestra kernel — score / classify / assess (the M15 machine)."""

import os
import unittest

from scorestra_core.assess import score, classify, clamp, assess
from scorestra_core.determinism import check_tree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = {"a": 0.5, "b": 0.3, "c": 0.2}
BANDS = [{"min": 0.7, "tier": "high"}, {"min": 0.4, "tier": "mid"}, {"min": 0.0, "tier": "low"}]


class TestScore(unittest.TestCase):
    def test_weighted_sum_clamped(self):
        self.assertEqual(score({"a": 1.0, "b": 1.0, "c": 1.0}, WEIGHTS), 1.0)   # 0.5+0.3+0.2
        self.assertEqual(score({"a": 0.4, "b": 0.0, "c": 0.5}, WEIGHTS), 0.3)   # 0.2+0.1
        self.assertEqual(score({"a": 2.0}, {"a": 1.0}), 1.0)                    # clamp high
        self.assertEqual(score({}, WEIGHTS), 0.0)                              # missing -> 0

    def test_clamp(self):
        self.assertEqual(clamp(-0.5), 0.0)
        self.assertEqual(clamp(1.5), 1.0)
        self.assertEqual(clamp(0.3), 0.3)


class TestClassify(unittest.TestCase):
    def test_graded_bands(self):
        self.assertEqual(classify(0.9, BANDS), "high")
        self.assertEqual(classify(0.7, BANDS), "high")     # boundary inclusive
        self.assertEqual(classify(0.5, BANDS), "mid")
        self.assertEqual(classify(0.0, BANDS), "low")


class TestAssess(unittest.TestCase):
    def test_distribution_and_ranking(self):
        items = [
            {"id": "x", "a": 1.0, "b": 1.0, "c": 1.0},   # 1.0 high
            {"id": "y", "a": 0.4, "b": 0.0, "c": 0.5},   # 0.3 low
            {"id": "z", "a": 0.8, "b": 0.5, "c": 0.0},   # 0.55 mid
        ]
        r = assess(items, WEIGHTS, BANDS, now="T")
        self.assertEqual(r["count"], 3)
        self.assertEqual(r["count_by_tier"], {"high": 1, "mid": 1, "low": 1})
        self.assertEqual(r["top"], "x")                          # highest score
        self.assertEqual([s["id"] for s in r["ranking"]], ["x", "z", "y"])
        self.assertEqual(r["assessed_at"], "T")

    def test_deterministic(self):
        items = [{"id": "x", "a": 0.5}, {"id": "y", "a": 0.5}]
        self.assertEqual(assess(items, {"a": 1.0}, BANDS), assess(items, {"a": 1.0}, BANDS))

    def test_tie_break_by_id(self):
        items = [{"id": "b", "a": 0.5}, {"id": "a", "a": 0.5}]
        r = assess(items, {"a": 1.0}, BANDS)
        self.assertEqual([s["id"] for s in r["ranking"]], ["a", "b"])   # equal score -> id asc


class TestDeterminismBoundary(unittest.TestCase):
    def test_kernel_and_packs_deterministic(self):
        report = check_tree(ROOT)
        self.assertTrue(report["clean"], f"violations: {report['violations']}")
        self.assertGreater(report["files_scanned"], 3)


if __name__ == "__main__":
    unittest.main()
