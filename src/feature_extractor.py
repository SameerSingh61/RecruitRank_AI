from typing import Dict, List

from .config import (
    CAREER_EVIDENCE_TERMS,
    CAREER_DEPTH_CATEGORIES,
    CORE_RETRIEVAL_TERMS,
    NON_CORE_AI_TERMS,
    PRODUCTION_TERMS,
    SKILL_TERMS,
)


def terms_present(text: str, terms: List[str]) -> List[str]:
    return sorted({term for term in terms if term in text})


def career_depth_matches(career_text: str) -> Dict[str, List[str]]:
    return {category: terms_present(career_text, terms) for category, terms in CAREER_DEPTH_CATEGORIES.items()}


def extract_features(meta: Dict) -> Dict:
    text = meta["text"]
    career_text = meta["career_text"]
    skills_text = meta["skills_text"]

    matched_skills = terms_present(" ".join([skills_text, text]), SKILL_TERMS)
    career_evidence = terms_present(career_text, CAREER_EVIDENCE_TERMS)
    retrieval_evidence = terms_present(career_text, CORE_RETRIEVAL_TERMS)
    production_evidence = terms_present(career_text, PRODUCTION_TERMS)
    non_core_ai = terms_present(text, NON_CORE_AI_TERMS)
    depth_matches = career_depth_matches(career_text)
    depth_categories = [category for category, matches in depth_matches.items() if matches]

    return {
        **meta,
        "matched_skills": matched_skills,
        "matched_career_evidence": career_evidence,
        "retrieval_evidence": retrieval_evidence,
        "production_evidence": production_evidence,
        "career_depth_matches": depth_matches,
        "career_depth_categories": depth_categories,
        "non_core_ai_terms": non_core_ai,
    }
