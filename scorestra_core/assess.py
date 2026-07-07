#!/usr/bin/env python3
"""Scorestra assessment-scoring kernel — the M15 machine.

The novel machine HELIX's Condense loop identified across the deferred cluster
(ForgeQuarantine, LoopKit, DetourDesk, FieldRoot, LazarettoStage): normalize a batch ->
per-item weighted multi-factor SCORE -> graded tier/band classification (+ priority
ranking) -> aggregate distribution. Distinct from a discrete verdict gate (Attestra),
a price (Clearstra), a route-select (Routestra), or a certify verdict (Certstra).

Pure stdlib, deterministic: `now` is injected; no clock/network/AI.
"""


def clamp(value, low=0.0, high=1.0):
    return low if value < low else high if value > high else value


def score(item, weights):
    """Weighted multi-factor score in [0, 1].

    weights: {factor_name: weight}. Each factor's value is read from item (default 0),
    coerced to float; score = clamp(sum(value * weight)). Factor values are expected in
    [0, 1] (evidence digests), so the weighted sum is clamped to the unit interval.
    """
    total = 0.0
    for factor, weight in weights.items():
        total += float(item.get(factor, 0) or 0) * float(weight)
    return round(clamp(total), 6)


def classify(value, bands):
    """Graded band classification. bands: list of {min, tier}; returns the tier of the
    highest band whose `min` <= value. Deterministic: bands are sorted by `min` desc."""
    for band in sorted(bands, key=lambda b: -float(b["min"])):
        if value >= float(band["min"]):
            return band["tier"]
    return bands[-1]["tier"] if bands else "unranked"


def assess(items, weights, bands, id_field="id", now=""):
    """Score + classify every item, then aggregate the distribution.

    Returns {count, count_by_tier, mean_score, scored (per-item), ranking (by score desc),
    top (highest-priority id), assessed_at}. Deterministic given the same inputs.
    """
    tiers = [b["tier"] for b in sorted(bands, key=lambda b: -float(b["min"]))]
    scored = []
    for item in items:
        s = score(item, weights)
        scored.append({"id": item.get(id_field, ""), "score": s, "tier": classify(s, bands)})
    count = len(scored)
    count_by_tier = {t: sum(1 for r in scored if r["tier"] == t) for t in tiers}
    mean_score = round(sum(r["score"] for r in scored) / count, 6) if count else 0.0
    # Deterministic priority ranking: score desc, then id asc.
    ranking = sorted(scored, key=lambda r: (-r["score"], str(r["id"])))
    return {
        "count": count,
        "count_by_tier": count_by_tier,
        "mean_score": mean_score,
        "scored": scored,
        "ranking": ranking,
        "top": ranking[0]["id"] if ranking else None,
        "assessed_at": now,
    }
