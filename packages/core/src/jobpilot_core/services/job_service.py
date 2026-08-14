import json
import uuid
import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jobpilot_core.models.models import JobModel, JobSnapshotModel, JobValidationModel
from jobpilot_validation.normalizer import JobNormalizer
from jobpilot_validation.deduplicator import JobDeduplicator

class JobService:
    """Service handling Job Ingestion, Normalization, Snapshots, and Deduplication."""

    @staticmethod
    async def ingest_raw_job(
        db: AsyncSession,
        raw_payload: Dict[str, Any],
        source: str = "direct_ats"
    ) -> JobModel:
        # 1. Normalize job payload
        normalized = JobNormalizer.normalize(raw_payload, source=source)
        job_id = f"job_{uuid.uuid4().hex[:8]}"

        # 2. Check for duplicates against existing DB jobs
        existing_stmt = select(JobModel)
        result = await db.execute(existing_stmt)
        existing_jobs = result.scalars().all()

        existing_dicts = [
            {
                "id": j.id,
                "title": j.title,
                "company_name": j.company_name,
                "normalized_company_name": JobNormalizer.normalize_company_name(j.company_name),
                "location": j.location,
                "remote_type": j.remote_type,
                "description": j.description,
            }
            for j in existing_jobs
        ]

        is_duplicate, duplicate_of_id, sim_score = JobDeduplicator.check_duplicate(
            normalized, existing_dicts, threshold=0.75
        )

        # 3. Create Job Record
        required_skills_json = json.dumps(normalized.get("required_skills", []))
        job = JobModel(
            id=job_id,
            source=source,
            source_job_id=normalized.get("source_job_id", "raw_001"),
            source_url=normalized.get("source_url", "https://example.com"),
            title=normalized.get("title"),
            company_name=normalized.get("company_name"),
            company_domain=normalized.get("company_domain"),
            location=normalized.get("location"),
            remote_type=normalized.get("remote_type"),
            experience_min=normalized.get("experience_min", 0),
            experience_max=normalized.get("experience_max"),
            salary_min=normalized.get("salary_min"),
            salary_max=normalized.get("salary_max"),
            description=normalized.get("description"),
            required_skills=required_skills_json,
            employment_type=normalized.get("employment_type", "full_time"),
            status="DUPLICATE" if is_duplicate else "NORMALIZED"
        )
        db.add(job)

        # 4. Save Raw Snapshot
        snapshot = JobSnapshotModel(
            id=f"snap_{uuid.uuid4().hex[:8]}",
            job_id=job_id,
            raw_payload=json.dumps(raw_payload)
        )
        db.add(snapshot)

        # 5. Create Job Validation Entry with Deduplication metadata
        validation_reasons = []
        if is_duplicate:
            validation_reasons.append(f"Flagged duplicate of {duplicate_of_id} with similarity {sim_score}")
        else:
            validation_reasons.append("Normalization complete, no duplicate found")

        validation = JobValidationModel(
            id=f"val_{uuid.uuid4().hex[:8]}",
            job_id=job_id,
            freshness_score=100,
            company_verified=True if normalized.get("company_domain") else False,
            scam_risk_score=0,
            is_expired=False,
            is_duplicate=is_duplicate,
            duplicate_of_job_id=duplicate_of_id,
            validation_reasons=json.dumps(validation_reasons)
        )
        db.add(validation)

        await db.commit()
        await db.refresh(job)
        return job

    @staticmethod
    async def get_jobs(
        db: AsyncSession,
        include_duplicates: bool = False,
        status: Optional[str] = None
    ) -> List[JobModel]:
        stmt = select(JobModel)
        if not include_duplicates:
            stmt = stmt.where(JobModel.status != "DUPLICATE")
        if status:
            stmt = stmt.where(JobModel.status == status)

        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_job_by_id(db: AsyncSession, job_id: str) -> Optional[JobModel]:
        stmt = select(JobModel).where(JobModel.id == job_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
