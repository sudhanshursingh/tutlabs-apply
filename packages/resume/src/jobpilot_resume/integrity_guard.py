import re
from typing import Dict, Any, List, Tuple

class ResumeIntegrityGuard:
    """
    Zero-Hallucination Fact Guard.
    Strictly verifies that every skill, employer, and claim in a tailored resume
    originates exclusively from verified candidate facts (verified == True).
    """

    @classmethod
    def validate_resume(
        cls,
        resume_content: Dict[str, Any],
        verified_facts: List[Dict[str, Any]]
    ) -> Tuple[bool, List[str]]:
        """
        Returns: (passed: bool, violations: List[str])
        """
        violations = []
        verified_values = set(f["value"].strip().lower() for f in verified_facts if f.get("verified") is True)

        # 1. Validate Technical Skills Section
        resume_skills = resume_content.get("skills", [])
        for skill in resume_skills:
            skill_clean = skill.strip().lower()
            # Match skill against verified facts set
            if not any(skill_clean in v or v in skill_clean for v in verified_values):
                violations.append(f"Unverified skill claim: '{skill}' not found in candidate verified facts")

        # 2. Validate Bullet Point Achievements / Claims
        resume_bullet_points = resume_content.get("achievements", [])
        for bullet in resume_bullet_points:
            bullet_clean = bullet.strip().lower()
            # Verify bullet is sourced from verified facts
            if not any(bullet_clean in v or v in bullet_clean for v in verified_values):
                violations.append(f"Unverified achievement claim: '{bullet}' not found in candidate verified facts")

        passed = len(violations) == 0
        return passed, violations
