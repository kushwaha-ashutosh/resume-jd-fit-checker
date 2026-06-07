"""Integration tests for the FastAPI endpoints."""
import pytest
from fastapi.testclient import TestClient

# Import the bare app (without Gradio mount) for clean testing
from fastapi import FastAPI
from api.router import router

app = FastAPI()
app.include_router(router)
client = TestClient(app)

VALID_RESUME = (
    "Senior Software Engineer with 7 years of experience in Python and cloud infrastructure. "
    "Proficient in FastAPI, Docker, Kubernetes, PostgreSQL, Redis, AWS, machine learning "
    "with PyTorch and scikit-learn, REST API design, microservices architecture, "
    "GitHub Actions CI/CD, agile development, and team leadership."
)

VALID_JD = (
    "We are looking for a Senior Backend Engineer with experience in Python, "
    "FastAPI or Django, PostgreSQL, Docker, Kubernetes, AWS or GCP, Redis, "
    "REST API design, microservices, GitHub Actions, strong communication skills. "
    "Machine learning knowledge is a plus."
)


class TestHealthEndpoint:
    def test_health_ok(self):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


class TestVersionEndpoint:
    def test_version_returns_model_and_sha(self):
        r = client.get("/version")
        assert r.status_code == 200
        data = r.json()
        assert "model" in data
        assert "git_sha" in data
        assert isinstance(data["model"], str)


class TestMatchEndpoint:
    def test_happy_path_returns_all_fields(self):
        r = client.post("/match", json={"resume_text": VALID_RESUME, "jd_text": VALID_JD})
        assert r.status_code == 200
        data = r.json()
        assert "similarity_score" in data
        assert "matched_skills" in data
        assert "missing_skills" in data
        assert "extra_skills" in data
        assert "model_version" in data

    def test_score_in_range(self):
        r = client.post("/match", json={"resume_text": VALID_RESUME, "jd_text": VALID_JD})
        assert r.status_code == 200
        score = r.json()["similarity_score"]
        assert 0.0 <= score <= 100.0

    def test_skill_lists_are_lists(self):
        r = client.post("/match", json={"resume_text": VALID_RESUME, "jd_text": VALID_JD})
        data = r.json()
        assert isinstance(data["matched_skills"], list)
        assert isinstance(data["missing_skills"], list)
        assert isinstance(data["extra_skills"], list)

    def test_rejects_empty_resume(self):
        r = client.post("/match", json={"resume_text": "", "jd_text": VALID_JD})
        assert r.status_code == 422

    def test_rejects_empty_jd(self):
        r = client.post("/match", json={"resume_text": VALID_RESUME, "jd_text": ""})
        assert r.status_code == 422

    def test_rejects_too_short_resume(self):
        r = client.post("/match", json={"resume_text": "too short", "jd_text": VALID_JD})
        assert r.status_code == 422

    def test_rejects_oversized_input(self):
        huge = "x " * 11000  # > 20_000 chars
        r = client.post("/match", json={"resume_text": huge, "jd_text": VALID_JD})
        assert r.status_code == 422

    def test_missing_field_returns_422(self):
        r = client.post("/match", json={"resume_text": VALID_RESUME})
        assert r.status_code == 422

    def test_non_json_body_returns_422(self):
        r = client.post("/match", content=b"not json", headers={"Content-Type": "application/json"})
        assert r.status_code == 422
