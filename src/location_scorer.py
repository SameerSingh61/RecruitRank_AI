from typing import Dict

from .config import PREFERRED_LOCATIONS


def score_location(row: Dict) -> float:
    loc = str(row.get("location", "")).lower()
    country = str(row.get("country", "")).lower()
    willing = bool((row.get("redrob_signals", {}) or {}).get("willing_to_relocate", False))
    if any(preferred in loc for preferred in PREFERRED_LOCATIONS):
        return 1.0
    if "india" in country and willing:
        return 0.78
    if "india" in country:
        return 0.45
    return 0.30 if willing else 0.08
