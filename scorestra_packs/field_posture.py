#!/usr/bin/env python3
"""FieldPosturePack — precision-ag plot posture (2-D rule ladder).

source_project: github.com/sadpig70/FieldRoot

FieldRoot classifies each plot by TWO variables: risk score OR cloud dependence (either
crossing a threshold isolates the plot). Not a single-score band, so it uses Scorestra's
rule-ladder mode with `any`. This pack reproduces FieldRoot.routing.plot_posture verbatim
(risk_score in [0,100], cloud_dependence in [0,1] are produced by the meta layer).
"""

MANIFEST = {
    "name": "field-posture", "version": "1.0",
    "rules": [
        {"tier": "isolated", "any": [
            {"factor": "risk_score", "op": ">=", "value": 55.0},
            {"factor": "cloud_dependence", "op": ">=", "value": 0.67}]},
        {"tier": "thin_root", "any": [
            {"factor": "risk_score", "op": ">=", "value": 28.0},
            {"factor": "cloud_dependence", "op": ">=", "value": 0.34}]},
        {"tier": "rooted", "all": []},
    ],
    "item_schema": "schemas/item-field.schema.json",
    "source_project": "github.com/sadpig70/FieldRoot",
}


def _plot(pid, risk_score, cloud_dependence):
    return {"id": pid, "risk_score": risk_score, "cloud_dependence": cloud_dependence}


SAMPLES = {
    "assess": {"items": [
        _plot("north-40", 70.0, 0.2),   # risk>=55 -> isolated
        _plot("south-20", 30.0, 0.1),   # risk>=28 -> thin_root
        _plot("greenhouse", 10.0, 0.9),  # cloud>=0.67 -> isolated
        _plot("bench", 5.0, 0.1),       # else -> rooted
    ]},
}
