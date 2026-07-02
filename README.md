# RecruitRank AI

RecruitRank AI is a hybrid semantic candidate ranking engine for the Redrob Data & AI Challenge. It reads the released Senior AI Engineer job description, scores the candidate pool, and writes a validated top-100 CSV submission.

Repository: [RecruitRank_AI](https://github.com/SameerSingh61/RecruitRank_AI)

Sandbox: [Google Colab demo](https://colab.research.google.com/drive/16ewNITqWZTYGRcfUSjyYO7Lzm5N-WuKq?usp=sharing)

## Problem Statement

The challenge is not to find candidates with the most AI keywords. The goal is to rank candidates the way a strong recruiter would: reward real production evidence in retrieval, ranking, embeddings, LLM/RAG, Python, evaluation, and product engineering, while down-weighting weak career history, inactive profiles, long notice periods, and suspicious keyword-heavy profiles.

## Solution Overview

The pipeline combines:

- Structured candidate loading from the released JSONL pool.
- DOCX parsing for the job description and challenge documents.
- Rich profile text built from profile, career history, skills, education, certifications, languages, and Redrob signals.
- Local semantic embeddings using TF-IDF + TruncatedSVD latent semantic analysis.
- Career evidence scoring for retrieval, vector search, ranking systems, recommendation systems, embeddings, production ML, and LLM/RAG systems.
- Skill, experience, title, behavioral, and location scoring.
- Red flag penalties for buzzword-only profiles, weak career support, non-technical titles, junior profiles, inactive candidates, low response rate, long notice period, and honeypot-like repeated career descriptions.
- Concise reasoning for every submitted candidate.

## Architecture

```mermaid
flowchart TD
    A[Released Hackathon Data] --> B[Data Loading]
    B --> C[Job Description Parser]
    B --> D[Candidate Profile Builder]
    C --> E[Feature Extraction]
    D --> E

    E --> F[Semantic Scoring<br/>TF-IDF + TruncatedSVD LSA]
    E --> G[Career Evidence Scoring<br/>Retrieval, Ranking, RAG, Production ML]
    E --> H[Skill, Experience, Title Scoring]
    E --> I[Behavioral Signal Scoring<br/>Activity, Response, Notice, Verification]
    E --> J[Location Fit Scoring]
    E --> K[Red Flag Detection<br/>Buzzwords, Weak History, Honeypot-like Patterns]

    F --> L[Hybrid Weighted Ranker]
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L

    L --> M[Optional LLM Re-ranking Hook<br/>Disabled by Default]
    M --> N[Reasoning Generator]
    N --> O[Top 300 Audit Output]
    N --> P[Final Top 100 CSV]
    P --> Q[Validation Script]
```

The optional LLM hook is disabled by default. The final challenge run should use the local CPU-only path with no external API calls.

## Scoring Formula

```text
final_score =
0.22 * semantic_score
+ 0.35 * career_score
+ 0.16 * skill_score
+ 0.10 * experience_score
+ 0.06 * title_score
+ 0.07 * behavioral_score
+ 0.04 * location_score
- red_flag_penalty
```

Weights are configurable in `src/config.py`.

## Requirements

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The default backend is `lsa`, which is deterministic, CPU-friendly, and does not require network access or model downloads during ranking. `python-docx` and `sentence-transformers` are optional in practice because the project includes DOCX fallbacks and uses local LSA by default.

## Full Submission Run

Use this path to regenerate the official top-100 output from the full released candidate pool:

```bash
python main.py
```

Outputs:

- `outputs/top_300_candidates.csv`
- `outputs/final_submission.csv`
- `outputs/run_summary.json`

Validate the official CSV:

```bash
python data/validate_submission.py outputs/final_submission.csv
```

The official CSV has exactly:

```text
candidate_id,rank,score,reasoning
```

For portal upload, keep `outputs/final_submission.csv` locally as the generated artifact, then copy it to your registered participant/team ID filename:

```bash
cp outputs/final_submission.csv team_xxx.csv
python data/validate_submission.py team_xxx.csv
```

Replace `team_xxx.csv` with the actual registered participant or team ID filename required by the portal.

## Portal Output

The official challenge specification defines the ranked output as a CSV file, and `outputs/final_submission.csv` is the validated source of truth. If the portal upload field asks for XLSX, convert the same validated CSV without changing the ranking:

```bash
python -c "import pandas as pd; pd.read_csv('outputs/final_submission.csv').to_excel('final_submission.xlsx', index=False)"
```

Upload `final_submission.xlsx` only when the portal explicitly requires spreadsheet/XLSX format. Otherwise, upload the registered team/participant CSV.

## Colab Sandbox

The recommended sandbox is a simple Google Colab notebook. The sandbox should prove that the code runs end to end without requiring a UI.

Suggested Colab cells:

```bash
!git clone https://github.com/SameerSingh61/RecruitRank_AI.git
%cd RecruitRank_AI
!pip install -r requirements.txt
!python main.py --sample
```

Inspect the sandbox output:

```python
import pandas as pd

df = pd.read_csv("outputs/sandbox_ranked_candidates.csv")
df.head(10)
```

Sample mode uses `data/sample_candidates.json` and writes separate demo outputs:

- `outputs/sandbox_top_candidates.csv`
- `outputs/sandbox_ranked_candidates.csv`
- `outputs/sandbox_run_summary.json`

Sample mode is only for the sandbox demo. It does not replace the official full-data run and should not be uploaded as the final submission.

## Submission Checklist

- GitHub repo with clean, complete, working code.
- Deck/PDF explaining the architecture, ranking logic, red flags, runtime, and why this is not keyword matching.
- Official ranked CSV kept as `outputs/final_submission.csv` and validated locally.
- Ranked portal file uploaded as the registered participant/team ID CSV, or as `final_submission.xlsx` if the portal field requires XLSX.
- Sandbox link, preferably Colab, showing `python main.py --sample`.
- Root metadata file included as `submission_metadata.yaml`.
- No Streamlit dependency required.
- No network/API calls during the official ranking step.
- Optional LLM reranking left disabled for the final challenge run.

## Semantic Backends

Default:

```bash
python main.py
```

Optional local alternatives:

```bash
SEMANTIC_BACKEND=tfidf python main.py
SEMANTIC_BACKEND=sentence-transformers python main.py
```

Use `sentence-transformers` only when the package and model are already installed or cached locally. It is intentionally not part of the default `requirements.txt` because the official submission path should be CPU-only, deterministic, and should not rely on model downloads during reproduction.

## Why This Beats Keyword Matching

Keyword matching over-ranks candidates who list trendy AI terms without proof. RecruitRank AI separates skill claims from career evidence and heavily rewards profiles that actually shipped retrieval, ranking, recommendation, embeddings, or production ML systems. It also uses Redrob behavioral signals so a perfect-on-paper but inactive or unreachable profile is not treated as equally hireable.
