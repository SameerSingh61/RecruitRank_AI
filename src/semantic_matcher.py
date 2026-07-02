import os
from typing import Iterable, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from sklearn.preprocessing import minmax_scale

from .config import LSA_COMPONENTS, SEMANTIC_BACKEND


def _normalize_scores(scores: np.ndarray) -> np.ndarray:
    scores = np.asarray(scores, dtype=np.float32).ravel()
    if scores.size and scores.max() > scores.min():
        scores = minmax_scale(scores)
    return np.clip(scores, 0.0, 1.0)


def _tfidf_matrix(job_text: str, candidate_texts: List[str]):
    vectorizer = TfidfVectorizer(
        max_features=55000,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.92,
        stop_words="english",
        sublinear_tf=True,
        norm="l2",
        dtype=np.float32,
    )
    return vectorizer.fit_transform([job_text] + candidate_texts)


def _tfidf_semantic_scores(job_text: str, candidate_texts: List[str]) -> np.ndarray:
    matrix = _tfidf_matrix(job_text, candidate_texts)
    job_vec = matrix[0]
    candidate_matrix = matrix[1:]
    scores = candidate_matrix @ job_vec.T
    return _normalize_scores(scores.toarray())


def _lsa_semantic_scores(job_text: str, candidate_texts: List[str]) -> np.ndarray:
    """Create local semantic embeddings with latent semantic analysis.

    This is the default backend because it is deterministic, CPU-only, and does not
    require model downloads during challenge reproduction. It still creates dense
    candidate/JD vectors and compares them by cosine similarity, so the semantic
    layer is more flexible than exact keyword overlap.
    """
    matrix = _tfidf_matrix(job_text, candidate_texts)
    lexical_scores = (matrix[1:] @ matrix[0].T).toarray().ravel()

    max_components = max(2, min(LSA_COMPONENTS, matrix.shape[0] - 2, matrix.shape[1] - 1))
    svd = TruncatedSVD(n_components=max_components, n_iter=7, random_state=42)
    embeddings = normalize(svd.fit_transform(matrix).astype(np.float32), norm="l2")
    job_embedding = embeddings[0]
    candidate_embeddings = embeddings[1:]
    lsa_scores = candidate_embeddings @ job_embedding

    # Blend latent similarity with the lexical cosine so exact production/retrieval
    # evidence still matters when language is highly domain-specific.
    return _normalize_scores(0.70 * _normalize_scores(lsa_scores) + 0.30 * _normalize_scores(lexical_scores))


def _sentence_transformer_scores(job_text: str, candidate_texts: List[str], batch_size: int = 256) -> np.ndarray:
    from sentence_transformers import SentenceTransformer

    model_name = os.getenv("SENTENCE_TRANSFORMER_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    model = SentenceTransformer(model_name)
    job_emb = model.encode([job_text], normalize_embeddings=True)
    cand_emb = model.encode(candidate_texts, batch_size=batch_size, show_progress_bar=True, normalize_embeddings=True)
    scores = cand_emb @ job_emb[0]
    return _normalize_scores(scores)


def compute_semantic_scores(job_text: str, candidate_texts: Iterable[str]) -> np.ndarray:
    texts = list(candidate_texts)
    backend = os.getenv("SEMANTIC_BACKEND", SEMANTIC_BACKEND).lower()
    if backend in {"sentence-transformers", "sentence_transformers", "st"}:
        try:
            return _sentence_transformer_scores(job_text, texts)
        except Exception as exc:
            print(f"sentence-transformers backend unavailable ({exc}); falling back to TF-IDF.")
    if backend in {"lsa", "svd", "latent-semantic", "latent_semantic"}:
        return _lsa_semantic_scores(job_text, texts)
    return _tfidf_semantic_scores(job_text, texts)
