"""Turn accounts + triggers into a ranked, explainable list."""
from __future__ import annotations

from datetime import date

from . import config


def decay(days_old: int) -> float:
    return 0.5 ** (max(days_old, 0) / config.HALF_LIFE_DAYS)


def score_account(acc: dict, triggers: list[dict], today: date) -> dict:
    mine = []
    pts = 0.0
    for t in triggers:
        if t["account"] != acc["id"]:
            continue
        age = (today - date.fromisoformat(t["date"])).days
        ref = date.fromisoformat(t.get("peak", t["date"]))
        v = config.TRIGGER_WEIGHT.get(t["type"], 0.3) * decay(abs((today - ref).days))
        pts += v
        mine.append({**t, "days_old": age, "points": round(v, 2)})

    factors = {
        "sector_fit": config.SECTOR_FIT.get(acc["sector"], 0.5),
        "timing": round(min(pts / config.TIMING_CAP, 1.0), 3),
        "season": config.SEASON.get(acc["sector"], 0.5),
        "services": round(len(acc["services"]) / len(config.SERVICES), 2),
        "proof": 1.0 if acc["lane"] == "grow" else config.SECTOR_PROOF.get(acc["sector"], 0.3),
        "access": acc["access"],
        "budget": acc["scale_band"] / 5,
    }
    parts = {k: round(factors[k] * w, 1) for k, w in config.WEIGHTS.items()}
    total = round(sum(parts.values()), 1)
    tier = next(t for cut, t in config.TIERS if total >= cut)
    top = max(mine, key=lambda t: t["points"], default=None)
    angle = config.TRIGGER_ANGLE[top["type"]] if top else "Existing client: the Q1 festive window is the reason to call."
    return {
        **acc,
        "lane_label": config.LANES[acc["lane"]],
        "sector_label": config.SECTOR_LABEL[acc["sector"]],
        "service_labels": [config.SERVICES[s] for s in acc["services"]],
        "factors": factors,
        "parts": parts,
        "score": total,
        "tier": tier,
        "angle": angle,
        "personas": config.PERSONAS[acc["lane"]],
        "fee_estimate": config.FEE_BY_SCALE[acc["scale_band"]],
        "triggers": sorted(mine, key=lambda t: t["date"], reverse=True),
    }


def rank(accounts: list[dict], triggers: list[dict], today: date) -> list[dict]:
    rows = [score_account(a, triggers, today) for a in accounts]
    rows.sort(key=lambda r: r["score"], reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows
