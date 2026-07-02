import json
import time
from pathlib import Path
from typing import Dict, List

from .config import SEMANTIC_BACKEND, WEIGHTS


def write_run_summary(path: Path, job_requirements: Dict, rows: List[Dict], elapsed_seconds: float) -> None:
    top_100 = rows[:100]
    summary = {
        "generated_at_unix": int(time.time()),
        "elapsed_seconds": round(elapsed_seconds, 2),
        "semantic_backend": SEMANTIC_BACKEND,
        "weights": WEIGHTS,
        "job_requirements": job_requirements,
        "top_100_count": len(top_100),
        "top_100_average_score": round(sum(float(r["final_score"]) for r in top_100) / max(len(top_100), 1), 6),
        "top_100_average_red_flag_penalty": round(
            sum(float(r.get("red_flag_penalty", 0.0)) for r in top_100) / max(len(top_100), 1), 6
        ),
        "top_10": [
            {
                "rank": int(r["rank"]),
                "candidate_id": r["candidate_id"],
                "title": r.get("title", ""),
                "location": r.get("location", ""),
                "years_of_experience": r.get("years_of_experience", 0),
                "final_score": round(float(r["final_score"]), 6),
                "red_flags": r.get("red_flags", []),
            }
            for r in top_100[:10]
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
