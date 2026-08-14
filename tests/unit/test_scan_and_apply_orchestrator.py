import pytest
from jobpilot_core.services.orchestrator_service import ScanAndApplyOrchestrator
from jobpilot_core.services.candidate_service import CandidateService

@pytest.mark.asyncio

async def test_scan_and_apply_orchestrator():
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
    from jobpilot_core.db.database import Base

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db_session:
        # Set up candidate with verified skills
        cand = await CandidateService.create_or_update_profile(db_session, {
            "id": "cand_orch_test",
            "full_name": "Test Candidate",
            "email": "test.cand@example.com",
            "total_experience_months": 48,
            "target_roles": ["Software Engineer", "Backend Engineer"],
            "work_authorization": "Eligible"
        })

        # Add verified facts
        await CandidateService.add_fact(db_session, cand.id, "skill", "Java 17", verified=True)
        await CandidateService.add_fact(db_session, cand.id, "skill", "Spring Boot", verified=True)
        await CandidateService.add_fact(db_session, cand.id, "skill", "PostgreSQL", verified=True)

        summary = await ScanAndApplyOrchestrator.run_scan_and_apply(
            db_session,
            candidate_id=cand.id,
            platform_names=["direct_ats", "naukri"],
            min_match_score=60.0
        )

        assert summary["candidate_id"] == cand.id
        assert summary["jobs_discovered"] > 0
        assert summary["jobs_qualified"] > 0
        assert summary["applications_submitted_auto"] + summary["human_tasks_queued"] > 0

