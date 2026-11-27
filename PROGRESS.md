# PROGRESS

## Autopilot State
- **Phase:** 3 — tutor + plain RAG
- **Next action:** Phase 3 — write llm.py (Groq client + offline detection), tutor.py stages, plain_rag.py, tests

### Phase checkpoints
- Phase 0 — setup ✅
  - [x] uv project (Python 3.12), runtime + dev dependencies
  - [x] docker-compose.yml (Neo4j 5 only), .env.example, .env created locally, .gitignore
  - [x] .streamlit/config.toml theme
  - [x] CLAUDE.md, PROGRESS.md
- Phase 1 — concepts.yaml, validator, seeding ✅
  - [x] data/concepts.yaml (40 concepts, exact prerequisite list, symmetric related edges)
  - [x] cognexa_mini/content.py (loaders, note parser, cycle finder)
  - [x] scripts/validate_data.py (ids, cycles, order_index, sections, answers, diagnoses, snippets; `--partial`)
  - [x] cognexa_mini/graph.py (MERGE seeding, parameterised queries) + scripts/seed_neo4j.py
  - [x] tests: validator (cyclic fixture), traversal depth, related, topological order
- Phase 2 — content, questions, testset ✅
  - [x] Foundations (5) · [x] Memory (3) · [x] Recursion and Analysis (4) · [x] Linear Structures (5)
  - [x] Searching and Hashing (4) · [x] Sorting (6) · [x] Trees (6) · [x] Graphs (5) · [x] Paradigms (3)
  - [x] data/eval/testset.jsonl (12 unnamed_prerequisite, 10 direct, 5 multi_concept, 3 off_topic)
  - [x] strict validator test; 200 chunks seeded
- Phase 3 — tutor + plain RAG (offline + live)
- Phase 4 — quiz, mastery, recommender
- Phase 5 — Streamlit UI
- Phase 6 — evaluation script + results
- Phase 7 — README, final check

## Human Action Needed
1. **Update one line in your `.env`:** set `NEO4J_URI=bolt://localhost:7689`.
   Ports 7474/7687 are already used by the Neo4j of your other project (`Desktop/Cognexa`), so
   Cognexa Mini's container now maps to 7476 (browser) / 7689 (bolt). I'm not allowed to edit
   `.env`, so until you change it, run commands with `NEO4J_URI=bolt://localhost:7689` in the
   environment (process env overrides `.env`). The seed script refuses to write into a database
   that holds non-Cognexa-Mini data, so the other project's DB is safe either way.

## Bugs found and fixed
- Phase 1: `docker compose up` failed — port 7474 already allocated by another local project's
  Neo4j. Fixed by remapping host ports to 7476/7689 (see Human Action Needed #1).
- Phase 1: Cypher `ORDER BY pre.order_index` after an aggregation is invalid in Neo4j 5;
  returned `order_index` as a column and ordered by it.

- Phase 2: binary_tree example asserted the mirrored node at the wrong position (caught by
  reading before running); binary_heap note was 451 words, trimmed to the 450 limit.

## Open bugs
(none)
