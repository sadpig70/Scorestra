#!/usr/bin/env python3
"""LoopKitPack — automation-loop exposure scoring. Parity with LoopKit's tiering.

source_project: github.com/sadpig70/LoopKit

LoopKit (deferred from BUILD_ON_PLATFORM as a "scoring/tiering machine") scores each
background automation loop by impact + autonomy + cycle frequency, then assigns a required
kit tier (full_loop/pause_ready/noticeable/ambient). That is exactly Scorestra's M15
machine: weighted factors -> graded tier. This pack expresses LoopKit's weights and tier
thresholds; the kernel does score -> classify -> aggregate. The frequency factor
normalization (cycles_per_day / horizon) is the meta layer that produces the [0,1] value.
"""

from ._base import band

MANIFEST = {
    "name": "loop-kit", "version": "1.0",
    # LoopKit.models IMPACT/AUTONOMY/FREQUENCY weights.
    "weights": {"impact": 0.5, "autonomy": 0.3, "frequency": 0.2},
    # LoopKit.models TIERS thresholds.
    "bands": [band(0.70, "full_loop"), band(0.40, "pause_ready"),
              band(0.15, "noticeable"), band(0.0, "ambient")],
    "item_schema": "schemas/item-loop.schema.json",
    "source_project": "github.com/sadpig70/LoopKit",
}


def _loop(lid, impact, autonomy, frequency):
    return {"id": lid, "impact": impact, "autonomy": autonomy, "frequency": frequency}


SAMPLES = {
    "assess": {"items": [
        _loop("payroll-bot", 0.9, 0.8, 1.0),   # 0.45+0.24+0.2 = 0.89 -> full_loop
        _loop("digest-mailer", 0.4, 0.3, 0.5),  # 0.20+0.09+0.10 = 0.39 -> noticeable
        _loop("cache-warmer", 0.1, 0.1, 0.2),   # 0.05+0.03+0.04 = 0.12 -> ambient
    ]},
}
