"""MatchService: bi-encoder cosine similarity, loaded once at startup."""
from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from typing import NamedTuple

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = os.environ.get("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


class MatchResult(NamedTuple):
    similarity_score: float   # 0–100
    model_version: str


@lru_cache(maxsize=1)
def _load_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


def _git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except Exception:
        return "unknown"


GIT_SHA: str = _git_sha()


class MatchService:
    """Singleton-style service; call get() instead of constructing directly."""

    def __init__(self) -> None:
        self._model = _load_model()
        self._model_version = MODEL_NAME.split("/")[-1]

    def score(self, resume_text: str, jd_text: str) -> MatchResult:
        embeddings = self._model.encode(
            [resume_text, jd_text], normalize_embeddings=True, show_progress_bar=False
        )
        cos = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
        # Rescale [-1,1] → [0,100]; MiniLM almost never goes negative but handle it
        score = round(max(0.0, min(100.0, (cos + 1) / 2 * 100)), 1)
        return MatchResult(similarity_score=score, model_version=self._model_version)


@lru_cache(maxsize=1)
def get_match_service() -> MatchService:
    return MatchService()
