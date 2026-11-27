"""Plain RAG baseline: embed every chunk once, retrieve the top-6 by cosine similarity.

No graph is used here. It answers from the same chunks as GraphRAG so the two can be compared.
"""

from __future__ import annotations

from functools import cache

import numpy as np

from cognexa_mini import llm
from cognexa_mini.content import all_chunks, load_concepts

MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 6
OFF_TOPIC_THRESHOLD = 0.25  # best cosine below this => question is not about the course


@cache
def _model():
    from sentence_transformers import SentenceTransformer  # slow import, load lazily

    return SentenceTransformer(MODEL_NAME)


def embed(texts: list[str]) -> np.ndarray:
    """Unit-length embeddings, so a dot product is the cosine similarity."""
    return _model().encode(list(texts), normalize_embeddings=True, show_progress_bar=False)


def chunk_label(chunk: dict) -> str:
    return f"[{chunk['concept_id']}/{chunk['kind']}]"


@cache
def _index() -> tuple[tuple[dict, ...], np.ndarray]:
    concepts = load_concepts()
    chunks = all_chunks()
    texts = [f"{concepts[c['concept_id']]['name']} - {c['kind']}: {c['text']}" for c in chunks]
    return chunks, embed(texts)


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    """Top-k chunks with their cosine score, best first."""
    chunks, matrix = _index()
    scores = matrix @ embed([question])[0]
    best = np.argsort(-scores)[:k]
    return [{**chunks[i], "score": round(float(scores[i]), 3)} for i in best]


ANSWER_SYSTEM = (
    "You are Cognexa, a data structures and algorithms tutor. Answer the student's question "
    "using ONLY the context below. If the context does not contain the answer, say so. "
    "Cite the concepts you use inline as [[concept_id]]. Keep it under 250 words."
)


def format_context(chunks: list[dict]) -> str:
    return "\n\n".join(f"{chunk_label(c)}\n{c['text']}" for c in chunks)


def extractive_answer(chunks: list[dict], max_chunks: int = 3) -> str:
    """Offline answer: the best chunks verbatim, under headings, with sources."""
    concepts = load_concepts()
    parts = []
    for c in chunks[:max_chunks]:
        parts.append(f"#### {concepts[c['concept_id']]['name']} — {c['kind']}\n\n{c['text']}")
    sources = " ".join(dict.fromkeys(f"[[{c['concept_id']}]]" for c in chunks))
    parts.append(f"**Sources:** {sources}")
    return "\n\n".join(parts)


DECLINE = ("I can only help with data structures and algorithms questions from this course. "
           "Try asking about a concept such as recursion, hash tables or graph search.")


def ask(question: str) -> dict:
    """Answer with plain RAG. Returns {answer, trace}."""
    retrieved = retrieve(question)
    live = llm.is_live()
    trace = {
        "pipeline": "plain_rag",
        "mode": "live" if live else "offline",
        "retrieved": [{"label": chunk_label(c), "score": c["score"]} for c in retrieved],
        "chunks_used": [chunk_label(c) for c in retrieved],
        "concepts": list(dict.fromkeys(c["concept_id"] for c in retrieved)),
        "declined": False,
    }
    if retrieved[0]["score"] < OFF_TOPIC_THRESHOLD:
        trace.update(declined=True, chunks_used=[], concepts=[])
        return {"answer": DECLINE, "trace": trace}
    text = None
    if live:
        text = llm.chat(ANSWER_SYSTEM,
                        f"Context:\n{format_context(retrieved)}\n\nQuestion: {question}")
        if text is None:
            trace["mode"] = "offline (live call failed)"
            trace["llm_error"] = llm.last_error
    return {"answer": text or extractive_answer(retrieved), "trace": trace}
