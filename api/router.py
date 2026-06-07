import logging
import time
import uuid

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from api.schemas import HealthResponse, MatchRequest, MatchResponse, VersionResponse
from core.match import GIT_SHA, get_match_service
from core.skills import skill_diff

logger = logging.getLogger("resume_screener")

router = APIRouter()


@router.post("/match", response_model=MatchResponse)
async def match(req: MatchRequest, request: Request) -> MatchResponse:
    request_id = str(uuid.uuid4())[:8]
    t0 = time.perf_counter()

    svc = get_match_service()
    result = svc.score(req.resume_text, req.jd_text)
    diff = skill_diff(req.resume_text, req.jd_text)

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    logger.info(
        "match request_id=%s score=%.1f matched=%d missing=%d extra=%d "
        "resume_len=%d jd_len=%d latency_ms=%.1f",
        request_id,
        result.similarity_score,
        len(diff.matched),
        len(diff.missing),
        len(diff.extra),
        len(req.resume_text),
        len(req.jd_text),
        latency_ms,
    )

    return MatchResponse(
        similarity_score=result.similarity_score,
        matched_skills=diff.matched,
        missing_skills=diff.missing,
        extra_skills=diff.extra,
        model_version=result.model_version,
    )


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/version", response_model=VersionResponse)
async def version() -> VersionResponse:
    svc = get_match_service()
    return VersionResponse(model=svc._model_version, git_sha=GIT_SHA)
