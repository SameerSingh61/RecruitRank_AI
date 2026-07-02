from typing import Dict, List, Tuple

from .data_loader import clean_text, safe_get


def _skill_names(candidate: Dict) -> List[str]:
    return [str(s.get("name", "")) for s in candidate.get("skills", []) if isinstance(s, dict)]


def build_candidate_profile(candidate: Dict) -> Tuple[str, Dict]:
    profile = candidate.get("profile", {}) or {}
    career_history = candidate.get("career_history", []) or []
    education = candidate.get("education", []) or []
    certifications = candidate.get("certifications", []) or []
    languages = candidate.get("languages", []) or []

    career_parts: List[str] = []
    career_descriptions: List[str] = []
    companies: List[str] = []
    titles: List[str] = []
    for job in career_history:
        if not isinstance(job, dict):
            continue
        companies.append(str(job.get("company", "")))
        titles.append(str(job.get("title", "")))
        career_descriptions.append(str(job.get("description", "")))
        career_parts.extend(
            [
                job.get("title", ""),
                job.get("company", ""),
                job.get("industry", ""),
                job.get("description", ""),
            ]
        )

    edu_parts = []
    for edu in education:
        if isinstance(edu, dict):
            edu_parts.extend([edu.get("degree", ""), edu.get("field_of_study", ""), edu.get("institution", "")])

    cert_parts = []
    for cert in certifications:
        if isinstance(cert, dict):
            cert_parts.extend([cert.get("name", ""), cert.get("issuer", "")])

    lang_parts = []
    for lang in languages:
        if isinstance(lang, dict):
            lang_parts.extend([lang.get("language", ""), lang.get("proficiency", "")])

    skills = _skill_names(candidate)
    full_text = clean_text(
        [
            profile.get("headline", ""),
            profile.get("summary", ""),
            profile.get("current_title", ""),
            profile.get("current_company", ""),
            profile.get("current_industry", ""),
            profile.get("years_of_experience", ""),
            profile.get("location", ""),
            *career_parts,
            *skills,
            *edu_parts,
            *cert_parts,
            *lang_parts,
        ]
    )

    meta = {
        "candidate_id": candidate.get("candidate_id", ""),
        "title": safe_get(candidate, "profile", "current_title", default="") or "",
        "headline": safe_get(candidate, "profile", "headline", default="") or "",
        "summary": safe_get(candidate, "profile", "summary", default="") or "",
        "years_of_experience": float(safe_get(candidate, "profile", "years_of_experience", default=0) or 0),
        "location": safe_get(candidate, "profile", "location", default="") or "",
        "country": safe_get(candidate, "profile", "country", default="") or "",
        "current_company": safe_get(candidate, "profile", "current_company", default="") or "",
        "current_industry": safe_get(candidate, "profile", "current_industry", default="") or "",
        "career_text": clean_text(career_parts),
        "skills_text": clean_text(skills),
        "skill_names": skills,
        "companies": [c for c in companies if c],
        "career_titles": [t for t in titles if t],
        "career_descriptions": [d for d in career_descriptions if d],
        "redrob_signals": candidate.get("redrob_signals", {}) or {},
        "text": full_text,
    }
    return full_text, meta
