from pathlib import Path
from typing import Dict, List

import pandas as pd

from .reasoning_generator import generate_reasoning


TOP_COLUMNS = [
    "candidate_id",
    "rank",
    "title",
    "location",
    "years_of_experience",
    "final_score",
    "semantic_score",
    "skill_score",
    "career_score",
    "experience_score",
    "title_score",
    "behavioral_score",
    "location_score",
    "red_flag_penalty",
    "matched_skills",
    "matched_career_evidence",
    "retrieval_evidence",
    "production_evidence",
    "career_depth_categories",
    "red_flags",
    "reasoning",
]


def _csv_list(value) -> str:
    if isinstance(value, list):
        return "; ".join(str(v) for v in value)
    return "" if value is None else str(value)


def prepare_ranked_rows(rows: List[Dict]) -> List[Dict]:
    ranked = sorted(rows, key=lambda r: (-round(float(r["final_score"]), 6), r["candidate_id"]))
    for idx, row in enumerate(ranked, start=1):
        row["rank"] = idx
        row["reasoning"] = generate_reasoning(row, idx)
    return ranked


def write_outputs(rows: List[Dict], top_300_path: Path, final_path: Path) -> None:
    top_300_path.parent.mkdir(parents=True, exist_ok=True)
    final_path.parent.mkdir(parents=True, exist_ok=True)

    top_rows = prepare_ranked_rows(rows)[:300]
    top_df = pd.DataFrame(top_rows)
    for col in [
        "matched_skills",
        "matched_career_evidence",
        "retrieval_evidence",
        "production_evidence",
        "career_depth_categories",
        "red_flags",
    ]:
        if col in top_df:
            top_df[col] = top_df[col].apply(_csv_list)
    top_df["final_score"] = top_df["final_score"].astype(float).round(6)
    available = [col for col in TOP_COLUMNS if col in top_df.columns]
    top_df[available].to_csv(top_300_path, index=False)

    final_df = top_df.head(100).copy()
    final_df = final_df[["candidate_id", "rank", "final_score", "reasoning"]]
    final_df = final_df.rename(columns={"final_score": "score"})
    final_df["score"] = final_df["score"].map(lambda x: f"{float(x):.6f}")
    final_df.to_csv(final_path, index=False)
