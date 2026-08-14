import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from jobpilot_core.db.database import get_db
from jobpilot_core.services.match_service import MatchService
from jobpilot_core.models.models import JobMatchModel

router = APIRouter(prefix="/api/jobs", tags=["Matching"])

class MatchResponseSchema(BaseModel):
    id: str
    job_id: str
    candidate_id: str
    overall_match_score: float
    skill_score: float
    experience_score: float
    role_score: float
    domain_score: float
    location_score: float
    compensation_score: float
    seniority_score: float
    decision: str
    matched_requirements: List[str]
    missing_requirements: List[str]
    hard_rejection_reason: Optional[str] = None

@router.post("/{job_id}/match/{candidate_id}", response_model=MatchResponseSchema)
async def match_job(
    job_id: str,
    candidate_id: str,
    db: AsyncSession = Depends(get_db)
):
    match_model = await MatchService.match_candidate_and_job(db, job_id, candidate_id)
    if not match_model:
        raise HTTPException(status_code=404, detail="Candidate profile or Job not found")

    matched_reqs = json.loads(match_model.matched_requirements) if isinstance(match_model.matched_requirements, str) else match_model.matched_requirements
    missing_reqs = json.loads(match_model.missing_requirements) if isinstance(match_model.missing_requirements, str) else match_model.missing_requirements

    return MatchResponseSchema(
        id=match_model.id,
        job_id=match_model.job_id,
        candidate_id=match_model.candidate_id,
        overall_match_score=match_model.overall_match_score,
        skill_score=match_model.skill_score,
        experience_score=match_model.experience_score,
        role_score=match_model.role_score,
        domain_score=match_model.domain_score,
        location_score=match_model.location_score,
        compensation_score=match_model.compensation_score,
        seniority_score=match_model.seniority_score,
        decision=match_model.decision,
        matched_requirements=matched_reqs,
        missing_requirements=missing_reqs,
        hard_rejection_reason=match_model.hard_rejection_reason
    )

@router.get("/{job_id}/match", response_model=MatchResponseSchema)
async def get_job_match(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(JobMatchModel).where(JobMatchModel.job_id == job_id)
    result = await db.execute(stmt)
    match_model = result.scalar_one_or_none()

    if not match_model:
        raise HTTPException(status_code=404, detail="Match record not found for this job")

    matched_reqs = json.loads(match_model.matched_requirements) if isinstance(match_model.matched_requirements, str) else match_model.matched_requirements
    missing_reqs = json.loads(match_model.missing_requirements) if isinstance(match_model.missing_requirements, str) else match_model.missing_requirements

    return MatchResponseSchema(
        id=match_model.id,
        job_id=match_model.job_id,
        candidate_id=match_model.candidate_id,
        overall_match_score=match_model.overall_match_score,
        skill_score=match_model.skill_score,
        experience_score=match_model.experience_score,
        role_score=match_model.role_score,
        domain_score=match_model.domain_score,
        location_score=match_model.location_score,
        compensation_score=match_model.compensation_score,
        seniority_score=match_model.seniority_score,
        decision=match_model.decision,
        matched_requirements=matched_reqs,
        missing_requirements=missing_reqs,
        hard_rejection_reason=match_model.hard_rejection_reason
    )
