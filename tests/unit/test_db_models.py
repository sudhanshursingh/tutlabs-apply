import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_core.models.models import CandidateProfileModel, CandidateFactModel, JobModel

@pytest.mark.asyncio
async def test_database_crud():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # Create Candidate Profile
        profile = CandidateProfileModel(
            id="cand_test",
            user_id="usr_test",
            full_name="Test Candidate",
            email="test@example.com",
            phone="+919999999999",
            current_location="Mumbai",
            preferred_locations='["Mumbai", "Remote"]',
            total_experience_months=24,
            target_roles='["Java Developer"]',
            target_min_salary=1200000,
            work_authorization="India Resident"
        )
        session.add(profile)

        # Create Verified Fact
        fact = CandidateFactModel(
            id="fact_test",
            candidate_id="cand_test",
            category="skill",
            value="Java 17",
            source="resume",
            verified=True
        )
        session.add(fact)

        # Create Job
        job = JobModel(
            id="job_test",
            source="direct_ats",
            source_job_id="ats_001",
            source_url="https://example.com/job/1",
            title="Java Backend Engineer",
            company_name="Acme Corp",
            location="Mumbai",
            remote_type="hybrid",
            description="Looking for Java developer",
            required_skills='["Java", "SQL"]',
            employment_type="full_time",
            status="DISCOVERED"
        )
        session.add(job)

        await session.commit()

    # Query & Assert
    async with async_session() as session:
        db_profile = await session.get(CandidateProfileModel, "cand_test")
        assert db_profile is not None
        assert db_profile.full_name == "Test Candidate"

        db_job = await session.get(JobModel, "job_test")
        assert db_job is not None
        assert db_job.title == "Java Backend Engineer"
