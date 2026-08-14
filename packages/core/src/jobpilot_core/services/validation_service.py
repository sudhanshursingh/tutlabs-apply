import json
import uuid
import datetime
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jobpilot_core.models.models import JobModel, JobValidationModel
from jobpilot_validation.freshness import FreshnessCalculator
from jobpilot_validation.company_validator import CompanyValidator
from jobpilot_validation.fraud_detector import FraudDetector

class JobValidationEngine:
    """Orchestrates comprehensive job validation, freshness scoring, company verification, and scam detection."""

    @staticmethod
    async def validate_job(db: AsyncSession, job_id: str) -> Optional[JobValidationModel]:
        stmt = select(JobModel).where(JobModel.id == job_id)
        result = await db.execute(stmt)
        job = result.scalar_one_or_none()

        if not job:
            return None

        job_dict = {
            "title": job.title,
            "company_name": job.company_name,
            "company_domain": job.company_domain,
            "location": job.location,
            "description": job.description,
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "experience_min": job.experience_min,
            "source_url": job.source_url
        }

        # 1. Freshness Score & Expiration check
        freshness_score, is_expired = FreshnessCalculator.calculate_freshness(job.posted_at, job.description)

        # 2. Company Verification check
        company_verified, company_score, company_signals = CompanyValidator.validate_company(
            company_name=job.company_name,
            company_domain=job.company_domain
        )

        # 3. Scam / Fraud Detection check
        scam_risk_score, is_scam, scam_signals = FraudDetector.calculate_scam_risk(job_dict)

        # Combine validation reasons
        all_reasons = company_signals + scam_signals
        if is_expired:
            all_reasons.append("Job posting flagged as expired")

        # Update or Create JobValidationModel entry
        val_stmt = select(JobValidationModel).where(JobValidationModel.job_id == job_id)
        val_result = await db.execute(val_stmt)
        existing_val = val_result.scalar_one_or_none()

        if existing_val:
            existing_val.freshness_score = freshness_score
            existing_val.company_verified = company_verified
            existing_val.scam_risk_score = scam_risk_score
            existing_val.is_expired = is_expired
            existing_val.validation_reasons = json.dumps(all_reasons)
            existing_val.validated_at = datetime.datetime.utcnow()
            validation = existing_val
        else:
            validation = JobValidationModel(
                id=f"val_{uuid.uuid4().hex[:8]}",
                job_id=job_id,
                freshness_score=freshness_score,
                company_verified=company_verified,
                scam_risk_score=scam_risk_score,
                is_expired=is_expired,
                is_duplicate=False,
                validation_reasons=json.dumps(all_reasons)
            )
            db.add(validation)

        # Update Job Status based on Validation Outcome
        if is_scam:
            job.status = "SCAM_SUSPECTED"
        elif is_expired:
            job.status = "EXPIRED"
        elif job.status != "DUPLICATE":
            job.status = "VALIDATED"

        job.last_verified_at = datetime.datetime.utcnow()

        await db.commit()
        await db.refresh(validation)
        return validation
