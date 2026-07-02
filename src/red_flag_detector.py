import re
from typing import Dict, List, Tuple

from .behavior_scorer import days_inactive
from .config import LOW_FIT_TITLES
from .rule_scorer import clamp, only_consulting_companies


def detect_red_flags(candidate: Dict) -> Tuple[float, List[str]]:
    flags: List[str] = []
    penalty = 0.0
    title = str(candidate.get("title", "")).lower()
    country = str(candidate.get("country", "")).lower()
    location = str(candidate.get("location", "")).lower()
    years = float(candidate.get("years_of_experience", 0) or 0)
    skill_count = len(candidate.get("matched_skills", []))
    retrieval_count = len(candidate.get("retrieval_evidence", []))
    production_count = len(candidate.get("production_evidence", []))
    career_score_signal = retrieval_count + production_count
    depth_categories = set(candidate.get("career_depth_categories", []) or [])
    signals = candidate.get("redrob_signals", {}) or {}
    descriptions = [
        re.sub(r"\s+", " ", str(desc).strip().lower())
        for desc in candidate.get("career_descriptions", [])
        if str(desc).strip()
    ]

    if skill_count >= 8 and career_score_signal <= 1:
        flags.append("AI keyword-heavy profile with weak career evidence")
        penalty += 0.18
    if any(low in title for low in LOW_FIT_TITLES) and skill_count >= 4:
        flags.append("Non-technical current title despite AI keywords")
        penalty += 0.20
    if years < 3:
        flags.append("Too junior for the senior role")
        penalty += 0.16
    elif years < 4:
        flags.append("Borderline junior for the senior role")
        penalty += 0.08
    if years > 14:
        flags.append("Outside target experience band")
        penalty += 0.06
    if retrieval_count == 0 and any(term in candidate.get("skills_text", "") for term in ["rag", "llm", "vector", "embedding"]):
        flags.append("Retrieval/LLM skills not supported by work history")
        penalty += 0.10
    if skill_count >= 10 and len(depth_categories) <= 2:
        flags.append("Broad AI skill list without matching career depth")
        penalty += 0.10
    if "production_ops" not in depth_categories and ("semantic_retrieval" in depth_categories or "rag_llm" in depth_categories):
        flags.append("AI/retrieval work lacks production operating evidence")
        penalty += 0.08
    if not depth_categories and skill_count >= 5:
        flags.append("Skills not supported by career history")
        penalty += 0.12
    if only_consulting_companies(candidate):
        flags.append("Career appears entirely consulting/services")
        penalty += 0.08
    if len(descriptions) >= 2 and len(set(descriptions)) < len(descriptions):
        flags.append("Repeated copy-pasted career descriptions")
        penalty += 0.20
    if len(candidate.get("non_core_ai_terms", [])) >= 2 and retrieval_count == 0:
        flags.append("AI background skews away from NLP/search/retrieval")
        penalty += 0.08
    notice = int(signals.get("notice_period_days", 0) or 0)
    response_rate = float(signals.get("recruiter_response_rate", 0) or 0)
    inactive_days = days_inactive(candidate)
    if notice > 90:
        flags.append("Very long notice period")
        penalty += 0.08
    elif notice > 60:
        flags.append("Long notice period")
        penalty += 0.04
    if response_rate < 0.15:
        flags.append("Low recruiter response rate")
        penalty += 0.10
    elif response_rate < 0.30:
        flags.append("Weak recruiter response rate")
        penalty += 0.04
    if inactive_days > 180:
        flags.append("Inactive profile")
        penalty += 0.10
    elif inactive_days > 90:
        flags.append("Stale profile activity")
        penalty += 0.05
    if not signals.get("verified_email", False) and not signals.get("verified_phone", False):
        flags.append("Weak reachability verification")
        penalty += 0.04
    if country and "india" not in country:
        flags.append("Outside India for a Pune/Noida-centered role")
        penalty += 0.16
    elif not bool(signals.get("willing_to_relocate", False)):
        preferred = ["pune", "noida", "delhi", "gurugram", "gurgaon", "bangalore", "bengaluru", "hyderabad", "mumbai"]
        if not any(city in location for city in preferred):
            flags.append("Not in a preferred city and not willing to relocate")
            penalty += 0.04

    return clamp(penalty, 0.0, 0.5), flags
