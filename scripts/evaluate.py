"""Compare GraphRAG with plain RAG on data/eval/testset.jsonl.

Metrics, per pipeline and per category:
  prerequisite hit rate  every gold prerequisite is among the concepts of the retrieved chunks
                         (items with no gold prerequisites are excluded)
  concept accuracy@1     the top concept (GraphRAG: first matched; plain RAG: concept of the
                         best chunk) is one of the gold concepts (on-topic items only)
  decline accuracy       the pipeline declined exactly when the item is off-topic
Runs offline or live, whichever is configured. Writes evaluation/results.md and results.csv.

Usage:  uv run python scripts/evaluate.py
"""

from __future__ import annotations

import csv
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from cognexa_mini import llm, plain_rag, tutor  # noqa: E402
from cognexa_mini.content import load_testset  # noqa: E402

OUT_DIR = ROOT / "evaluation"
CATEGORIES = ["unnamed_prerequisite", "direct", "multi_concept", "off_topic"]
PIPELINES = {"GraphRAG": tutor.ask, "Plain RAG": plain_rag.ask}
CAVEATS = """\
- 30 items is a small sample; one item moves a category rate by 8-20 points.
- The concept keyword lists, the notes and this test set were written by the same author, so
  offline classification numbers are likely optimistic compared with real student questions.
- The offline classifier's "longest match wins" rule was added after a first run exposed
  substring confusions ("binary search tree" also matching "binary search"); that first run
  had GraphRAG concept acc@1 = 81% overall (60% on direct questions). The test set itself was
  not changed.
- Prerequisite hit rate measures retrieval only (were the right concepts' chunks in context),
  not answer quality. GraphRAG retrieves more chunks than plain RAG's fixed top-6.
- Concept acc@1 for plain RAG uses the concept of the single most similar chunk.
- Every run uses an empty session (new user), so all prerequisites count as weak."""


def score_item(item: dict, trace: dict, pipeline: str) -> dict:
    declined = trace["declined"]
    retrieved = set(trace.get("concepts", []))
    if pipeline == "GraphRAG":
        top = (trace.get("matched") or [None])[0]
    else:
        top = None if declined else trace["retrieved"][0]["label"][1:].split("/")[0]
    gold_pre = item["gold_prerequisites"]
    return {
        "id": item["id"],
        "category": item["category"],
        "pipeline": pipeline,
        "top_concept": top or "",
        "hit": (set(gold_pre) <= retrieved) if gold_pre else None,
        "acc1": (top in item["gold_concepts"]) if item["category"] != "off_topic" else None,
        "decline_ok": declined == (item["category"] == "off_topic"),
        "missing_prereqs": " ".join(sorted(set(gold_pre) - retrieved)),
    }


def rate(values: list) -> str:
    values = [v for v in values if v is not None]
    if not values:
        return "–"
    return f"{sum(values) / len(values):.0%} ({sum(values)}/{len(values)})"


def summary_rows(rows: list[dict]) -> list[list[str]]:
    table = []
    for pipeline in PIPELINES:
        for category in [*CATEGORIES, "all"]:
            sel = [r for r in rows if r["pipeline"] == pipeline
                   and (category == "all" or r["category"] == category)]
            table.append([pipeline, category, rate([r["hit"] for r in sel]),
                          rate([r["acc1"] for r in sel]), rate([r["decline_ok"] for r in sel])])
    return table


def markdown_table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def main() -> int:
    mode = "live" if llm.is_live() else "offline"
    model = llm.model_name() if mode == "live" else "none (offline mode)"
    items = load_testset()
    rows = []
    for item in items:
        for pipeline, ask in PIPELINES.items():
            trace = ask(item["question"])["trace"]
            if "fall" in str(trace.get("mode", "")):
                mode = "live (with offline fallbacks)"
            rows.append(score_item(item, trace, pipeline))
        print(".", end="", flush=True)
    print()

    header = ["pipeline", "category", "prerequisite hit rate", "concept acc@1",
              "decline accuracy"]
    summary = summary_rows(rows)
    meta = (f"Mode: **{mode}** · model: `{model}` · date: {date.today().isoformat()} · "
            f"items: {len(items)} · embeddings: `{plain_rag.MODEL_NAME}`")
    detail_header = ["id", "category", "pipeline", "top concept", "prereq hit", "acc@1",
                     "decline ok", "missing prerequisites"]
    fmt = {True: "yes", False: "no", None: "–"}
    detail = [[r["id"], r["category"], r["pipeline"], r["top_concept"], fmt[r["hit"]],
               fmt[r["acc1"]], fmt[r["decline_ok"]], r["missing_prereqs"]] for r in rows]

    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "results.md").write_text(
        "# Evaluation: GraphRAG vs plain RAG\n\n" + meta + "\n\n"
        "Generated by `scripts/evaluate.py`; numbers are reported as measured.\n\n"
        "## Summary\n\n" + markdown_table(header, summary) + "\n\n"
        "## Per item\n\n" + markdown_table(detail_header, detail) + "\n\n"
        "## Caveats\n\n" + CAVEATS + "\n",
        encoding="utf-8",
    )
    with open(OUT_DIR / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["mode", "model", "date", *header])
        for row in summary:
            writer.writerow([mode, model, date.today().isoformat(), *row])

    print(meta.replace("**", "").replace("`", ""))
    print(markdown_table(header, summary))
    print(f"\nSaved {OUT_DIR / 'results.md'} and {OUT_DIR / 'results.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
