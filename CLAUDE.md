# Cognexa Mini — rules for agents working in this repo

A minimal, local, single-user demo of a knowledge-graph-grounded DSA tutor (GraphRAG).
It proves four ideas and nothing more:

1. A DSA prerequisite knowledge graph in Neo4j (40 concepts, fixed prerequisite edges).
2. A GraphRAG tutor (classify → Cypher prerequisite traversal → grounded answer + visible trace),
   compared side by side with plain RAG (embedding similarity over the same chunks).
3. Auto-graded quizzes → per-concept session mastery → rule-based recommender walking
   prerequisite edges backward (plus a fixed-order baseline).
4. An evaluation script comparing GraphRAG vs plain RAG.

## Out of scope (do NOT build)
Auth, accounts, profiles, chat history, saved sessions, any DB other than Neo4j, admin panel,
roles, quotas, caching layers, deployment configs, app Docker images, CI/CD, microservices.
Mastery and chat live only in Streamlit session state. Keep every file small enough to explain
in a viva.

## Stack (fixed)
- Python 3.12 via uv; Streamlit UI (`st.graphviz_chart` for graphs).
- Neo4j 5 via docker-compose.yml (the only service); official `neo4j` driver.
- Plain-RAG embeddings: sentence-transformers `all-MiniLM-L6-v2`, numpy cosine, in memory.
- LLM: Groq through the `openai` package, base_url `https://api.groq.com/openai/v1`.
  Model ID only from env `GROQ_MODEL` — never hardcode one.
- Offline mode (automatic when `GROQ_API_KEY` is missing or the API fails) must make the whole
  app and every test work.
- pytest + ruff.

## Commands
- `docker compose up -d` — start Neo4j
- `uv run python scripts/validate_data.py` — validate data + run note snippets
- `uv run python scripts/seed_neo4j.py` — seed the graph (idempotent)
- `uv run pytest -q`, `uv run ruff check .`
- `uv run streamlit run app.py`
- `uv run python scripts/evaluate.py`

## Rules
- Secrets: never open, print or grep `.env`. Never commit it.
- Never skip or weaken a test to make it pass. After 3 failed fix attempts, log an open bug in
  PROGRESS.md and move on.
- Check library APIs against installed versions, not memory.
- Cypher: parameterised queries only.
- Report evaluation numbers honestly; never tune the test set to the system.
- One commit per phase: `feat(phase-N): <name>`; PROGRESS.md is the source of truth for state.
