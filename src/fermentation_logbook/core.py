"""Fermentation logbook core: salt ratios, readiness windows, pH flags, tastings."""
from datetime import date

# type -> (default salt %, min days, max days at 20 C)
TYPES = {
    "sauerkraut": (2.0, 14, 35),
    "kimchi": (2.5, 5, 21),
    "brine_pickles": (3.5, 7, 21),
    "hot_sauce": (3.0, 21, 90),
    "kvass": (1.0, 2, 5),
    "escabeche": (2.5, 7, 28),
}


def salt_for(total_g, pct):
    """Grams of salt for a target percentage of total (vegetable + water) weight."""
    if total_g <= 0 or not (0 < pct <= 15):
        raise ValueError("total_g > 0 and 0 < pct <= 15 required")
    return round(total_g * pct / 100.0, 1)


def _parse_date(s, field):
    try:
        return date.fromisoformat(str(s))
    except ValueError:
        raise ValueError("invalid %s date: %r (use YYYY-MM-DD)" % (field, s))


def demo_request():
    return {
        "reference_date": "2026-12-18",
        "batches": [
            {"name": "Sauerkraut jar 1", "type": "sauerkraut", "started": "2026-11-27",
             "vegetable_g": 1200, "water_g": 0, "salt_g": 24, "temp_c": 19, "ph": 3.8,
             "tastings": [{"date": "2026-12-10", "score": 7}, {"date": "2026-12-17", "score": 8.5}]},
            {"name": "Dill pickles", "type": "brine_pickles", "started": "2026-12-08",
             "vegetable_g": 800, "water_g": 1000, "target_salt_pct": 3.5, "temp_c": 21, "ph": 4.1,
             "tastings": [{"date": "2026-12-16", "score": 8}]},
            {"name": "Kimchi batch", "type": "kimchi", "started": "2026-12-14",
             "vegetable_g": 1500, "water_g": 200, "salt_g": 42, "temp_c": 18, "tastings": []},
            {"name": "Hot sauce mash", "type": "hot_sauce", "started": "2026-10-20",
             "vegetable_g": 600, "water_g": 100, "salt_g": 21, "temp_c": 22, "ph": 3.6,
             "tastings": [{"date": "2026-11-20", "score": 9}, {"date": "2026-12-15", "score": 9.5}]},
        ],
    }


def analyze(req):
    if not isinstance(req, dict) or not req.get("batches"):
        raise ValueError("batches must be a non-empty list")
    ref = _parse_date(req.get("reference_date", "2026-12-18"), "reference_date")
    out = []
    for b in req["batches"]:
        btype = b.get("type")
        if btype not in TYPES:
            raise ValueError("unknown ferment type: %r (known: %s)" % (btype, ", ".join(sorted(TYPES))))
        default_pct, min_days, max_days = TYPES[btype]
        veg = float(b.get("vegetable_g", 0)); water = float(b.get("water_g", 0))
        total = veg + water
        if veg <= 0 or water < 0:
            raise ValueError("vegetable_g must be > 0 and water_g >= 0 (%s)" % b.get("name"))
        target_pct = float(b.get("target_salt_pct", default_pct))
        salt_needed = salt_for(total, target_pct)
        if b.get("salt_g") is not None:
            salt_g = float(b["salt_g"])
            salt_pct = round(salt_g / total * 100.0, 2)
        else:
            salt_g = salt_needed
            salt_pct = target_pct
        salt_flag = "ok" if abs(salt_pct - target_pct) <= 0.4 else ("low" if salt_pct < target_pct else "high")
        started = _parse_date(b.get("started"), "started")
        days = (ref - started).days
        if days < 0:
            raise ValueError("started is after reference_date (%s)" % b.get("name"))
        temp = float(b.get("temp_c", 20))
        if not (0 <= temp <= 40):
            raise ValueError("temp_c must be 0..40 (%s)" % b.get("name"))
        # warmer ferments faster: window scales ~2x per 10 C around 20 C
        factor = 2 ** ((20 - temp) / 10.0)
        win_min = round(min_days * factor)
        win_max = round(max_days * factor)
        status = "young" if days < win_min else ("ready" if days <= win_max else "mature")
        ph = b.get("ph")
        if ph is None:
            ph_flag = "unknown"
        elif float(ph) <= 4.6:
            ph_flag = "acidified"
        else:
            ph_flag = "caution"
        tastings = b.get("tastings") or []
        scores = [float(t["score"]) for t in tastings]
        for s in scores:
            if not (0 <= s <= 10):
                raise ValueError("tasting score must be 0..10 (%s)" % b.get("name"))
        avg = round(sum(scores) / len(scores), 2) if scores else None
        trend = None
        if len(scores) >= 2:
            trend = round(scores[-1] - scores[0], 2)
        out.append({
            "name": str(b.get("name", btype)), "type": btype, "started": str(started),
            "days": days, "temp_c": temp, "total_g": total,
            "salt_g": salt_g, "salt_pct": salt_pct, "target_salt_pct": target_pct,
            "salt_needed_g": salt_needed, "salt_flag": salt_flag,
            "window_days": [win_min, win_max], "status": status,
            "ph": ph, "ph_flag": ph_flag,
            "tastings": len(scores), "avg_score": avg, "score_trend": trend,
        })
    ready = sum(1 for b in out if b["status"] in ("ready", "mature"))
    scored = [b["avg_score"] for b in out if b["avg_score"] is not None]
    return {
        "reference_date": str(ref), "batches": out,
        "total_batches": len(out), "ready_or_mature": ready,
        "avg_score": round(sum(scored) / len(scored), 2) if scored else None,
        "caution": sum(1 for b in out if b["ph_flag"] == "caution" or b["salt_flag"] == "low"),
    }
