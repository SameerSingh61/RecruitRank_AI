import re
from typing import Dict, List

from .config import CORE_RETRIEVAL_TERMS, PREFERRED_LOCATIONS, SKILL_TERMS
from .data_loader import clean_text


def _present_terms(text: str, terms: List[str]) -> List[str]:
    clean = clean_text([text])
    return sorted({term for term in terms if term in clean})


def parse_job_description(job_text: str) -> Dict:
    clean = clean_text([job_text])
    experience_match = re.search(r"(\d+)\s*[- to]+\s*(\d+)\s*years", clean)
    experience_range = [5, 9]
    if experience_match:
        experience_range = [int(experience_match.group(1)), int(experience_match.group(2))]

    must_have = _present_terms(clean, SKILL_TERMS)
    retrieval_requirements = _present_terms(clean, CORE_RETRIEVAL_TERMS)
    preferred_locations = [loc for loc in PREFERRED_LOCATIONS if loc in clean]

    responsibilities = [
        "own candidate-job matching intelligence layer",
        "ship hybrid retrieval and ranking systems",
        "build evaluation infrastructure for ranking quality",
        "work hands-on in production Python/ML systems",
    ]

    return {
        "role": "Senior AI Engineer",
        "must_have_skills": must_have,
        "good_to_have_skills": [
            "llm fine-tuning",
            "learning to rank",
            "hr-tech",
            "marketplace products",
            "distributed systems",
            "open source ai/ml",
        ],
        "experience_range": experience_range,
        "preferred_locations": preferred_locations,
        "responsibilities": responsibilities,
        "retrieval_requirements": retrieval_requirements,
        "production_expectations": [
            "deployed retrieval/ranking systems",
            "evaluation frameworks",
            "A/B testing",
            "monitoring and index refresh",
        ],
    }
