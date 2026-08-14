import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_core.services.job_service import JobService
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_core.services.analytics_service import AnalyticsService

@pytest.mark.asyncio
async def test_analytics_service_metrics():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # 1. Setup Candidate & Job
        cand = await CandidateService.create_or_update_profile(session, {
            "id": "cand_analytics_test",
            "full_name": "Analytics Dev",
            "email": "analytics@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        })
        await CandidateService.extract_facts_from_text(session, cand.id, "Java 17, Spring Boot, SQL", auto_verify=True)

        job = await JobService.ingest_raw_job(session, {
            "id": "job_analytics_test",
            "title": "Java Developer",
            "company": "AnalyticsCorp",
            "domain": "analyticscorp.com",
            "location": "Mumbai",
            "description": "Looking for Java Spring Boot developer.",
            "required_skills": ["Java", "Spring Boot"]
        }, source="direct_ats")

        # 2. Create and advance application
        app = await ApplicationService.create_application(session, candidate_id=cand.id, job_id=job.id, source="direct_ats")
        await ApplicationService.advance_application_pipeline(session, app.id)

        # 3. Calculate metrics
        metrics = await AnalyticsService.get_system_metrics(session)
        assert metrics["total_jobs_ingested"] >= 1
        assert metrics["total_applications"] >= 1
        assert metrics["submitted_applications"] >= 1
        assert metrics["benchmark_accuracy"]["deduplication_accuracy_pct"] == 100.0

        # 4. Fetch scrubbed audit logs
        logs = await AnalyticsService.get_scrubbed_audit_logs(session, limit=10)
        assert len(logs) >= 5
