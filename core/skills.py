"""Skill extraction via curated dictionary + fuzzy/synonym matching."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import NamedTuple

from rapidfuzz import fuzz

_DATA_DIR = Path(__file__).parent.parent / "data" / "skills"


def _load_skills() -> list[str]:
    with open(_DATA_DIR / "skills.json") as f:
        cats = json.load(f)
    skills: list[str] = []
    for items in cats.values():
        skills.extend(items)
    return sorted(set(skills))


def _load_synonyms() -> dict[str, str]:
    with open(_DATA_DIR / "synonyms.json") as f:
        return json.load(f)


_SKILLS: list[str] = _load_skills()
_SYNONYMS: dict[str, str] = _load_synonyms()

# Precompile a canonical lookup: synonym_value → canonical skill name
# Also ensure all synonym targets appear in the master list
_CANONICAL: dict[str, str] = {}
for _syn, _canon in _SYNONYMS.items():
    _CANONICAL[_syn.lower()] = _canon.lower()
    if _canon.lower() not in _SKILLS:
        _SKILLS.append(_canon.lower())

FUZZY_THRESHOLD = 88  # rapidfuzz partial_ratio threshold


def _normalize(text: str) -> str:
    """Lowercase + collapse whitespace."""
    return re.sub(r"\s+", " ", text.lower().strip())


def _tokenize(text: str) -> list[str]:
    """
    Extract candidate n-grams (1–4 words) from text for skill matching.
    Works on the raw lowercased text to catch multi-word skills.
    """
    words = re.findall(r"[a-z0-9#.+/\-]+", _normalize(text))
    candidates: list[str] = []
    for n in range(1, 5):
        for i in range(len(words) - n + 1):
            candidates.append(" ".join(words[i : i + n]))
    return candidates


def _resolve_synonym(candidate: str) -> str:
    """Map a candidate through the synonym table if it matches."""
    return _CANONICAL.get(candidate, candidate)


def _best_skill_match(candidate: str) -> str | None:
    """Return the best-matching skill for candidate, or None if below threshold."""
    # Exact match wins immediately
    if candidate in _SKILLS:
        return candidate
    # Find highest-ratio fuzzy match above threshold (both sides >= 4 chars)
    if len(candidate) < 4:
        return None
    best_skill: str | None = None
    best_ratio = FUZZY_THRESHOLD - 1
    for skill in _SKILLS:
        if len(skill) < 4:
            continue
        r = fuzz.ratio(candidate, skill)
        if r > best_ratio:
            best_ratio = r
            best_skill = skill
    return best_skill


def extract_skills(text: str) -> set[str]:
    """Return the set of known skills mentioned in *text*."""
    candidates = _tokenize(text)
    found: set[str] = set()
    for raw_candidate in candidates:
        candidate = _resolve_synonym(raw_candidate)
        match = _best_skill_match(candidate)
        if match:
            found.add(match)
    return found


class SkillDiff(NamedTuple):
    matched: list[str]   # in JD and in resume
    missing: list[str]   # in JD but not in resume
    extra: list[str]     # in resume but not in JD


def skill_diff(resume_text: str, jd_text: str) -> SkillDiff:
    """Compute the three-way skill diff between resume and JD."""
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)
    extra = sorted(resume_skills - jd_skills)
    return SkillDiff(matched=matched, missing=missing, extra=extra)
