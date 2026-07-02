import json
import os
from typing import Dict, List


def rerank_top_candidates(rows: List[Dict]) -> List[Dict]:
    """Optional hook for top-300 LLM reranking.

    Challenge reproduction forbids network calls during ranking, so this is disabled unless
    ENABLE_LLM_RERANK=1 and OPENAI_API_KEY are both present. The default path returns the
    hybrid ranking unchanged.
    """
    if os.getenv("ENABLE_LLM_RERANK") != "1" or not os.getenv("OPENAI_API_KEY"):
        return rows

    try:
        from openai import OpenAI  # type: ignore
    except Exception:
        print("OpenAI package unavailable; skipping optional LLM reranking.")
        return rows

    client = OpenAI()
    reranked: List[Dict] = []
    for row in rows:
        prompt = {
            "task": "Score this Senior AI Engineer candidate from 0-10.",
            "criteria": [
                "technical AI/ML fit",
                "retrieval/search/ranking evidence",
                "production engineering experience",
                "seniority fit",
                "recruitability",
                "red flags",
            ],
            "candidate": {
                "title": row.get("title"),
                "years": row.get("years_of_experience"),
                "location": row.get("location"),
                "skills": row.get("matched_skills"),
                "career_evidence": row.get("matched_career_evidence"),
                "red_flags": row.get("red_flags"),
            },
            "return_json_shape": {
                "technical_fit": "0-10",
                "career_evidence": "0-10",
                "production_experience": "0-10",
                "seniority_fit": "0-10",
                "recruitability": "0-10",
                "red_flags": "0-10",
                "final_relevance_score": "0-10",
                "reasoning": "short explanation",
            },
        }
        try:
            response = client.responses.create(
                model=os.getenv("OPENAI_RERANK_MODEL", "gpt-4.1-mini"),
                input=json.dumps(prompt),
                temperature=0,
            )
            parsed = json.loads(response.output_text)
            llm_score = float(parsed.get("final_relevance_score", 0)) / 10.0
            row = dict(row)
            row["llm_score"] = llm_score
            row["llm_reasoning"] = parsed.get("reasoning", "")
            row["final_score"] = 0.70 * float(row["final_score"]) + 0.30 * llm_score
        except Exception as exc:
            row = dict(row)
            row["llm_score"] = ""
            row["llm_reasoning"] = f"LLM rerank skipped for row: {exc}"
        reranked.append(row)
    return sorted(reranked, key=lambda r: (-round(float(r["final_score"]), 6), r["candidate_id"]))
