#!/usr/bin/env python3
"""DetourPosturePack — supply-chain detour promise posture (2-D rule ladder).

source_project: github.com/sadpig70/DetourDesk

DetourDesk classifies each customer promise under a detour by TWO variables: schedule
delay-vs-buffer AND supplier reliability. That is not a single-score band, so it uses
Scorestra's rule-ladder mode (a strict superset of score->band). This pack reproduces
DetourDesk.simulation._posture verbatim as a rule ladder (delay_delta / buffer_days /
reliability are computed by the meta layer and carried per promise).
"""

MANIFEST = {
    "name": "detour-posture", "version": "1.0",
    "rules": [
        {"tier": "keeps_promise", "all": [
            {"factor": "delay_delta", "op": "<=", "value": {"factor": "buffer_days"}},
            {"factor": "reliability", "op": ">=", "value": 0.75}]},
        {"tier": "strained", "all": [
            {"factor": "delay_delta", "op": "<=", "value": {"factor": "buffer_days", "offset": 2.0}},
            {"factor": "reliability", "op": ">=", "value": 0.55}]},
        {"tier": "promise_at_risk", "all": []},
    ],
    "item_schema": "schemas/item-detour.schema.json",
    "source_project": "github.com/sadpig70/DetourDesk",
}


def _promise(pid, delay_delta, buffer_days, reliability):
    return {"id": pid, "delay_delta": delay_delta, "buffer_days": buffer_days, "reliability": reliability}


SAMPLES = {
    "assess": {"items": [
        _promise("med-device", 1.0, 3.0, 0.9),    # 1<=3 & 0.9>=0.75 -> keeps_promise
        _promise("ev-assembler", 6.0, 5.0, 0.6),   # 6<=7 & 0.6>=0.55 -> strained
        _promise("retail", 12.0, 8.0, 0.4),        # else -> promise_at_risk
    ]},
}
