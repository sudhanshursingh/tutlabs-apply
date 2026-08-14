import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from jobpilot_core.db.database import get_db
from jobpilot_core.services.validation_service import JobValidationEngine
from jobpilot_core.models.models import JobValidationModel

router = APIRouter(prefix="/api/jobs", tags=["Validation"])

class ValidationResponseSchema(BaseModel):
    id: str
    job_id: str
    freshness_score: int
    company_verified: bool
    scam_risk_score: int
    is_expired: bool
    is_duplicate: bool
    duplicate_of_job_id: Optional[str] = None
    validation_reasons: List[str]

@router.post("/{job_id}/validate", response_model=ValidationResponseSchema)
async def validate_job(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    validation = await JobValidationEngine.validate_job(db, job_id)
    if not validation:
        raise HTTPException(status_code=404, detail="Job not found")

    reasons = json.loads(validation.validation_reasons) if isinstance(validation.validation_reasons, str) else validation.validation_reasons
    return ValidationResponseSchema(
        id=validation.id,
        job_id=validation.job_id,
        freshness_score=validation.freshness_score,
        company_verified=validation.company_verified,
        scam_risk_score=validation.scam_risk_score,
        is_expired=validation.is_expired,
        is_duplicate=validation.is_duplicate,
        duplicate_of_job_id=validation.duplicate_of_job_id,
        validation_reasons=reasons
    )

@router.get("/{job_id}/validation", response_model=ValidationResponseSchema)
async def get_job_validation(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(JobValidationModel).where(JobValidationModel.job_id == job_id)
    result = await db.execute(stmt)
    validation = result.scalar_one_or_none()

    if not validation:
        # Run validation on-the-fly if not existing yet
        validation = await JobValidationEngine.validate_job(db, job_id)
        if not validation:
            raise HTTPException(status_code=404, detail="Job validation record not found")

    reasons = json.loads(validation.validation_reasons) if isinstance(validation.validation_reasons, str) else validation.validation_reasons
    return ValidationResponseSchema(
        id=validation.id,
        job_id=validation.job_id,
        freshness_score=validation.freshness_score,
        company_verified=validation.company_verified,
        scam_risk_score=validation.scam_risk_score,
        is_expired=validation.is_expired,
        is_duplicate=validation.is_duplicate,
        duplicate_of_job_id=validation.duplicate_of_job_id,
        validation_reasons=reasons
    )
