"""core.py — Offline Travel Kit Builder domain core (pure, testable)."""
import math

# Standard kit: (item id, category, size MB, required-when flag or "always")
STANDARD_KIT = [
    ("offline-map-city", "maps", 240, "always"),
    ("offline-map-region", "maps", 380, "long"),
    ("saved-places", "maps", 2, "always"),
    ("phrase-pack", "translations", 18, "abroad"),
    ("translator-offline", "translations", 120, "abroad"),
    ("passport-scan", "documents", 4, "abroad"),
    ("insurance-doc", "documents", 2, "abroad"),
    ("bookings-pdf", "documents", 3, "always"),
    ("emergency-contacts", "documents", 1, "always"),
    ("cash-local", "money", 0, "always"),
    ("card-backup", "money", 0, "always"),
    ("bank-app-offline", "money", 0, "long"),
    ("meds-list", "health", 1, "always"),
    ("first-aid", "health", 0, "hiking"),
    ("vaccination-card", "health", 2, "abroad"),
    ("power-bank", "power", 0, "always"),
    ("cables", "power", 0, "always"),
    ("adapter", "power", 0, "abroad"),
    ("driving-license", "documents", 1, "driving"),
    ("trail-map", "maps", 90, "hiking"),
    ("headlamp", "power", 0, "hiking"),
]
CATEGORIES = ["maps", "translations", "documents", "money", "health", "power"]


def required_items(days, abroad, driving, hiking):
    flags = {"always": True, "abroad": bool(abroad), "driving": bool(driving),
             "hiking": bool(hiking), "long": days >= 5}
    return [(i, c, s) for (i, c, s, when) in STANDARD_KIT if flags[when]]


def analyze(data):
    """data: {days, abroad, driving, hiking, items?[{name,category,sizeMb,ready}], readyPct?}"""
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    days = int(data.get("days", 1))
    if days < 1:
        raise ValueError("days must be >= 1")
    req = required_items(days, data.get("abroad"), data.get("driving"), data.get("hiking"))
    provided = {i.get("name"): i for i in data.get("items", []) if isinstance(i, dict)}
    ready_pct = data.get("readyPct")
    items = []
    for idx, (name, cat, size) in enumerate(req):
        if name in provided:
            ready = bool(provided[name].get("ready"))
            size = float(provided[name].get("sizeMb", size))
        elif ready_pct is not None:
            ready = idx < round(len(req) * float(ready_pct) / 100)
        else:
            ready = False
        items.append({"name": name, "category": cat, "sizeMb": size, "ready": ready})
    # extra provided items count too
    known = {i["name"] for i in items}
    for name, i in provided.items():
        if name not in known and i.get("category") in CATEGORIES:
            items.append({"name": name, "category": i["category"],
                          "sizeMb": float(i.get("sizeMb", 0)), "ready": bool(i.get("ready"))})
    categories = []
    for cat in CATEGORIES:
        sub = [i for i in items if i["category"] == cat]
        ready_n = sum(1 for i in sub if i["ready"])
        categories.append({"name": cat, "ready": ready_n, "total": len(sub),
                           "pct": round(100 * ready_n / len(sub)) if sub else 100})
    missing = [i["name"] for i in items if not i["ready"]]
    total_mb = round(sum(i["sizeMb"] for i in items))
    pending_mb = sum(i["sizeMb"] for i in items if not i["ready"])
    readiness = round(100 * (len(items) - len(missing)) / len(items)) if items else 100
    notes = [{"code": "note_done" if not missing else "note_airplane", "value": ""}]
    return {
        "days": days, "readiness": readiness, "categories": categories,
        "missing": missing, "items": items, "totalMb": total_mb,
        "downloadMinutes": math.ceil(pending_mb / 30), "notes": notes,
        "chart": [{"label": c["name"], "value": c["pct"]} for c in categories],
    }


DEMO = {"days": 7, "abroad": True, "driving": False, "hiking": True, "items": [
    {"name": "offline-map-city", "category": "maps", "sizeMb": 240, "ready": True},
    {"name": "saved-places", "category": "maps", "sizeMb": 2, "ready": True},
    {"name": "phrase-pack", "category": "translations", "sizeMb": 18, "ready": True},
    {"name": "passport-scan", "category": "documents", "sizeMb": 4, "ready": True},
    {"name": "bookings-pdf", "category": "documents", "sizeMb": 3, "ready": True},
    {"name": "emergency-contacts", "category": "documents", "sizeMb": 1, "ready": True},
    {"name": "cash-local", "category": "money", "sizeMb": 0, "ready": True},
    {"name": "card-backup", "category": "money", "sizeMb": 0, "ready": True},
    {"name": "meds-list", "category": "health", "sizeMb": 1, "ready": True},
    {"name": "power-bank", "category": "power", "sizeMb": 0, "ready": True},
    {"name": "cables", "category": "power", "sizeMb": 0, "ready": True},
    {"name": "adapter", "category": "power", "sizeMb": 0, "ready": True},
]}


def demo_analysis():
    return analyze(DEMO)


def demo_summary(lang="en"):
    d = demo_analysis()
    head = {"en": "Offline Travel Kit Builder", "pt": "Montador de Kit de Viagem Offline",
            "es": "Armador de Kit de Viaje sin Conexión"}.get(lang, "Offline Travel Kit Builder")
    return (f"ARA 1886 {head} — demo (2026-12-18)\n"
            f"readiness={d['readiness']}% missing={len(d['missing'])} "
            f"totalMb={d['totalMb']} downloadMinutes={d['downloadMinutes']}")
