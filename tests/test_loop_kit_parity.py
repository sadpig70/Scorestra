#!/usr/bin/env python3
"""Parity anchor: scorestra loop-kit vs the real LoopKit tiering.

Skips when LoopKit source is not importable (independent repo).
Point LOOPKIT_SRC at its src dir, e.g. LOOPKIT_SRC=D:/IdeaFirst/loopkit/src
"""

import os
import sys
import unittest

from scorestra_core.assess import score, classify
from scorestra_packs.loader import load_packs


def _load():
    cands = [os.environ.get("LOOPKIT_SRC"), "D:/IdeaFirst/loopkit/src",
             os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "loopkit", "src")]
    for c in cands:
        if c and os.path.isdir(c) and c not in sys.path:
            sys.path.insert(0, c)
    try:
        from loopkit.tiering import required_tier
        return required_tier
    except Exception:
        return None


_REQUIRED_TIER = _load()


@unittest.skipUnless(_REQUIRED_TIER is not None, "LoopKit source not importable")
class TestLoopKitParity(unittest.TestCase):
    def setUp(self):
        self.pack = load_packs()["packs"]["loop-kit"]

    def test_weights_and_tiers_match_source(self):
        w, b = self.pack["weights"], self.pack["bands"]
        for impact, autonomy, frequency in [
            (0.9, 0.8, 1.0), (0.4, 0.3, 0.5), (0.1, 0.1, 0.2), (0.5, 0.5, 0.5), (1.0, 1.0, 1.0)
        ]:
            item = {"impact": impact, "autonomy": autonomy, "frequency": frequency}
            with self.subTest(item=item):
                s = score(item, w)
                self.assertAlmostEqual(s, round(0.5 * impact + 0.3 * autonomy + 0.2 * frequency, 6), places=6)
                self.assertEqual(classify(s, b), _REQUIRED_TIER(s)["name"])


if __name__ == "__main__":
    unittest.main()
