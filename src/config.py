from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "outputs"

JOB_DESCRIPTION_PATH = DATA_DIR / "job_description.docx"
REDROB_SIGNALS_PATH = DATA_DIR / "redrob_signals_doc.docx"
SUBMISSION_SPEC_PATH = DATA_DIR / "submission_spec.docx"
CANDIDATE_SCHEMA_PATH = DATA_DIR / "candidate_schema.json"
CANDIDATES_PATH = DATA_DIR / "candidates.jsonl"
SAMPLE_CANDIDATES_PATH = DATA_DIR / "sample_candidates.json"
SAMPLE_SUBMISSION_PATH = DATA_DIR / "sample_submission.csv"

TOP_300_PATH = OUTPUT_DIR / "top_300_candidates.csv"
FINAL_SUBMISSION_PATH = OUTPUT_DIR / "final_submission.csv"
RUN_SUMMARY_PATH = OUTPUT_DIR / "run_summary.json"
SANDBOX_TOP_PATH = OUTPUT_DIR / "sandbox_top_candidates.csv"
SANDBOX_RANKED_PATH = OUTPUT_DIR / "sandbox_ranked_candidates.csv"
SANDBOX_SUMMARY_PATH = OUTPUT_DIR / "sandbox_run_summary.json"

SEMANTIC_BACKEND = "lsa"
LSA_COMPONENTS = 128

# Fixed to the public bundle release date so behavioral recency is reproducible.
REFERENCE_DATE = "2026-06-04"

WEIGHTS = {
    "semantic_score": 0.22,
    "career_score": 0.35,
    "skill_score": 0.16,
    "experience_score": 0.10,
    "title_score": 0.06,
    "behavioral_score": 0.07,
    "location_score": 0.04,
}

PREFERRED_LOCATIONS = [
    "pune",
    "noida",
    "delhi",
    "delhi ncr",
    "gurugram",
    "gurgaon",
    "bangalore",
    "bengaluru",
    "hyderabad",
    "mumbai",
]

TARGET_TITLES = [
    "senior ai engineer",
    "senior machine learning engineer",
    "machine learning engineer",
    "ml engineer",
    "applied scientist",
    "nlp engineer",
    "ai engineer",
    "data scientist",
    "research engineer",
    "lead ml engineer",
    "staff ml engineer",
]

LOW_FIT_TITLES = [
    "hr",
    "recruiter",
    "sales",
    "marketing",
    "graphic designer",
    "accountant",
    "operations manager",
    "content writer",
    "customer support",
]

CONSULTING_COMPANIES = {
    "tcs",
    "tata consultancy",
    "infosys",
    "wipro",
    "accenture",
    "cognizant",
    "capgemini",
    "hcl",
    "tech mahindra",
    "mindtree",
}

SKILL_TERMS = [
    "python",
    "machine learning",
    "deep learning",
    "nlp",
    "natural language processing",
    "llm",
    "large language model",
    "rag",
    "retrieval augmented generation",
    "embeddings",
    "embedding",
    "vector search",
    "semantic search",
    "information retrieval",
    "ranking systems",
    "ranking",
    "learning to rank",
    "recommendation systems",
    "recommender systems",
    "faiss",
    "pinecone",
    "qdrant",
    "milvus",
    "weaviate",
    "elasticsearch",
    "opensearch",
    "transformers",
    "bert",
    "fine-tuning",
    "fine tuning",
    "pytorch",
    "tensorflow",
    "mlops",
    "docker",
    "kubernetes",
    "aws",
    "gcp",
    "azure",
]

CORE_RETRIEVAL_TERMS = [
    "embedding",
    "embeddings",
    "semantic search",
    "vector search",
    "vector database",
    "retrieval",
    "information retrieval",
    "ranking",
    "learning to rank",
    "recommendation",
    "recommender",
    "search relevance",
    "hybrid search",
    "rag",
    "llm",
]

CAREER_EVIDENCE_TERMS = [
    "built",
    "deployed",
    "production",
    "scaled",
    "owned",
    "improved",
    "shipped",
    "launched",
    "designed",
    "implemented",
    "monitored",
    "a/b testing",
    "ab testing",
    "model monitoring",
    "evaluation",
    "ndcg",
    "mrr",
    "map",
    "offline benchmark",
    "online experiment",
    "embedding pipeline",
    "rag pipeline",
    "retrieval system",
    "ranking model",
    "recommendation system",
    "search system",
    "vector database",
    "mlops",
]

PRODUCTION_TERMS = [
    "production",
    "deployed",
    "shipped",
    "launched",
    "scaled",
    "on-call",
    "monitoring",
    "latency",
    "a/b",
    "ab test",
    "real-time",
    "users",
    "pipeline",
]

NON_CORE_AI_TERMS = [
    "computer vision",
    "image classification",
    "speech recognition",
    "tts",
    "robotics",
    "gan",
]

CAREER_DEPTH_CATEGORIES = {
    "semantic_retrieval": [
        "semantic search",
        "embedding-based search",
        "embedding based search",
        "dense retrieval",
        "hybrid retrieval",
        "hybrid search",
        "bm25 + dense",
        "dense vector",
        "vector recall",
        "vector retrieval",
        "faiss",
        "pinecone",
        "qdrant",
        "milvus",
        "weaviate",
        "opensearch",
        "elasticsearch bm25",
        "index refresh",
        "embedding drift",
    ],
    "ranking_evaluation": [
        "learning-to-rank",
        "learning to rank",
        "ranking pipeline",
        "ranking model",
        "re-ranker",
        "reranker",
        "re-ranking",
        "ndcg",
        "mrr",
        "recall@",
        "map",
        "offline evaluation",
        "online evaluation",
        "offline-online",
        "offline online",
        "a/b test",
        "ab test",
        "human relevance",
    ],
    "recommendation_systems": [
        "recommendation system",
        "recommendation systems",
        "recommender",
        "personalization",
        "collaborative filtering",
        "content-based ranking",
        "content based ranking",
        "discovery feed",
        "cold-start",
        "cold start",
    ],
    "rag_llm": [
        "rag-based",
        "rag based",
        "rag pipeline",
        "llm-based",
        "llm based",
        "llm application",
        "llama",
        "mistral",
        "lora",
        "qlora",
        "fine-tuned",
        "fine tuned",
        "preference pairs",
        "bento",
    ],
    "production_ops": [
        "production",
        "deployed",
        "shipped",
        "serving",
        "queries per month",
        "qps",
        "p95",
        "latency",
        "rollback",
        "monitoring",
        "drift",
        "retraining",
        "kubernetes",
        "mlflow",
        "kubeflow",
        "feature store",
        "dashboard",
        "live",
        "users",
    ],
    "ownership": [
        "owned",
        "led",
        "designed",
        "built",
        "implemented",
        "drove",
        "migrated",
        "rolled out",
        "rollout",
        "mentored",
        "architect",
    ],
}
