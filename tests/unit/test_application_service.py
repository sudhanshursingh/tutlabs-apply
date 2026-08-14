import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_core.services.job_service import JobService
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_applications.state_machine import ApplicationState

@pytest.mark.asyncio
async def test_application_service_pipeline():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # 1. Setup Candidate & Facts
        cand = await CandidateService.create_or_update_profile(session, {
            "id": "cand_app_test",
            "full_name": "App Dev",
            "email": "app@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        })
        await CandidateService.extract_facts_from_text(session, cand.id, "Java 17, Spring Boot, SQL", auto_verify=True)

        # 2. Setup Qualified Job
        raw_job = {
            "id": "job_app_test",
            "title": "Java Developer",
            "company": "AppCorp",
            "domain": "appcorp.com",
            "location": "Mumbai",
            "experience_min": 2,
            "salary_min": 1400000,
            "salary_max": 1800000,
            "description": "Looking for Java Spring Boot backend developer.",
            "required_skills": ["Java", "Spring Boot"]
        }
        job = await JobService.ingest_raw_job(session, raw_job, source="direct_ats")

        # 3. Create Application
        app = await ApplicationService.create_application(session, candidate_id=cand.id, job_id=job.id, source="direct_ats")
        assert app.status == ApplicationState.DISCOVERED

        # 4. Advance Application Pipeline
        advanced_app = await ApplicationService.advance_application_pipeline(session, app.id)
        assert advanced_app.status == ApplicationState.SUBMITTED
        assert advanced_app.match_score >= 80.0
        assert advanced_app.validation_score == 80.0
        assert advanced_app.resume_version_id != ""

        # 5. Verify Immutable Event Audit Logs
        events = await ApplicationService.get_application_events(session, app.id)
        event_types = [e.event_type for e in events]
        assert "APPLICATION_CREATED" in event_types
        assert "JOB_VALIDATED" in event_types
        assert "MATCH_SCORED" in event_types
        assert "RESUME_GENERATED" in event_types
        assert "SUBMISSION_COMPLETED" in event_types
