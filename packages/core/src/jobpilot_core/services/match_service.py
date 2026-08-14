import json
import uuid
import datetime
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jobpilot_core.models.models import JobModel, CandidateProfileModel, JobMatchModel
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_matching.engine import MatchEngine

class MatchService:
    """Orchestrates candidate-job matching using verified facts and multi-dimensional scoring."""

    @staticmethod
    async def match_candidate_and_job(
        db: AsyncSession,
        job_id: str,
        candidate_id: str
    ) -> Optional[JobMatchModel]:
        # 1. Fetch Candidate Profile & Verified Facts strictly
        profile = await CandidateService.get_profile(db, candidate_id)
        if not profile:
            return None

        import json
        profile_dict = {
            "id": profile.id,
            "total_experience_months": profile.total_experience_months,
            "target_roles": json.loads(profile.target_roles) if isinstance(profile.target_roles, str) else profile.target_roles,
            "target_min_salary": profile.target_min_salary,
            "preferred_locations": json.loads(profile.preferred_locations) if isinstance(profile.preferred_locations, str) else profile.preferred_locations,
            "current_location": profile.current_location,
            "preferred_company_types": json.loads(profile.preferred_company_types) if profile.preferred_company_types and isinstance(profile.preferred_company_types, str) else profile.preferred_company_types,
        }

        verified_facts_models = await CandidateService.get_verified_facts(db, candidate_id)
        verified_facts = [
            {"id": f.id, "category": f.category, "value": f.value, "verified": f.verified}
            for f in verified_facts_models
        ]

        # 2. Fetch Job Details
        job_stmt = select(JobModel).where(JobModel.id == job_id)
        job_result = await db.execute(job_stmt)
        job = job_result.scalar_one_or_none()

        if not job:
            return None

        skills_list = json.loads(job.required_skills) if isinstance(job.required_skills, str) else job.required_skills
        job_dict = {
            "title": job.title,
            "company_name": job.company_name,
            "location": job.location,
            "remote_type": job.remote_type,
            "experience_min": job.experience_min,
            "experience_max": job.experience_max,
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "description": job.description,
            "required_skills": skills_list
        }

        # 3. Calculate Match
        match_result = MatchEngine.calculate_match(profile_dict, verified_facts, job_dict)

        # 4. Save or Update JobMatchModel
        match_stmt = select(JobMatchModel).where(
            JobMatchModel.job_id == job_id,
            JobMatchModel.candidate_id == candidate_id
        )
        existing_res = await db.execute(match_stmt)
        existing_match = existing_res.scalar_one_or_none()

        matched_reqs_json = json.dumps(match_result.get("matched_requirements", []))
        missing_reqs_json = json.dumps(match_result.get("missing_requirements", []))

        if existing_match:
            existing_match.overall_match_score = match_result["overall_match_score"]
            existing_match.skill_score = match_result["skill_score"]
            existing_match.experience_score = match_result["experience_score"]
            existing_match.role_score = match_result["role_score"]
            existing_match.domain_score = match_result["domain_score"]
            existing_match.location_score = match_result["location_score"]
            existing_match.compensation_score = match_result["compensation_score"]
            existing_match.seniority_score = match_result["seniority_score"]
            existing_match.decision = match_result["decision"]
            existing_match.matched_requirements = matched_reqs_json
            existing_match.missing_requirements = missing_reqs_json
            existing_match.hard_rejection_reason = match_result.get("hard_rejection_reason")
            existing_match.calculated_at = datetime.datetime.utcnow()
            match_model = existing_match
        else:
            match_model = JobMatchModel(
                id=f"match_{uuid.uuid4().hex[:8]}",
                job_id=job_id,
                candidate_id=candidate_id,
                overall_match_score=match_result["overall_match_score"],
                skill_score=match_result["skill_score"],
                experience_score=match_result["experience_score"],
                role_score=match_result["role_score"],
                domain_score=match_result["domain_score"],
                location_score=match_result["location_score"],
                compensation_score=match_result["compensation_score"],
                seniority_score=match_result["seniority_score"],
                decision=match_result["decision"],
                matched_requirements=matched_reqs_json,
                missing_requirements=missing_reqs_json,
                hard_rejection_reason=match_result.get("hard_rejection_reason")
            )
            db.add(match_model)

        # Update Job Status if Qualified
        if match_result["decision"] in ["PRIORITY", "HIGH"] and job.status not in ["DUPLICATE", "SCAM_SUSPECTED"]:
            job.status = "QUALIFIED"
        elif match_result["decision"] == "REJECT" and job.status not in ["DUPLICATE", "SCAM_SUSPECTED"]:
            job.status = "REJECTED"

        await db.commit()
        await db.refresh(match_model)
        return match_model
