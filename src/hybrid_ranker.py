from typing import Dict

from .config import WEIGHTS
from .rule_scorer import clamp


def compute_final_score(row: Dict) -> float:
    weighted = sum(float(row.get(name, 0.0) or 0.0) * weight for name, weight in WEIGHTS.items())
    return clamp(weighted - float(row.get("red_flag_penalty", 0.0) or 0.0), 0.0, 1.0)
