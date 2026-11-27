"""Load the curriculum from data/: concepts, notes (split into section chunks) and questions."""

from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SECTIONS = ["Overview", "How It Works", "Example", "Common Mistakes", "Builds On"]


def load_concepts(data_dir: Path = DATA_DIR) -> dict[str, dict]:
    """Return {id: concept} ordered by order_index."""
    raw = yaml.safe_load((data_dir / "concepts.yaml").read_text(encoding="utf-8"))
    items = sorted(raw["concepts"], key=lambda c: c["order_index"])
    return {c["id"]: c for c in items}


def parse_note(text: str) -> tuple[dict, dict[str, str]]:
    """Split a markdown note into (frontmatter, {section title: body})."""
    meta: dict = {}
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if match:
        meta = yaml.safe_load(match.group(1)) or {}
        text = text[match.end():]
    sections: dict[str, str] = {}
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.MULTILINE)
    # parts = [preamble, title1, body1, title2, body2, ...]
    for title, body in zip(parts[1::2], parts[2::2], strict=True):
        sections[title.strip()] = body.strip()
    return meta, sections


def load_note(concept_id: str, data_dir: Path = DATA_DIR) -> tuple[dict, dict[str, str]] | None:
    path = data_dir / "content" / f"{concept_id}.md"
    if not path.exists():
        return None
    return parse_note(path.read_text(encoding="utf-8"))


@cache
def all_chunks(data_dir: Path = DATA_DIR) -> tuple[dict, ...]:
    """Every (concept, section) pair as a chunk: {concept_id, kind, text}."""
    chunks = []
    for cid in load_concepts(data_dir):
        note = load_note(cid, data_dir)
        if note is None:
            continue
        for kind, body in note[1].items():
            chunks.append({"concept_id": cid, "kind": kind, "text": body})
    return tuple(chunks)


def load_questions(concept_id: str, data_dir: Path = DATA_DIR) -> list[dict]:
    path = data_dir / "questions" / f"{concept_id}.yaml"
    if not path.exists():
        return []
    return yaml.safe_load(path.read_text(encoding="utf-8"))["questions"]


def load_testset(data_dir: Path = DATA_DIR) -> list[dict]:
    path = data_dir / "eval" / "testset.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def find_cycle(concepts: dict[str, dict]) -> list[str] | None:
    """Return one prerequisite cycle as a list of ids (first == last), or None."""
    state: dict[str, int] = {}  # 1 = on current path, 2 = finished
    path: list[str] = []

    def visit(node: str) -> list[str] | None:
        state[node] = 1
        path.append(node)
        for pre in concepts[node].get("prerequisites") or []:
            if pre not in concepts:
                continue
            if state.get(pre) == 1:
                return path[path.index(pre):] + [pre]
            if state.get(pre) is None and (cycle := visit(pre)):
                return cycle
        path.pop()
        state[node] = 2
        return None

    for cid in concepts:
        if cid not in state and (cycle := visit(cid)):
            return cycle
    return None
