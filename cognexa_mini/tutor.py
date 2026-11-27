"""GraphRAG tutor: classify -> traverse -> gather -> answer.

Each stage is one function that also writes what it did into a shared `trace` dict, so the
UI can show "Why this answer?". Works fully offline; uses Groq when configured.
"""

from __future__ import annotations

import re
from functools import cache

from cognexa_mini import graph, llm
from cognexa_mini.content import load_concepts
from cognexa_mini.plain_rag import DECLINE, chunk_label, embed, format_context

WEAK_THRESHOLD = 0.6      # session mastery below this (or unseen) => weak prerequisite
TOKEN_BUDGET = 2500       # rough context budget for gathered chunks
MIN_LLM_CONFIDENCE = 0.5  # below this, fall back to offline classification
OFFTOPIC_SIMILARITY = 0.3 # offline: no term match and similarity below this => off topic

INTENT_KINDS = {
    "debug": ["How It Works", "Common Mistakes", "Builds On"],
    "explain": ["Overview", "How It Works", "Example"],
    "example": ["Overview", "How It Works", "Example"],
    "complexity": ["Overview", "How It Works", "Example"],
}
INTENT_WORDS = {  # checked in this order; first hit wins, default "explain"
    "debug": ["error", "crash", "wrong", "bug", "fail", "not working", "doesn't work", "slow",
              "hang", "forever", "exception", "traceback", "what am i doing", "broken",
              "why does my", "why is my"],
    "complexity": ["complexity", "big o", "big-o", "o(", "how fast", "how efficient", "runtime"],
    "example": ["example", "show me", "code for", "implement", "write a"],
}


# ------------------------------------------------------------------ 1. classify
def estimate_tokens(text: str) -> int:
    return int(len(text.split()) * 1.3) + 1


def _term_pattern(term: str) -> re.Pattern:
    # whole-word match, allowing a plural "s"/"es" ending
    return re.compile(r"(?<!\w)" + re.escape(term.lower()) + r"(?:s|es)?(?!\w)")


@cache
def _concept_index():
    concepts = load_concepts()
    terms = {
        cid: (
            [_term_pattern(t) for t in [c["name"], cid.replace("_", " "), *c["aliases"]]],
            [_term_pattern(str(t)) for t in c["keywords"]],
        )
        for cid, c in concepts.items()
    }
    texts = [f"{c['name']}. {c['description']} Also known as: {', '.join(c['aliases'])}."
             for c in concepts.values()]
    return list(concepts), terms, embed(texts)


def detect_intent(question: str) -> str:
    q = question.lower()
    for intent, words in INTENT_WORDS.items():
        if any(w in q for w in words):
            return intent
    return "explain"


def offline_classify(question: str) -> dict:
    """Alias/keyword/name scoring plus embedding similarity over concept descriptions."""
    ids, terms, matrix = _concept_index()
    q = question.lower()
    similarity = matrix @ embed([question])[0]
    # Collect every term match as (start, end, concept, term, weight).
    hits = []
    for cid in ids:
        names, keywords = terms[cid]
        for weight, patterns in ((3.0, names), (1.5, keywords)):
            for p in patterns:
                hits += [(m.start(), m.end(), cid, p.pattern, weight) for m in p.finditer(q)]
    # Longest match wins across concepts: "binary search tree" is not also a mention of
    # "binary search", and "priority queue" is not a mention of "queue".
    hits = [h for h in hits if not any(o[2] != h[2] and o[0] <= h[0] and h[1] <= o[1]
                                       and o[1] - o[0] > h[1] - h[0] for o in hits)]
    lexical_by = {cid: 0.0 for cid in ids}
    for _, _, cid, _, weight in {(0, 0, c, p, w) for _, _, c, p, w in hits}:  # once per term
        lexical_by[cid] += weight
    scored = []
    for i, cid in enumerate(ids):
        lexical = lexical_by[cid]
        scored.append((lexical + 4.0 * float(similarity[i]), lexical, cid))
    scored.sort(reverse=True)
    top_score, top_lexical, _ = scored[0]
    on_topic = top_lexical > 0 or float(similarity.max()) >= OFFTOPIC_SIMILARITY
    picked = [(s, cid) for s, lex, cid in scored[:3] if s >= 0.75 * top_score]
    return {
        "on_topic": on_topic,
        "concepts": [{"id": cid, "confidence": round(min(1.0, s / 6.0), 2)} for s, cid in picked]
        if on_topic else [],
        "intent": detect_intent(question),
    }


CLASSIFY_SYSTEM = (
    "You classify a student's question for a data structures and algorithms tutor. "
    "Reply with JSON only, shaped exactly like "
    '{"on_topic": true, "concepts": [{"id": "<id>", "confidence": 0.9}], '
    '"intent": "explain"}. '
    "on_topic is false for anything that is not about programming, data structures or "
    "algorithms. concepts: 1-3 ids from the list below, the concept the question is ABOUT "
    "first (not its prerequisites). intent is one of explain, debug, example, complexity "
    "(debug = something is broken, slow or erroring).\n\nConcepts:\n"
)


def classify(question: str, trace: dict) -> dict:
    concepts = load_concepts()
    result, path = None, "offline (no API key)"
    if llm.is_live():
        listing = "\n".join(f"{cid}: {c['name']} - {c['description']}"
                            for cid, c in concepts.items())
        data = llm.parse_json(llm.chat(CLASSIFY_SYSTEM + listing, question, json_mode=True))
        result = _validate_classification(data, concepts)
        if result is None:
            path = "offline fallback (invalid JSON or API error)"
        elif result["on_topic"] and result["concepts"][0]["confidence"] < MIN_LLM_CONFIDENCE:
            result, path = None, "offline fallback (low LLM confidence)"
        else:
            path = "llm"
    if result is None:
        result = offline_classify(question)
    trace["classification"] = result
    trace["classification_path"] = path
    return result


def _validate_classification(data: dict | None, concepts: dict) -> dict | None:
    if not data or not isinstance(data.get("on_topic"), bool):
        return None
    intent = data.get("intent") if data.get("intent") in INTENT_KINDS else "explain"
    if not data["on_topic"]:
        return {"on_topic": False, "concepts": [], "intent": intent}
    found = []
    for item in data.get("concepts") or []:
        if isinstance(item, dict) and item.get("id") in concepts:
            try:
                found.append({"id": item["id"], "confidence": float(item.get("confidence", 0))})
            except (TypeError, ValueError):
                continue
    if not found:
        return None
    return {"on_topic": True, "concepts": found[:3], "intent": intent}


# ------------------------------------------------------------------ 2. traverse
def traverse(matched: list[str], mastery: dict[str, float], trace: dict) -> list[str]:
    """Prerequisites (depth <= 2) and related concepts (depth 1), ranked for retrieval."""
    prereqs: dict[str, int] = {}   # id -> nearest distance
    edges: list[tuple[str, str, str]] = []
    related: list[str] = []
    for cid in matched:
        for row in graph.get_prerequisites(cid, depth=2):
            prereqs[row["id"]] = min(row["distance"], prereqs.get(row["id"], 99))
        edges += [(a, "PREREQUISITE_OF", b) for a, b in graph.get_prerequisite_edges(cid, 2)]
        for rel in graph.get_related(cid):
            edges.append((cid, "RELATED_TO", rel))
            related.append(rel)
    order = load_concepts()
    by_distance = sorted((p for p in prereqs if p not in matched),
                         key=lambda p: (prereqs[p], order[p]["order_index"]))
    weak = [p for p in by_distance if mastery.get(p, 0.0) < WEAK_THRESHOLD]
    strong = [p for p in by_distance if p not in weak]
    ranked = list(dict.fromkeys(matched + weak + strong + related))
    trace.update(edges=list(dict.fromkeys(edges)), weak_prerequisites=weak, ranked=ranked)
    return ranked


# ------------------------------------------------------------------ 3. gather
def gather(ranked: list[str], matched: list[str], intent: str, trace: dict) -> list[dict]:
    """Chunks by intent within the token budget. Matched concepts get every intent section;
    other concepts contribute their first section that fits (breadth over depth)."""
    kinds = INTENT_KINDS[intent]
    rows = graph.get_chunks(ranked, kinds)
    chosen, used = [], 0
    for cid in ranked:
        own = [r for r in rows if r["concept_id"] == cid]
        if cid not in matched:
            own = own[:1] if intent != "debug" else [r for r in own if r["kind"] == "How It Works"]
        for chunk in own:
            cost = estimate_tokens(chunk["text"])
            if used + cost <= TOKEN_BUDGET:
                chosen.append(chunk)
                used += cost
    trace["chunks_used"] = [chunk_label(c) for c in chosen]
    trace["tokens"] = used
    return chosen


# ------------------------------------------------------------------ 4. answer
ANSWER_SYSTEM = (
    "You are Cognexa, a data structures and algorithms tutor. Use ONLY the context below; if "
    "it does not contain the answer, say so. The context was retrieved by walking a "
    "prerequisite knowledge graph. If weak prerequisites are listed, explicitly connect the "
    "answer to them: explain how that prerequisite causes or explains what the student sees. "
    "Cite every concept you use inline as [[concept_id]]. Under 250 words, short paragraphs; "
    "only use code that appears in the context."
)


def offline_answer(matched: list[str], weak: list[str], chunks: list[dict]) -> str:
    """Compose an answer extractively from the retrieved chunks, under clear headings."""
    concepts = load_concepts()
    main = matched[0]
    parts = []
    for c in [c for c in chunks if c["concept_id"] == main and c["kind"] != "Builds On"][:2]:
        parts.append(f"#### {concepts[main]['name']} — {c['kind']}\n\n{c['text']}")
    for other in matched[1:]:  # comparison questions: show each other concept briefly too
        first_chunk = next((c for c in chunks if c["concept_id"] == other), None)
        if first_chunk:
            parts.append(f"#### {concepts[other]['name']} — {first_chunk['kind']}\n\n"
                         f"{first_chunk['text']}")
    builds_on = next((c for c in chunks if c["concept_id"] == main and c["kind"] == "Builds On"),
                     None)
    if builds_on:
        parts.append(f"#### What this builds on\n\n{builds_on['text']}")
    if weak:
        first = weak[0]
        pre = next((c for c in chunks if c["concept_id"] == first), None)
        names = ", ".join(f"{concepts[w]['name']} [[{w}]]" for w in weak[:3])
        parts.append(f"#### Prerequisites to check first\n\nThis question depends on {names}, "
                     "which you have not mastered yet in this session.")
        if pre:
            parts.append(f"#### {concepts[first]['name']} — {pre['kind']}\n\n{pre['text']}")
    sources = " ".join(dict.fromkeys(f"[[{c['concept_id']}]]" for c in chunks))
    parts.append(f"**Sources:** {sources}")
    return "\n\n".join(parts)


def answer(question: str, matched: list[str], chunks: list[dict], trace: dict) -> str:
    weak = trace.get("weak_prerequisites", [])
    if llm.is_live():
        weak_text = ", ".join(weak) if weak else "none"
        text = llm.chat(ANSWER_SYSTEM, f"Weak prerequisites: {weak_text}\n\n"
                        f"Context:\n{format_context(chunks)}\n\nQuestion: {question}")
        if text:
            trace["mode"] = "live"
            return text
        trace["mode"] = "offline (live call failed)"
        trace["llm_error"] = llm.last_error
    else:
        trace["mode"] = "offline"
    return offline_answer(matched, weak, chunks)


# ------------------------------------------------------------------ pipeline
def ask(question: str, mastery: dict[str, float] | None = None) -> dict:
    """Run the full GraphRAG pipeline. Returns {answer, trace}."""
    trace: dict = {"pipeline": "graphrag", "declined": False}
    result = classify(question, trace)
    if not result["on_topic"]:
        trace.update(declined=True, mode="live" if llm.is_live() else "offline",
                     matched=[], edges=[], weak_prerequisites=[], chunks_used=[])
        return {"answer": DECLINE, "trace": trace}
    matched = [c["id"] for c in result["concepts"]]
    trace["matched"] = matched
    ranked = traverse(matched, mastery or {}, trace)
    chunks = gather(ranked, matched, result["intent"], trace)
    trace["concepts"] = list(dict.fromkeys(c["concept_id"] for c in chunks))
    return {"answer": answer(question, matched, chunks, trace), "trace": trace}


def warm_up() -> None:
    """Load the embedding model and concept index once (the UI calls this at startup)."""
    _concept_index()
