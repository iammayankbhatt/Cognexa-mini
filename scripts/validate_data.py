"""Validate everything under data/ and run every Python snippet in the notes.

Usage:  uv run python scripts/validate_data.py [--partial] [--data-dir DIR]
--partial allows concepts with no note/question file yet (used while writing content).
Exit code 1 if any error is found.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cognexa_mini.content import (  # noqa: E402
    DATA_DIR,
    SECTIONS,
    find_cycle,
    load_concepts,
    load_note,
    load_testset,
)

REQUIRED_FIELDS = ["id", "name", "cluster", "difficulty", "order_index", "description",
                   "aliases", "keywords", "prerequisites", "related"]
CATEGORIES = {"unnamed_prerequisite": 12, "direct": 10, "multi_concept": 5, "off_topic": 3}
CODE_BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)


def check_concepts(concepts: dict[str, dict]) -> list[str]:
    errors = []
    for cid, c in concepts.items():
        for field in REQUIRED_FIELDS:
            if field not in c:
                errors.append(f"{cid}: missing field '{field}'")
        if c.get("difficulty") not in (1, 2, 3):
            errors.append(f"{cid}: difficulty must be 1-3")
        for pre in c.get("prerequisites") or []:
            if pre not in concepts:
                errors.append(f"{cid}: unknown prerequisite id '{pre}'")
            elif concepts[pre]["order_index"] >= c["order_index"]:
                errors.append(f"{cid}: bad order_index (prerequisite {pre} comes later)")
        for rel in c.get("related") or []:
            if rel not in concepts:
                errors.append(f"{cid}: unknown related id '{rel}'")
            elif cid not in (concepts[rel].get("related") or []):
                errors.append(f"{cid}: related edge to {rel} is not listed on both ends")
    indexes = [c["order_index"] for c in concepts.values()]
    if len(set(indexes)) != len(indexes):
        errors.append("order_index values are not unique")
    cycle = find_cycle(concepts)
    if cycle:
        # find_cycle walks concept -> prerequisite; reverse to read in learning order.
        errors.append("prerequisite cycle: " + " -> ".join(reversed(cycle)))
    return errors


def check_note(cid: str, data_dir: Path, run_code: bool) -> list[str]:
    note = load_note(cid, data_dir)
    if note is None:
        return [f"{cid}: missing data/content/{cid}.md"]
    meta, sections = note
    errors = []
    if meta.get("id") != cid or not meta.get("name") or "reviewed" not in meta:
        errors.append(f"{cid}.md: frontmatter needs id, name, reviewed")
    if list(sections) != SECTIONS:
        errors.append(f"{cid}.md: missing sections — expected {SECTIONS}, got {list(sections)}")
    words = sum(len(body.split()) for body in sections.values())
    if not 250 <= words <= 450:
        errors.append(f"{cid}.md: {words} words (expected 250-450)")
    snippets = CODE_BLOCK.findall(sections.get("Example", ""))
    if not snippets:
        errors.append(f"{cid}.md: Example section has no ```python block")
    if run_code:
        for code in CODE_BLOCK.findall("\n".join(sections.values())):
            result = subprocess.run([sys.executable, "-c", code], capture_output=True,
                                    text=True, timeout=20)
            if result.returncode != 0:
                last = (result.stderr.strip().splitlines() or ["?"])[-1]
                errors.append(f"{cid}.md: Python snippet failed: {last}")
    return errors


def check_questions(cid: str, concept: dict, data_dir: Path) -> list[str]:
    path = data_dir / "questions" / f"{cid}.yaml"
    if not path.exists():
        return [f"{cid}: missing data/questions/{cid}.yaml"]
    questions = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("questions") or []
    errors = []
    if len(questions) != 4:
        errors.append(f"{cid}.yaml: expected 4 questions, found {len(questions)}")
    prereqs = concept.get("prerequisites") or []
    for i, q in enumerate(questions, 1):
        where = f"{cid}.yaml q{i}"
        options = q.get("options") or []
        if len(options) < 2 or len(set(options)) != len(options):
            errors.append(f"{where}: needs >= 2 distinct options")
        if q.get("answer") not in options:
            errors.append(f"{where}: invalid answer (not one of the options)")
        if q.get("difficulty") not in (1, 2, 3):
            errors.append(f"{where}: difficulty must be 1-3")
        if not q.get("question") or not q.get("explanation"):
            errors.append(f"{where}: needs question and explanation")
        diag = q.get("diagnoses_prereq", "MISSING")
        if diag == "MISSING":
            errors.append(f"{where}: diagnoses_prereq key missing (use null if none)")
        elif diag is not None and diag not in prereqs:
            errors.append(f"{where}: diagnoses_prereq '{diag}' is not a real prerequisite")
    return errors


def check_testset(concepts: dict[str, dict], data_dir: Path) -> list[str]:
    if not (data_dir / "eval" / "testset.jsonl").exists():
        return ["missing data/eval/testset.jsonl"]
    items = load_testset(data_dir)
    errors = []
    counts = {cat: 0 for cat in CATEGORIES}
    for item in items:
        cat = item.get("category")
        if cat not in CATEGORIES:
            errors.append(f"testset {item.get('id')}: unknown category {cat}")
            continue
        counts[cat] += 1
        for cid in item.get("gold_concepts", []) + item.get("gold_prerequisites", []):
            if cid not in concepts:
                errors.append(f"testset {item['id']}: unknown concept id '{cid}'")
    if counts != CATEGORIES:
        errors.append(f"testset category counts {counts} != {CATEGORIES}")
    return errors


def validate(data_dir: Path = DATA_DIR, partial: bool = False, run_code: bool = True) -> list[str]:
    concepts = load_concepts(data_dir)
    errors = check_concepts(concepts)
    for cid, concept in concepts.items():
        note_errors = check_note(cid, data_dir, run_code)
        q_errors = check_questions(cid, concept, data_dir)
        if partial:
            note_errors = [e for e in note_errors if "missing data/" not in e]
            q_errors = [e for e in q_errors if "missing data/" not in e]
        errors += note_errors + q_errors
    testset_errors = check_testset(concepts, data_dir)
    if partial:
        testset_errors = [e for e in testset_errors if "missing" not in e
                          and "category counts" not in e]
    return errors + testset_errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()
    concepts = load_concepts(args.data_dir)
    errors = validate(args.data_dir, partial=args.partial)
    for err in errors:
        print("ERROR", err)
    print(f"{len(concepts)} concepts checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
