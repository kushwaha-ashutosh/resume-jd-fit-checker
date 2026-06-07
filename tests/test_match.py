"""Tests for MatchService scoring."""
import pytest
from core.match import get_match_service, MatchResult

LONG_RESUME = (
    "Senior Software Engineer with 7 years experience. "
    "Expert in Python, FastAPI, Django, PostgreSQL, Redis, Docker, Kubernetes, "
    "AWS, machine learning with PyTorch and scikit-learn, REST API design, "
    "microservices architecture, GitHub Actions CI/CD, agile development, "
    "team leadership and communication. Built high-traffic APIs serving millions of requests."
)

SIMILAR_JD = (
    "We are looking for a Senior Backend Engineer. "
    "Requirements: Python, FastAPI or Django, PostgreSQL, Docker, Kubernetes, "
    "AWS or GCP, Redis, REST API, microservices, GitHub Actions, "
    "machine learning knowledge a plus, strong communication skills required."
)

UNRELATED_JD = (
    "Seeking a UX Designer with portfolio in mobile app interfaces. "
    "Proficiency required in Figma, Sketch, Adobe XD, user research methods, "
    "prototyping, accessibility standards, typography, color theory. "
    "Must have 3 years experience in consumer product design."
)


class TestMatchService:
    def test_returns_match_result(self):
        svc = get_match_service()
        result = svc.score(LONG_RESUME, SIMILAR_JD)
        assert isinstance(result, MatchResult)

    def test_score_in_range(self):
        svc = get_match_service()
        result = svc.score(LONG_RESUME, SIMILAR_JD)
        assert 0.0 <= result.similarity_score <= 100.0

    def test_similar_texts_score_high(self):
        svc = get_match_service()
        result = svc.score(LONG_RESUME, SIMILAR_JD)
        assert result.similarity_score >= 70.0, (
            f"Expected similar texts to score ≥ 70, got {result.similarity_score}"
        )

    def test_unrelated_texts_score_lower(self):
        svc = get_match_service()
        related = svc.score(LONG_RESUME, SIMILAR_JD)
        unrelated = svc.score(LONG_RESUME, UNRELATED_JD)
        assert related.similarity_score > unrelated.similarity_score, (
            f"Related {related.similarity_score} should beat unrelated {unrelated.similarity_score}"
        )

    def test_identical_texts_score_near_100(self):
        svc = get_match_service()
        result = svc.score(LONG_RESUME, LONG_RESUME)
        assert result.similarity_score >= 99.0

    def test_model_version_is_string(self):
        svc = get_match_service()
        result = svc.score(LONG_RESUME, SIMILAR_JD)
        assert isinstance(result.model_version, str)
        assert len(result.model_version) > 0

    def test_singleton_returns_same_instance(self):
        svc1 = get_match_service()
        svc2 = get_match_service()
        assert svc1 is svc2
