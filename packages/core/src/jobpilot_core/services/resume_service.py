import json
import uuid
import os
import datetime
from typing import Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jobpilot_core.models.models import JobModel, CandidateProfileModel, ResumeVersionModel
from jobpilot_core.services.candidate_service import CandidateService
from jobpilot_resume.tailor import ResumeTailor
from jobpilot_resume.integrity_guard import ResumeIntegrityGuard
from jobpilot_resume.pdf_builder import PDFResumeBuilder

class ResumeService:
    """Orchestrates candidate resume tailoring, zero-hallucination integrity verification, and PDF rendering."""

    @staticmethod
    async def generate_tailored_resume(
        db: AsyncSession,
        candidate_id: str,
        job_id: str,
        unverified_skill_override: Optional[str] = None
    ) -> Tuple[ResumeVersionModel, Dict[str, Any]]:
        # 1. Fetch Candidate Profile & Verified Facts
        profile = await CandidateService.get_profile(db, candidate_id)
        if not profile:
            raise ValueError(f"Candidate profile '{candidate_id}' not found")

        profile_dict = {
            "full_name": profile.full_name,
            "email": profile.email,
            "phone": profile.phone,
            "current_location": profile.current_location,
            "total_experience_months": profile.total_experience_months
        }

        verified_facts_models = await CandidateService.get_verified_facts(db, candidate_id)
        verified_facts = [
            {"id": f.id, "category": f.category, "value": f.value, "verified": f.verified}
            for f in verified_facts_models
        ]

        # 2. Fetch Job Listing
        job_stmt = select(JobModel).where(JobModel.id == job_id)
        job_res = await db.execute(job_stmt)
        job = job_res.scalar_one_or_none()
        if not job:
            raise ValueError(f"Job '{job_id}' not found")

        skills_list = json.loads(job.required_skills) if isinstance(job.required_skills, str) else job.required_skills
        job_dict = {
            "title": job.title,
            "description": job.description,
            "required_skills": skills_list
        }

        # 3. Tailor Resume Content
        resume_payload = ResumeTailor.tailor_resume(profile_dict, verified_facts, job_dict)

        # Testing support: inject unverified skill to test integrity guard failure handling
        if unverified_skill_override:
            resume_payload["skills"].append(unverified_skill_override)

        # 4. Strict Zero-Hallucination Fact Verification Gate
        passed, violations = ResumeIntegrityGuard.validate_resume(resume_payload, verified_facts)

        if not passed:
            # SAVE FAILED AUDIT RECORD AND BLOCK PDF GENERATION
            version_id = f"res_{uuid.uuid4().hex[:8]}"
            failed_model = ResumeVersionModel(
                id=version_id,
                candidate_id=candidate_id,
                job_id=job_id,
                variant_used=resume_payload["variant_used"],
                pdf_path="",
                integrity_status="FAIL",
                integrity_violations=json.dumps(violations)
            )
            db.add(failed_model)
            await db.commit()
            raise ValueError(f"Resume Integrity Guard Violation: {violations}")

        # 5. Compile PDF Resume via PyMuPDF
        pdf_dir = "data/generated_resumes"
        pdf_path = os.path.join(pdf_dir, f"resume_{candidate_id}_{job_id}.pdf")
        PDFResumeBuilder.generate_pdf(resume_payload, pdf_path)

        # 6. Save Successful Resume Version Entry
        version_id = f"res_{uuid.uuid4().hex[:8]}"
        resume_version = ResumeVersionModel(
            id=version_id,
            candidate_id=candidate_id,
            job_id=job_id,
            variant_used=resume_payload["variant_used"],
            pdf_path=pdf_path,
            integrity_status="PASS",
            integrity_violations=json.dumps([])
        )
        db.add(resume_version)
        await db.commit()
        await db.refresh(resume_version)

        return resume_version, resume_payload
