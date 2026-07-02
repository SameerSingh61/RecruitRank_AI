from typing import Dict, List


def _short_list(items: List[str], limit: int = 4) -> str:
    aliases = {
        "embedding": "embeddings",
        "recommendation": "recommendation systems",
        "recommender": "recommendation systems",
        "ranking": "ranking systems",
        "retrieval": "retrieval systems",
        "llm": "LLM",
        "rag": "RAG",
        "semantic search": "semantic search",
        "vector search": "vector search",
    }
    seen = []
    for item in items:
        normalized = aliases.get(str(item).lower(), str(item))
        if normalized not in seen:
            seen.append(normalized)
    return ", ".join(seen[:limit])


def generate_reasoning(row: Dict, rank: int) -> str:
    title = row.get("title") or "Candidate"
    years = float(row.get("years_of_experience", 0) or 0)
    location = row.get("location") or "location not listed"
    skills = row.get("matched_skills", []) or []
    retrieval = row.get("retrieval_evidence", []) or []
    production = row.get("production_evidence", []) or []
    depth_categories = row.get("career_depth_categories", []) or []
    signals = row.get("redrob_signals", {}) or {}
    red_flags = row.get("red_flags", []) or []

    parts = [f"{title} with {years:.1f} years of experience in {location}"]
    if retrieval:
        parts.append(f"career evidence includes {_short_list(retrieval, 3)}")
    elif production:
        parts.append(f"production evidence includes {_short_list(production, 3)}")
    if depth_categories and rank <= 50:
        pretty = [c.replace("_", " ") for c in depth_categories[:3]]
        parts.append(f"career depth covers {_short_list(pretty, 3)}")
    if skills:
        parts.append(f"matched skills include {_short_list(skills, 5)}")

    response_rate = signals.get("recruiter_response_rate")
    notice = signals.get("notice_period_days")
    behavior_bits = []
    if signals.get("open_to_work_flag"):
        behavior_bits.append("open to work")
    if response_rate is not None:
        behavior_bits.append(f"{float(response_rate):.0%} recruiter response rate")
    if notice is not None:
        behavior_bits.append(f"{int(notice)} day notice")
    if behavior_bits:
        parts.append("; ".join(behavior_bits))

    if red_flags and rank > 30:
        parts.append(f"concern: {red_flags[0].lower()}")
    elif red_flags and rank <= 30:
        parts.append(f"minor concern: {red_flags[0].lower()}")

    return ". ".join(parts) + "."
