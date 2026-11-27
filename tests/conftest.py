"""Every test runs in offline mode: an empty GROQ_API_KEY in the process environment wins over
.env (python-dotenv never overrides variables that already exist)."""

import pytest


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "")
