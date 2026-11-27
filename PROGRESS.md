# PROGRESS

## Autopilot State
- **Phase:** done (all 7 phases complete)
- **Next action:** Nothing left that is not blocked on a human. When a Groq key is added:
  run `uv run python scripts/evaluate.py` for live-mode numbers and try the Tutor page live.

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
- Phase 3 — tutor + plain RAG ✅ (live path covered by stubbed tests; real Groq call pending key)
  - [x] removed generic keywords (if/for/node/depth/crash…) from concepts.yaml before any evaluation
  - [x] llm.py: Groq via openai client, model from GROQ_MODEL, any failure -> None -> offline
  - [x] plain_rag.py: MiniLM embeddings, top-6 cosine, off-topic threshold 0.25 (chosen a priori)
  - [x] tutor.py: classify (LLM JSON + offline fallback) -> traverse (depth 2 + related) -> gather (intent kinds, 2500-token budget) -> answer
  - [x] tests: canonical recursion→call_stack case, plain RAG, off-topic decline, mastery-aware ranking, LLM fallbacks
- Phase 4 — quiz, mastery, recommender ✅
  - [x] quiz.py (grade, grade_quiz with diagnosed prerequisites)
  - [x] mastery.py (m += 0.3·w·(r−m), −0.05 diagnosis penalty, bands)
  - [x] recommender.py (R1 frontier gap, R2 review, R3 next unlocked, R4 new user, baseline)
  - [x] table-driven tests incl. functions→call_stack→recursion→dfs_tree_traversals chain
- Phase 5 — Streamlit UI ✅
  - [x] app.py (st.navigation, sidebar banner + Reset session, Neo4j/seed checks)
  - [x] Tutor: starters, GraphRAG / Plain RAG / Compare, [[id]] badges, "Why this answer?" trace + graphviz subgraph
  - [x] Quiz: cluster → concept, 4 questions, score, explanations, diagnosed prerequisites, mastery update
  - [x] Learning path: adaptive vs baseline, knowledge map coloured by band
  - [x] How it works: pipeline diagram + explanation
  - [x] tests/test_app.py (AppTest over all pages); real server started headless, /_stcore/health ok
- Phase 6 — evaluation script + results ✅ (offline mode)
  - [x] scripts/evaluate.py: hit rate, acc@1, decline accuracy per pipeline × category; results.md/csv with mode, model, date, caveats
  - [x] offline results: GraphRAG hit 100% / acc@1 93% / decline 100%; plain RAG 54% / 70% / 100%
- Phase 7 — README, final check ✅
  - [x] README.md (setup, run, 5-minute demo, Mermaid architecture, file guide, results + caveats); converted from UTF-16 to UTF-8
  - [x] demo-step claims verified against the recommender
  - [x] final: ruff clean, 68 tests pass, validator 0 errors, reseed idempotent, app server healthy

## Human Action Needed
1. **Update one line in your `.env`:** set `NEO4J_URI=bolt://localhost:7689`.
   Ports 7474/7687 are already used by the Neo4j of your other project (`Desktop/Cognexa`), so
   Cognexa Mini's container now maps to 7476 (browser) / 7689 (bolt). I'm not allowed to edit
   `.env`, so until you change it, run commands with `NEO4J_URI=bolt://localhost:7689` in the
   environment (process env overrides `.env`). The seed script refuses to write into a database
   that holds non-Cognexa-Mini data, so the other project's DB is safe either way.
2. **(Optional) Live AI:** put a Groq key in `.env` as `GROQ_API_KEY=...` and set `GROQ_MODEL`.
   Groq's models page (checked 2026-11-27) lists `openai/gpt-oss-120b` and `openai/gpt-oss-20b`
   as current production models (the Llama 3.x IDs are listed as deprecated). Without these the
   app runs fully in offline mode. After adding them, re-run `uv run python scripts/evaluate.py`
   to get live-mode numbers.

## Bugs found and fixed
- Phase 1: `docker compose up` failed — port 7474 already allocated by another local project's
  Neo4j. Fixed by remapping host ports to 7476/7689 (see Human Action Needed #1).
- Phase 1: Cypher `ORDER BY pre.order_index` after an aggregation is invalid in Neo4j 5;
  returned `order_index` as a column and ordered by it.
- Phase 2: binary_tree example asserted the mirrored node at the wrong position (caught by
  reading before running); binary_heap note was 451 words, trimmed to the 450 limit.

- Phase 4: when a whole prerequisite chain was weak, de-duplication kept an R2 "review" and
  dropped the R1 recommendation (with its explanatory path) for the same concept. Now R1 and
  the longest path win. Caught by `test_r1_prefers_deepest_gap`.

- Phase 6: first eval run exposed substring confusion in the offline classifier ("binary search
  tree" also matched "binary search", "priority queue" matched "queue"): GraphRAG acc@1 was
  81% overall, 60% on direct. Added a cross-concept longest-match rule (a first version also
  suppressed same-concept terms and broke "recursive fibonacci"; scoped it to other concepts).
  Test set unchanged; before/after recorded in evaluation/results.md caveats.

- Post-phase 7: the app showed a misleading "Cannot reach Neo4j" when `.env` still pointed at
  another project's Neo4j on 7687 (AuthError). It now names the likely cause and the fix;
  covered by `test_wrong_neo4j_credentials_show_a_targeted_message`. Also made sure `.env` is
  loaded before the Neo4j password is read.

## Open bugs
(none)
