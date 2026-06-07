from pydantic import BaseModel, Field, field_validator


_MIN_LEN = 50
_MAX_LEN = 20_000


class MatchRequest(BaseModel):
    resume_text: str = Field(..., description="Plain-text résumé content")
    jd_text: str = Field(..., description="Plain-text job description")

    @field_validator("resume_text", "jd_text")
    @classmethod
    def validate_text(cls, v: str, info) -> str:
        stripped = v.strip()
        if len(stripped) < _MIN_LEN:
            raise ValueError(
                f"{info.field_name} must be at least {_MIN_LEN} characters"
            )
        if len(stripped) > _MAX_LEN:
            raise ValueError(
                f"{info.field_name} must not exceed {_MAX_LEN} characters"
            )
        return stripped


class MatchResponse(BaseModel):
    similarity_score: float = Field(
        ..., ge=0, le=100, description="Semantic similarity, 0–100 (not a hire probability)"
    )
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str]
    model_version: str


class HealthResponse(BaseModel):
    status: str


class VersionResponse(BaseModel):
    model: str
    git_sha: str
