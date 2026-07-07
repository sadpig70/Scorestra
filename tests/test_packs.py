#!/usr/bin/env python3
"""Scorestra packs — registry load + assess run over the reference pack."""

import unittest

from scorestra_packs.loader import load_packs, run_assess

EXPECTED = {"pqc-exposure", "loop-kit", "lazaretto-risk", "detour-posture", "field-posture"}


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.reg = load_packs()

    def test_all_packs_loaded(self):
        self.assertEqual(set(self.reg["packs"]), EXPECTED)

    def test_no_errors_or_drops(self):
        self.assertEqual(self.reg["errors"], [])
        self.assertEqual(self.reg["dropped"], [])

    def test_source_projects_tagged(self):
        for p in self.reg["packs"].values():
            self.assertTrue(p["source_project"].startswith("github.com/sadpig70/"))


class TestPqcExposureAssess(unittest.TestCase):
    def setUp(self):
        self.pack = load_packs()["packs"]["pqc-exposure"]

    def test_sample_tiers(self):
        r = run_assess(self.pack, self.pack["samples"]["assess"], now="T")
        by_id = {s["id"]: s for s in r["scored"]}
        self.assertEqual(by_id["root-ca-hsm"]["tier"], "urgent")
        self.assertAlmostEqual(by_id["root-ca-hsm"]["score"], 0.782, places=6)
        self.assertEqual(by_id["tls-gateway"]["tier"], "monitor")
        self.assertEqual(by_id["aes-store"]["tier"], "archive")
        self.assertEqual(r["top"], "root-ca-hsm")
        self.assertEqual(r["count_by_tier"], {"urgent": 1, "high": 0, "monitor": 1, "archive": 1})


if __name__ == "__main__":
    unittest.main()
