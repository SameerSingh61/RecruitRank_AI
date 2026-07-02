# RecruitRank AI Approach

## What We Solved

We built a ranking engine for a narrow Senior AI Engineer profile: someone who can own retrieval, ranking, candidate-job matching, embeddings, LLM/RAG systems, and production evaluation at a fast-moving AI-native recruiting company.

## Why Simple Keyword Matching Fails

The dataset contains profiles with many AI buzzwords but weak or unrelated career history. A marketing or operations profile with "LLM" and "RAG" in skills is not a better fit than an engineer who has shipped recommendation or search systems in production. The ranker therefore scores career evidence separately and gives it more influence than a raw skill list.

## Hybrid Semantic and Rule Scoring

The system uses semantic similarity between the job description and each candidate profile, but it does not stop there. The default semantic backend creates local dense embeddings using TF-IDF plus TruncatedSVD latent semantic analysis, then compares candidate and JD vectors with cosine similarity. It also scores:

- Matched AI/search/retrieval skills.
- Production career evidence such as built, deployed, shipped, scaled, monitored, A/B tested, and evaluated.
- Retrieval/ranking/recommendation evidence.
- Career-depth coverage across semantic retrieval, ranking/evaluation, recommendation systems, RAG/LLM, production operations, and ownership.
- Experience fit for the 5-9 year target band.
- Current title fit.
- Location or relocation fit.
- Redrob behavioral signals.

This makes the ranker explainable and robust under CPU-only constraints.

## Behavioral Signals

Redrob signals are used as a recruitability layer. Open-to-work status, recent activity, recruiter response rate, response time, notice period, relocation willingness, verification, GitHub activity, and LinkedIn connection all contribute to the behavioral score. These signals prevent perfect-on-paper but unreachable candidates from dominating the top ranks.

## Red Flag Detection

Candidates are penalized, not blindly removed, for:

- AI keyword stuffing without career evidence.
- Non-technical titles with AI-heavy skill lists.
- Too little experience for a senior role.
- LLM/RAG/vector skills unsupported by work history.
- Entirely consulting/services career history.
- AI experience skewed toward CV/speech/robotics without NLP or IR.
- Long notice periods, low response rates, inactivity, or weak verification.
- Repeated copy-pasted career descriptions that look like honeypot or fabricated profile patterns.
- Broad AI skill lists without matching career-depth categories.

## Final Ranking

Every candidate receives component scores between 0 and 1. The final hybrid score applies the configured weighted formula and subtracts a red flag penalty. The top 300 are saved for inspection, and the top 100 are written to the final submission format with concise fact-based reasoning.

Each run also writes `outputs/run_summary.json`, which records the semantic backend, score weights, parsed job requirements, runtime, and top-10 audit details.

## Future Improvements

- Train a lightweight learning-to-rank model from labeled recruiter feedback.
- Add a local cross-encoder for only the top 500 candidates if compute allows.
- Build richer tenure and company-type features.
- Detect title-chasing using job duration and career trajectory.
- Calibrate behavioral signals against actual interview and offer outcomes.
