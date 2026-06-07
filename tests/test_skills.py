"""Tests for skill extraction and diff logic."""
import pytest
from core.skills import extract_skills, skill_diff, SkillDiff

RESUME = (
    "Senior Python developer. "
    "Skills: Python, FastAPI, Docker, Kubernetes, PostgreSQL, React, "
    "AWS, scikit-learn, machine learning, REST API design, agile, GitHub Actions. "
    "Experience with k8s cluster management and CI/CD pipelines."
)

JD = (
    "We are hiring a Backend Engineer. "
    "Required: Python, FastAPI, Docker, Kubernetes, AWS, Redis, REST API, "
    "microservices, communication skills, Terraform. "
    "Nice to have: Spark, Go."
)


class TestExtractSkills:
    def test_extracts_known_skills(self):
        skills = extract_skills(RESUME)
        assert "python" in skills
        assert "docker" in skills
        assert "fastapi" in skills

    def test_synonym_k8s_maps_to_kubernetes(self):
        skills = extract_skills("Experience with k8s cluster management")
        assert "kubernetes" in skills

    def test_synonym_nodejs_maps_to_javascript(self):
        skills = extract_skills("Built apps with node.js and Express framework")
        assert "javascript" in skills

    def test_short_text_extracts_nothing_critical(self):
        # Very short text: just checks no crash
        skills = extract_skills("x" * 50)
        assert isinstance(skills, set)

    def test_extracts_multi_word_skill(self):
        skills = extract_skills(
            "Proficient in machine learning and deep learning techniques "
            "using scikit-learn and PyTorch frameworks."
        )
        assert "machine learning" in skills
        assert "scikit-learn" in skills or "sklearn" in skills

    def test_no_false_fastai_for_fastapi(self):
        """fastapi should not fuzzy-collide with fastai."""
        skills = extract_skills(
            "Backend APIs built with FastAPI and uvicorn. "
            "Deployed on Docker containers with CI via GitHub Actions."
        )
        assert "fastapi" in skills
        # fastai should NOT appear unless the word 'fastai' is literally present
        assert "fastai" not in skills


class TestSkillDiff:
    def test_matched_present_in_both(self):
        diff = skill_diff(RESUME, JD)
        assert "python" in diff.matched
        assert "docker" in diff.matched
        assert "kubernetes" in diff.matched

    def test_missing_in_jd_not_resume(self):
        diff = skill_diff(RESUME, JD)
        assert "terraform" in diff.missing
        assert "redis" in diff.missing

    def test_extra_in_resume_not_jd(self):
        diff = skill_diff(RESUME, JD)
        # postgresql not in JD
        assert "postgresql" in diff.extra

    def test_returns_named_tuple(self):
        diff = skill_diff(RESUME, JD)
        assert isinstance(diff, SkillDiff)
        assert isinstance(diff.matched, list)
        assert isinstance(diff.missing, list)
        assert isinstance(diff.extra, list)

    def test_sets_are_disjoint(self):
        diff = skill_diff(RESUME, JD)
        matched_set = set(diff.matched)
        missing_set = set(diff.missing)
        extra_set = set(diff.extra)
        assert matched_set.isdisjoint(missing_set)
        assert matched_set.isdisjoint(extra_set)
        assert missing_set.isdisjoint(extra_set)

    def test_perfect_match(self):
        text = (
            "Python developer with FastAPI and Docker experience, "
            "deploying on AWS with Kubernetes. REST API design, "
            "agile methodology, communication skills, great teamwork."
        )
        diff = skill_diff(text, text)
        assert diff.missing == []
        assert diff.extra == []
        assert len(diff.matched) > 0

    def test_no_overlap(self):
        resume = (
            "Ruby on Rails developer with experience in PHP, Laravel, "
            "MySQL databases and jQuery frontend work. Agile development "
            "using Kanban boards and strong communication skills."
        )
        jd = (
            "Machine learning engineer needed. Required: Python, PyTorch, "
            "TensorFlow, scikit-learn, Kubernetes, Docker, AWS, "
            "deep learning, NLP, transformer models, data pipelines."
        )
        diff = skill_diff(resume, jd)
        assert diff.matched == [] or len(diff.matched) < 3  # minimal overlap
