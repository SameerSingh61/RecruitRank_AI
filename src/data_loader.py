import json
import re
from pathlib import Path
from typing import Dict, Generator, Iterable, List
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def load_json(path: Path) -> Dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_candidates_jsonl(path: Path) -> Generator[Dict, None, None]:
    with path.open("r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc


def load_candidates_json(path: Path) -> Generator[Dict, None, None]:
    candidates = load_json(path)
    if not isinstance(candidates, list):
        raise ValueError(f"Expected a list of candidates in {path}")
    for candidate in candidates:
        if isinstance(candidate, dict):
            yield candidate


def _docx_text_with_zip(path: Path) -> str:
    with ZipFile(path) as docx:
        xml = docx.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: List[str] = []
    for para in root.findall(".//w:p", ns):
        text = "".join(t.text or "" for t in para.findall(".//w:t", ns)).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


def load_docx_text(path: Path) -> str:
    try:
        from docx import Document  # type: ignore

        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except Exception:
        return _docx_text_with_zip(path)


def clean_text(parts: Iterable[object]) -> str:
    raw = " ".join(str(part) for part in parts if part not in (None, "", []))
    raw = raw.lower()
    raw = re.sub(r"[^a-z0-9+#./ -]+", " ", raw)
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw


def safe_get(mapping: Dict, *keys, default=None):
    cur = mapping
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur
