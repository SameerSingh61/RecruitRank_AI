import argparse
import time
from pathlib import Path
from typing import Dict, Iterable, List

from tqdm import tqdm

from src.audit import write_run_summary
from src.behavior_scorer import score_behavior
from src.config import (
    CANDIDATES_PATH,
    CANDIDATE_SCHEMA_PATH,
    FINAL_SUBMISSION_PATH,
    JOB_DESCRIPTION_PATH,
    OUTPUT_DIR,
    RUN_SUMMARY_PATH,
    SAMPLE_CANDIDATES_PATH,
    SANDBOX_RANKED_PATH,
    SANDBOX_SUMMARY_PATH,
    SANDBOX_TOP_PATH,
    TOP_300_PATH,
)
from src.data_loader import load_candidates_json, load_candidates_jsonl, load_docx_text, load_json
from src.feature_extractor import extract_features
from src.hybrid_ranker import compute_final_score
from src.jd_parser import parse_job_description
from src.location_scorer import score_location
from src.llm_reranker import rerank_top_candidates
from src.profile_builder import build_candidate_profile
from src.red_flag_detector import detect_red_flags
from src.rule_scorer import score_career, score_experience, score_skills, score_title
from src.semantic_matcher import compute_semantic_scores
from src.submission_writer import prepare_ranked_rows, write_outputs


def _candidate_source(path: Path) -> Iterable[Dict]:
    if path.suffix.lower() == ".json":
        return load_candidates_json(path)
    return load_candidates_jsonl(path)


def build_feature_rows(candidate_path: Path, expected_total: int | None = 100000) -> tuple[str, Dict, List[Dict], List[str]]:
    job_text = load_docx_text(JOB_DESCRIPTION_PATH)
    job_requirements = parse_job_description(job_text)
    _ = load_json(CANDIDATE_SCHEMA_PATH)

    rows: List[Dict] = []
    texts: List[str] = []
    for candidate in tqdm(_candidate_source(candidate_path), total=expected_total, desc="Building candidate features"):
        text, meta = build_candidate_profile(candidate)
        row = extract_features(meta)
        row["raw_skills"] = candidate.get("skills", []) or []
        row["skill_score"] = score_skills(row)
        row["career_score"] = score_career(row)
        row["experience_score"] = score_experience(row)
        row["title_score"] = score_title(row)
        row["behavioral_score"] = score_behavior(row)
        row["location_score"] = score_location(row)
        row["red_flag_penalty"], row["red_flags"] = detect_red_flags(row)
        rows.append(row)
        texts.append(text)

    return job_text, job_requirements, rows, texts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run RecruitRank AI candidate ranking.")
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Run a lightweight sandbox demo on data/sample_candidates.json without overwriting the final submission.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    start = time.time()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.sample:
        candidate_path = SAMPLE_CANDIDATES_PATH
        top_path = SANDBOX_TOP_PATH
        ranked_path = SANDBOX_RANKED_PATH
        summary_path = SANDBOX_SUMMARY_PATH
        expected_total = None
        print("Running sandbox sample mode on data/sample_candidates.json")
    else:
        candidate_path = CANDIDATES_PATH
        top_path = TOP_300_PATH
        ranked_path = FINAL_SUBMISSION_PATH
        summary_path = RUN_SUMMARY_PATH
        expected_total = 100000

    job_text, job_requirements, rows, texts = build_feature_rows(candidate_path, expected_total)
    print(f"Parsed JD for role: {job_requirements['role']}")
    print("Computing semantic scores...")
    semantic_scores = compute_semantic_scores(job_text, texts)

    for row, semantic_score in zip(rows, semantic_scores):
        row["semantic_score"] = float(semantic_score)
        row["final_score"] = compute_final_score(row)

    top_300 = prepare_ranked_rows(rows)[:300]
    top_300 = rerank_top_candidates(top_300)
    top_300 = prepare_ranked_rows(top_300)

    write_outputs(top_300, top_path, ranked_path)
    elapsed = time.time() - start
    write_run_summary(summary_path, job_requirements, top_300, elapsed)
    print(f"Wrote {top_path}")
    print(f"Wrote {ranked_path}")
    print(f"Wrote {summary_path}")
    print(f"Completed in {elapsed:.1f}s")


if __name__ == "__main__":
    main()
