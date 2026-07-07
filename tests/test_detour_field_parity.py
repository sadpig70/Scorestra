#!/usr/bin/env python3
"""Parity anchor: scorestra detour-posture / field-posture vs the real 2-D classifiers.

Skips when the source repos are not importable (independent repos). Point
DETOURDESK_SRC / FIELDROOT_SRC at their src dirs.
"""

import os
import sys
import unittest

from scorestra_core.assess import classify_by_rules
from scorestra_packs.loader import load_packs


def _add(*paths):
    for p in paths:
        if p and os.path.isdir(p) and p not in sys.path:
            sys.path.insert(0, p)


_add(os.environ.get("DETOURDESK_SRC"), "D:/IdeaFirst/detourdesk/src",
     os.environ.get("FIELDROOT_SRC"), "D:/IdeaFirst/fieldroot/src")
try:
    from detourdesk.simulation import _posture as _dd_posture
except Exception:
    _dd_posture = None
try:
    from fieldroot.routing import plot_posture as _fr_posture
except Exception:
    _fr_posture = None


@unittest.skipUnless(_dd_posture is not None, "DetourDesk source not importable")
class TestDetourParity(unittest.TestCase):
    def test_posture_matches(self):
        rules = load_packs()["packs"]["detour-posture"]["rules"]
        for delay, buf, rel in [(1, 3, 0.9), (6, 5, 0.6), (12, 8, 0.4), (3, 3, 0.75),
                                (5, 3, 0.55), (0, 0, 1.0), (3, 3, 0.5)]:
            with self.subTest(d=delay, b=buf, r=rel):
                item = {"delay_delta": delay, "buffer_days": buf, "reliability": rel}
                self.assertEqual(classify_by_rules(item, rules), _dd_posture(delay, buf, rel))


@unittest.skipUnless(_fr_posture is not None, "FieldRoot source not importable")
class TestFieldParity(unittest.TestCase):
    def test_posture_matches(self):
        rules = load_packs()["packs"]["field-posture"]["rules"]
        for risk, cloud in [(70, 0.2), (30, 0.1), (10, 0.9), (5, 0.1), (55, 0.0),
                            (28, 0.0), (0, 0.67), (0, 0.34), (27, 0.33)]:
            with self.subTest(risk=risk, cloud=cloud):
                item = {"risk_score": risk, "cloud_dependence": cloud}
                self.assertEqual(classify_by_rules(item, rules), _fr_posture(risk, cloud))


if __name__ == "__main__":
    unittest.main()
