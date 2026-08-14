import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_core.services.job_service import JobService
from jobpilot_core.services.application_service import ApplicationService
from jobpilot_core.services.human_task_service import HumanTaskService
from jobpilot_applications.state_machine import ApplicationState

@pytest.mark.asyncio
async def test_human_task_service_lifecycle():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # 1. Setup Candidate & Job on Naukri (Human-Assisted Source)
        cand = await CandidateService.create_or_update_profile(session, {
            "id": "cand_task_test",
            "full_name": "Human Reviewer",
            "email": "reviewer@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "total_experience_months": 24,
            "target_roles": ["Java Developer"],
            "target_min_salary": 1200000
        })
        await CandidateService.extract_facts_from_text(session, cand.id, "Java 17, Spring Boot, SQL", auto_verify=True)

        job = await JobService.ingest_raw_job(session, {
            "id": "job_naukri_task",
            "title": "Java Developer",
            "company": "NaukriCorp",
            "domain": "naukricorp.com",
            "location": "Mumbai",
            "description": "Building Java Spring Boot backend developer.",
            "required_skills": ["Java", "Spring Boot"]
        }, source="naukri")

        # 2. Create and Advance Application Pipeline -> Pauses at HUMAN_INTERVENTION_REQUIRED
        app = await ApplicationService.create_application(session, candidate_id=cand.id, job_id=job.id, source="naukri")
        advanced_app = await ApplicationService.advance_application_pipeline(session, app.id)
        assert advanced_app.status == ApplicationState.HUMAN_INTERVENTION_REQUIRED

        # 3. Query Pending Human Tasks
        pending_tasks = await HumanTaskService.get_pending_tasks(session)
        assert len(pending_tasks) >= 1
        target_task = pending_tasks[0]
        assert target_task.application_id == app.id
        assert target_task.task_type == "SUBMIT"
        assert target_task.status == "PENDING"

        # 4. Resolve Human Task -> Resumes application to SUBMITTED
        resolved_task = await HumanTaskService.resolve_task(session, target_task.id, {"action": "APPROVED", "notes": "Reviewed by candidate"})
        assert resolved_task.status == "RESOLVED"

        # Verify application status was updated to SUBMITTED
        events = await ApplicationService.get_application_events(session, app.id)
        event_types = [e.event_type for e in events]
        assert "HUMAN_TASK_RESOLVED" in event_types
        assert "SUBMISSION_COMPLETED" in event_types
