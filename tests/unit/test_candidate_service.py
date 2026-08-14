import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from jobpilot_core.db.database import Base
from jobpilot_core.services.candidate_service import CandidateService

@pytest.mark.asyncio
async def test_candidate_profile_and_fact_guard():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # 1. Create Profile
        profile_data = {
            "id": "cand_unit_1",
            "full_name": "Antigravity Dev",
            "email": "dev@example.com",
            "phone": "+919876543210",
            "current_location": "Mumbai",
            "preferred_locations": ["Mumbai", "Remote"],
            "total_experience_months": 24,
            "target_roles": ["Java Developer", "SDET"],
            "target_min_salary": 1200000,
            "work_authorization": "India Resident"
        }
        profile = await CandidateService.create_or_update_profile(session, profile_data)
        assert profile.id == "cand_unit_1"
        assert profile.full_name == "Antigravity Dev"

        # 2. Extract facts from resume text (unverified by default)
        resume_text = """
        Experienced Software Engineer with 2+ years of experience in Java 17, Spring Boot, SQL, and Playwright.
        Handled 20+ production releases for banking payment systems.
        """
        facts = await CandidateService.extract_facts_from_text(
            session, candidate_id="cand_unit_1", raw_text=resume_text, auto_verify=False
        )
        assert len(facts) > 0
        unverified_skills = [f for f in facts if f.category == "skill"]
        assert any(f.value == "Java 17" for f in unverified_skills)
        assert all(f.verified is False for f in facts)

        # 3. Test Verified Fact Guard: get_verified_facts must return EMPTY list when no facts are verified
        verified_facts = await CandidateService.get_verified_facts(session, candidate_id="cand_unit_1")
        assert len(verified_facts) == 0

        # 4. Mark specific facts as verified
        fact_to_verify = unverified_skills[0]
        verified_fact = await CandidateService.mark_fact_verified(session, fact_to_verify.id, verified=True)
        assert verified_fact.verified is True
        assert verified_fact.confidence == 1.0

        # 5. Test Verified Fact Guard again: get_verified_facts MUST now return ONLY verified facts
        verified_facts = await CandidateService.get_verified_facts(session, candidate_id="cand_unit_1")
        assert len(verified_facts) == 1
        assert verified_facts[0].id == fact_to_verify.id
        assert verified_facts[0].verified is True
