from datetime import date, datetime
from typing import Dict

from .config import REFERENCE_DATE
from .rule_scorer import clamp


def _days_since(value: str) -> int:
    try:
        ref = datetime.strptime(REFERENCE_DATE, "%Y-%m-%d").date()
        dt = datetime.strptime(value[:10], "%Y-%m-%d").date()
        return max((ref - dt).days, 0)
    except Exception:
        return 365


def score_behavior(candidate: Dict) -> float:
    s = candidate.get("redrob_signals", {}) or {}
    days_inactive = _days_since(str(s.get("last_active_date", "")))

    recency = 1.0 if days_inactive <= 14 else 0.85 if days_inactive <= 45 else 0.55 if days_inactive <= 120 else 0.20
    response_rate = float(s.get("recruiter_response_rate", 0) or 0)
    avg_hours = float(s.get("avg_response_time_hours", 999) or 999)
    response_time = 1.0 if avg_hours <= 24 else 0.75 if avg_hours <= 72 else 0.45 if avg_hours <= 168 else 0.15
    notice = int(s.get("notice_period_days", 180) or 180)
    notice_score = 1.0 if notice <= 30 else 0.75 if notice <= 60 else 0.45 if notice <= 90 else 0.15
    github = float(s.get("github_activity_score", -1) or -1)
    github_score = 0.45 if github < 0 else min(github / 100.0, 1.0)

    bool_score = (
        0.20 * float(bool(s.get("open_to_work_flag", False)))
        + 0.12 * float(bool(s.get("willing_to_relocate", False)))
        + 0.12 * float(bool(s.get("verified_email", False)))
        + 0.12 * float(bool(s.get("verified_phone", False)))
        + 0.08 * float(bool(s.get("linkedin_connected", False)))
    )

    score = (
        0.20 * recency
        + 0.22 * response_rate
        + 0.13 * response_time
        + 0.13 * notice_score
        + 0.10 * github_score
        + bool_score
    )
    return clamp(score)


def days_inactive(candidate: Dict) -> int:
    return _days_since(str((candidate.get("redrob_signals", {}) or {}).get("last_active_date", "")))
