import json
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_core.services.job_service import JobService
from jobpilot_core.services.validation_service import JobValidationEngine
from jobpilot_core.models.models import JobModel

@pytest.mark.asyncio
async def test_golden_dataset_validation_benchmark():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    with open("data/fixtures/jobs/100_golden_jds.json", "r") as f:
        golden_jobs = json.load(f)

    assert len(golden_jobs) == 100

    scam_detected_count = 0
    expired_detected_count = 0
    total_scam_seeded = 0
    total_expired_seeded = 0

    async with async_session() as session:
        for raw_job in golden_jobs:
            job = await JobService.ingest_raw_job(session, raw_job, source=raw_job.get("source", "direct_ats"))
            validation = await JobValidationEngine.validate_job(session, job.id)

            expected_cat = raw_job.get("expected_category")
            if expected_cat == "SCAM":
                total_scam_seeded += 1
                if validation.scam_risk_score >= 60 or job.status == "SCAM_SUSPECTED":
                    scam_detected_count += 1
            elif expected_cat == "EXPIRED":
                total_expired_seeded += 1
                if validation.is_expired or job.status == "EXPIRED":
                    expired_detected_count += 1

    scam_accuracy = (scam_detected_count / total_scam_seeded) * 100.0 if total_scam_seeded > 0 else 100.0
    expired_accuracy = (expired_detected_count / total_expired_seeded) * 100.0 if total_expired_seeded > 0 else 100.0

    print(f"\nScam Detection Accuracy: {scam_accuracy:.2f}% ({scam_detected_count}/{total_scam_seeded})")
    print(f"Expired Detection Accuracy: {expired_accuracy:.2f}% ({expired_detected_count}/{total_expired_seeded})")

    assert scam_accuracy == 100.0
    assert expired_accuracy == 100.0
