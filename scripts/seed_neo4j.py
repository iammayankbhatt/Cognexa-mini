"""Seed Neo4j with concepts, note chunks and edges. Safe to run repeatedly (MERGE).

Usage:  uv run python scripts/seed_neo4j.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cognexa_mini import graph  # noqa: E402
from cognexa_mini.content import all_chunks, load_concepts  # noqa: E402


def main() -> int:
    foreign = graph.foreign_labels()
    if foreign:
        print(f"Refusing to seed: this Neo4j already holds other data (labels {foreign}).")
        print("Check NEO4J_URI points at the Cognexa Mini container (bolt://localhost:7689).")
        return 1
    concepts = load_concepts()
    chunks = list(all_chunks())
    graph.seed(concepts, chunks)
    print(f"Seeded {len(concepts)} concepts and {len(chunks)} chunks. Nodes: {graph.count_nodes()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
