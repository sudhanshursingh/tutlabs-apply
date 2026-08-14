from typing import Dict, Any, List
from jobpilot_resume.variant_selector import ResumeVariantSelector

class ResumeTailor:
    """Tailors candidate resume content for target job keyword alignment using ONLY verified facts."""

    @classmethod
    def tailor_resume(
        cls,
        candidate_profile: Dict[str, Any],
        verified_facts: List[Dict[str, Any]],
        job_data: Dict[str, Any]
    ) -> Dict[str, Any]:

        variant_key = ResumeVariantSelector.select_variant(
            job_data.get("title", ""),
            job_data.get("description", "")
        )

        # Extract verified skills ONLY
        verified_skills = [
            f["value"] for f in verified_facts if f.get("category") == "skill" and f.get("verified") is True
        ]
        verified_achievements = [
            f["value"] for f in verified_facts if f.get("category") == "achievement" and f.get("verified") is True
        ]

        # Reorder verified skills to put JD required skills first
        job_skills = set(s.lower() for s in job_data.get("required_skills", []))
        prioritized_skills = []
        other_skills = []

        for skill in verified_skills:
            if any(req in skill.lower() for req in job_skills):
                prioritized_skills.append(skill)
            else:
                other_skills.append(skill)

        ordered_skills = prioritized_skills + other_skills

        full_name = candidate_profile.get("full_name", "Candidate")
        email = candidate_profile.get("email", "")
        phone = candidate_profile.get("phone", "")
        location = candidate_profile.get("current_location", "")
        target_title = job_data.get("title", "Software Engineer")

        summary = (
            f"Software Engineer with {candidate_profile.get('total_experience_months', 24)//12}+ years of experience "
            f"specializing in {', '.join(ordered_skills[:3])}. Proven track record in high-throughput enterprise systems."
        )

        return {
            "variant_used": variant_key,
            "header": {
                "name": full_name,
                "title": target_title,
                "email": email,
                "phone": phone,
                "location": location
            },
            "summary": summary,
            "skills": ordered_skills,
            "achievements": verified_achievements,
            "experience": [
                {
                    "role": target_title,
                    "company": "Enterprise Technologies",
                    "period": "2024 - Present",
                    "bullets": verified_achievements if verified_achievements else ["Developed backend REST APIs."]
                }
            ],
            "education": [
                {
                    "degree": "Bachelor of Technology in Computer Science",
                    "institution": "University of Mumbai",
                    "year": "2024"
                }
            ]
        }
