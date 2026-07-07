#!/usr/bin/env python3
"""PqcExposurePack — reference scoring pack. Parity with ForgeQuarantine's exposure score.

source_project: github.com/sadpig70/ForgeQuarantine

ForgeQuarantine (deferred from BUILD_ON_PLATFORM as a "scoring/ledger machine") is the
reference for Scorestra's M15 machine. Its per-asset exposure score is a weighted sum of
six [0,1] factors, classified into a priority band (urgent/high/monitor/archive). This
pack expresses exactly that as Scorestra data: the six weights and the four bands. The
kernel (scorestra_core.assess) does score -> classify -> aggregate; ForgeQuarantine's
inner factor derivations (crypto_risk, criticality_weight, ...) are the meta layer that
*produces* the factor values, outside the deterministic scoring boundary.
"""

from ._base import band

MANIFEST = {
    "name": "pqc-exposure", "version": "1.0",
    # ForgeQuarantine.compiler.compile_records score weights (six [0,1] factors).
    "weights": {
        "crypto_risk": 0.30,
        "criticality": 0.20,
        "service_overlap": 0.16,
        "update_friction": 0.14,
        "qualification": 0.10,
        "gap_pressure": 0.10,
    },
    # ForgeQuarantine._priority thresholds.
    "bands": [band(0.76, "urgent"), band(0.58, "high"), band(0.35, "monitor"), band(0.0, "archive")],
    "item_schema": "schemas/item-pqc.schema.json",
    "source_project": "github.com/sadpig70/ForgeQuarantine",
}


def _asset(aid, crypto_risk, criticality, service_overlap=0.0, update_friction=0.0,
           qualification=0.0, gap_pressure=0.0):
    return {"id": aid, "crypto_risk": crypto_risk, "criticality": criticality,
            "service_overlap": service_overlap, "update_friction": update_friction,
            "qualification": qualification, "gap_pressure": gap_pressure}


SAMPLES = {
    "assess": {"items": [
        # 0.30+0.18+0.08+0.112+0.06+0.05 = 0.782 -> urgent
        _asset("root-ca-hsm", 1.0, 0.9, 0.5, 0.8, 0.6, 0.5),
        # 0.30+0.10+0.032+0.028+0.04+0.02 = 0.520 -> monitor
        _asset("tls-gateway", 1.0, 0.5, 0.2, 0.2, 0.4, 0.2),
        # 0.0+0.06+0+0.014+0.02+0 = 0.094 -> archive
        _asset("aes-store", 0.0, 0.3, 0.0, 0.1, 0.2, 0.0),
    ]},
}
