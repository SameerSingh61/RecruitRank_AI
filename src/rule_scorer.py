from typing import Dict

from .config import CONSULTING_COMPANIES, LOW_FIT_TITLES, SKILL_TERMS, TARGET_TITLES


PROFICIENCY_WEIGHT = {
    "beginner": 0.45,
    "intermediate": 0.65,
    "advanced": 0.85,
    "expert": 1.0,
}


IMPORTANT_SKILLS = {
    "python": 1.4,
    "machine learning": 1.2,
    "nlp": 1.25,
    "llm": 1.15,
    "rag": 1.25,
    "embeddings": 1.35,
    "vector search": 1.45,
    "semantic search": 1.5,
    "information retrieval": 1.55,
    "ranking systems": 1.55,
    "learning to rank": 1.5,
    "recommendation systems": 1.35,
    "faiss": 1.2,
    "pinecone": 1.15,
    "qdrant": 1.15,
    "milvus": 1.15,
    "weaviate": 1.15,
    "elasticsearch": 1.1,
    "pytorch": 1.0,
    "tensorflow": 0.9,
    "mlops": 1.2,
}


def clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, value))


def score_skills(candidate: Dict) -> float:
    skills = candidate.get("matched_skills", [])
    skill_objects = candidate.get("raw_skills", [])
    if not skills:
        return 0.0

    base = 0.0
    for skill in skills:
        base += IMPORTANT_SKILLS.get(skill, 0.75)

    proficiency_boost = 0.0
    for skill_obj in skill_objects:
        if not isinstance(skill_obj, dict):
            continue
        name = str(skill_obj.get("name", "")).lower()
        if any(term in name for term in SKILL_TERMS):
            proficiency_boost += PROFICIENCY_WEIGHT.get(str(skill_obj.get("proficiency", "")).lower(), 0.5)
            proficiency_boost += min(float(skill_obj.get("endorsements", 0) or 0) / 120.0, 0.25)

    return clamp((base / 18.0) + min(proficiency_boost / 20.0, 0.15))


def score_career(candidate: Dict) -> float:
    career_evidence = len(candidate.get("matched_career_evidence", []))
    retrieval_evidence = len(candidate.get("retrieval_evidence", []))
    production_evidence = len(candidate.get("production_evidence", []))
    depth_matches = candidate.get("career_depth_matches", {}) or {}
    depth_categories = candidate.get("career_depth_categories", []) or []

    category_weights = {
        "semantic_retrieval": 0.23,
        "ranking_evaluation": 0.22,
        "recommendation_systems": 0.12,
        "rag_llm": 0.14,
        "production_ops": 0.18,
        "ownership": 0.11,
    }
    score = 0.06
    for category, weight in category_weights.items():
        matches = depth_matches.get(category, []) or []
        if matches:
            score += weight * min(1.0, 0.55 + 0.15 * min(len(matches), 3))

    score += min(retrieval_evidence * 0.025, 0.10)
    score += min(production_evidence * 0.018, 0.08)
    score += min(career_evidence * 0.014, 0.08)

    career_text = candidate.get("career_text", "")
    if {"semantic_retrieval", "ranking_evaluation", "production_ops"}.issubset(set(depth_categories)):
        score += 0.08
    if {"recommendation_systems", "ranking_evaluation", "production_ops"}.issubset(set(depth_categories)):
        score += 0.04
    if {"rag_llm", "semantic_retrieval", "production_ops"}.issubset(set(depth_categories)):
        score += 0.04
    if "product" in candidate.get("current_industry", "").lower() or "software" in candidate.get("current_industry", "").lower():
        score += 0.03
    if len(depth_categories) <= 1:
        score -= 0.12
    elif len(depth_categories) == 2:
        score -= 0.05

    return clamp(score)


def score_experience(candidate: Dict) -> float:
    years = float(candidate.get("years_of_experience", 0) or 0)
    title = str(candidate.get("title", "")).lower()
    if 5 <= years <= 10:
        score = 1.0
    elif 4 <= years < 5:
        score = 0.68 + (years - 4) * 0.12
    elif 3 <= years < 4:
        score = 0.52 + (years - 3) * 0.10
    elif 10 < years <= 14:
        score = 0.78
    elif years < 3:
        score = 0.25 + years * 0.1
    else:
        score = 0.45

    if years > 10 and not any(term in title for term in ["engineer", "scientist", "ml", "ai", "data"]):
        score -= 0.25
    return clamp(score)


def score_title(candidate: Dict) -> float:
    title = str(candidate.get("title", "")).lower()
    if not title:
        return 0.15
    for target in TARGET_TITLES:
        if target in title:
            if target.startswith("senior") or target.startswith("lead") or target.startswith("staff"):
                return 1.0
            return 0.86
    if "machine learning" in title or "ml" in title or "ai" in title:
        return 0.76
    if "data scientist" in title or "data engineer" in title or "backend engineer" in title:
        return 0.58
    if any(low in title for low in LOW_FIT_TITLES):
        return 0.05
    if "engineer" in title or "scientist" in title:
        return 0.42
    return 0.18


def only_consulting_companies(candidate: Dict) -> bool:
    companies = [str(c).lower() for c in candidate.get("companies", []) if c]
    if not companies:
        return False
    return all(any(consulting in company for consulting in CONSULTING_COMPANIES) for company in companies)
