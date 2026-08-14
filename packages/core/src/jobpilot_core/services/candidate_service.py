import re
import uuid
import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from jobpilot_core.models.models import CandidateProfileModel, CandidateFactModel
from jobpilot_core.schemas.schemas import CandidateProfileSchema, CandidateFactSchema

class CandidateService:
    """Service handling Candidate Profiles and Verified Fact operations."""

    @staticmethod
    async def create_or_update_profile(
        db: AsyncSession,
        profile_data: Dict[str, Any]
    ) -> CandidateProfileModel:
        candidate_id = profile_data.get("id") or f"cand_{uuid.uuid4().hex[:8]}"
        stmt = select(CandidateProfileModel).where(CandidateProfileModel.id == candidate_id)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()

        preferred_locations = profile_data.get("preferred_locations", [])
        if isinstance(preferred_locations, list):
            import json
            preferred_locations = json.dumps(preferred_locations)

        target_roles = profile_data.get("target_roles", [])
        if isinstance(target_roles, list):
            import json
            target_roles = json.dumps(target_roles)

        preferred_company_types = profile_data.get("preferred_company_types", [])
        if isinstance(preferred_company_types, list):
            import json
            preferred_company_types = json.dumps(preferred_company_types)

        if existing:
            existing.full_name = profile_data.get("full_name", existing.full_name)
            existing.email = profile_data.get("email", existing.email)
            existing.phone = profile_data.get("phone", existing.phone)
            existing.current_location = profile_data.get("current_location", existing.current_location)
            existing.preferred_locations = preferred_locations
            existing.total_experience_months = profile_data.get("total_experience_months", existing.total_experience_months)
            existing.target_roles = target_roles
            existing.target_min_salary = profile_data.get("target_min_salary", existing.target_min_salary)
            existing.target_max_salary = profile_data.get("target_max_salary", existing.target_max_salary)
            existing.preferred_company_types = preferred_company_types
            existing.work_authorization = profile_data.get("work_authorization", existing.work_authorization)
            existing.updated_at = datetime.datetime.utcnow()
            profile = existing
        else:
            profile = CandidateProfileModel(
                id=candidate_id,
                user_id=profile_data.get("user_id", "usr_default"),
                full_name=profile_data.get("full_name", "Unknown Candidate"),
                email=profile_data.get("email", ""),
                phone=profile_data.get("phone", ""),
                current_location=profile_data.get("current_location", ""),
                preferred_locations=preferred_locations,
                total_experience_months=profile_data.get("total_experience_months", 0),
                target_roles=target_roles,
                target_min_salary=profile_data.get("target_min_salary", 0),
                target_max_salary=profile_data.get("target_max_salary"),
                preferred_company_types=preferred_company_types,
                work_authorization=profile_data.get("work_authorization", "Eligible"),
            )
            db.add(profile)

        await db.commit()
        await db.refresh(profile)
        return profile

    @staticmethod
    async def get_profile(db: AsyncSession, candidate_id: str) -> Optional[CandidateProfileModel]:
        stmt = select(CandidateProfileModel).where(CandidateProfileModel.id == candidate_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def add_fact(
        db: AsyncSession,
        candidate_id: str,
        category: str,
        value: str,
        source: str = "candidate_input",
        verified: bool = False
    ) -> CandidateFactModel:
        fact = CandidateFactModel(
            id=f"fact_{uuid.uuid4().hex[:8]}",
            candidate_id=candidate_id,
            category=category.lower(),
            value=value.strip(),
            source=source,
            verified=verified,
            confidence=1.0 if verified else 0.8,
            allowed_to_use=True
        )
        db.add(fact)
        await db.commit()
        await db.refresh(fact)
        return fact

    @staticmethod
    async def extract_facts_from_text(
        db: AsyncSession,
        candidate_id: str,
        raw_text: str,
        source: str = "resume_text",
        auto_verify: bool = False
    ) -> List[CandidateFactModel]:
        """Extract candidate facts from raw resume/text using rule-based parsing."""
        created_facts = []

        # Common tech skills regex parser
        known_skills = [
            "Java", "Java 17", "Java 11", "Java 8", "Spring Boot", "Spring MVC", "Hibernate",
            "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Kafka", "Docker", "Kubernetes",
            "AWS", "GCP", "Python", "FastAPI", "pytest", "Playwright", "Selenium", "Git",
            "REST API", "Microservices", "JavaScript", "TypeScript", "React", "Next.js"
        ]

        extracted_skills = set()
        for skill in known_skills:
            pattern = rf"\b{re.escape(skill)}\b"
            if re.search(pattern, raw_text, re.IGNORECASE):
                extracted_skills.add(skill)

        for skill in extracted_skills:
            fact = await CandidateService.add_fact(
                db, candidate_id, category="skill", value=skill, source=source, verified=auto_verify
            )
            created_facts.append(fact)

        # Extract achievements / metrics (e.g. lines with numbers or percentages)
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        for line in lines:
            if re.search(r"(\b\d+\%|\b\d+\+\s*(releases|users|microservices|apis|tests|projects))", line, re.IGNORECASE):
                fact = await CandidateService.add_fact(
                    db, candidate_id, category="achievement", value=line, source=source, verified=auto_verify
                )
                created_facts.append(fact)

        return created_facts

    @staticmethod
    async def parse_and_import_resume_file(
        db: AsyncSession,
        candidate_id: str,
        file_bytes: bytes,
        filename: str
    ) -> Dict[str, Any]:
        """Parses PDF/DOCX resume file, auto-extracts candidate profile & auto-verifies facts."""
        from jobpilot_resume import ResumeParser
        raw_text = ResumeParser.extract_text_from_bytes(file_bytes, filename)

        # 1. Basic detail extraction via regex
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", raw_text)
        email = email_match.group(0) if email_match else ""

        phone_match = re.search(r"(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}", raw_text)
        phone = phone_match.group(0) if phone_match else ""

        # Experience extraction heuristic (e.g. '5 years of experience')
        exp_match = re.search(r"(\d+)\+?\s*years?\s+(of\s+)?experience", raw_text, re.IGNORECASE)
        total_exp_months = int(exp_match.group(1)) * 12 if exp_match else 36  # Default fallback 3 years

        lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
        full_name = lines[0] if lines else "Candidate Profile"

        # Update/Create candidate profile
        profile = await CandidateService.create_or_update_profile(db, {
            "id": candidate_id,
            "full_name": full_name,
            "email": email or f"{candidate_id}@example.com",
            "phone": phone or "+1-555-0199",
            "current_location": "Remote / Hybrid",
            "preferred_locations": ["Remote", "Bangalore", "Mumbai"],
            "total_experience_months": total_exp_months,
            "target_roles": ["Senior Backend Engineer", "Software Engineer"],
            "target_min_salary": 1200000,
            "target_max_salary": 2500000,
            "work_authorization": "Eligible"
        })

        # Extract verified facts from resume
        facts = await CandidateService.extract_facts_from_text(
            db, candidate_id=candidate_id, raw_text=raw_text, source=f"uploaded_{filename}", auto_verify=True
        )

        return {
            "profile": profile,
            "facts": facts,
            "raw_text_length": len(raw_text)
        }


    @staticmethod
    async def mark_fact_verified(
        db: AsyncSession,
        fact_id: str,
        verified: bool = True
    ) -> Optional[CandidateFactModel]:
        stmt = select(CandidateFactModel).where(CandidateFactModel.id == fact_id)
        result = await db.execute(stmt)
        fact = result.scalar_one_or_none()
        if fact:
            fact.verified = verified
            fact.confidence = 1.0 if verified else 0.5
            await db.commit()
            await db.refresh(fact)
        return fact

    @staticmethod
    async def get_verified_facts(
        db: AsyncSession,
        candidate_id: str,
        category: Optional[str] = None
    ) -> List[CandidateFactModel]:
        """STRICT FACT GUARD: Returns ONLY facts where verified == True."""
        stmt = select(CandidateFactModel).where(
            CandidateFactModel.candidate_id == candidate_id,
            CandidateFactModel.verified == True,
            CandidateFactModel.allowed_to_use == True
        )
        if category:
            stmt = stmt.where(CandidateFactModel.category == category.lower())

        result = await db.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def get_all_facts(
        db: AsyncSession,
        candidate_id: str
    ) -> List[CandidateFactModel]:
        stmt = select(CandidateFactModel).where(CandidateFactModel.candidate_id == candidate_id)
        result = await db.execute(stmt)
        return list(result.scalars().all())
