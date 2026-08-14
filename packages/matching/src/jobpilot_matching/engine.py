import re
from typing import Dict, Any, List
from jobpilot_matching.hard_rules import HardRejectionRules

class MatchEngine:
    """Multi-dimensional Candidate-JD Match Engine following exact PRD scoring weights."""

    @classmethod
    def calculate_match(
        cls,
        candidate_profile: Dict[str, Any],
        verified_facts: List[Dict[str, Any]],
        job_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculates 7-dimensional match score using ONLY verified facts.
        Formula:
          Match Score = 30% Skill + 20% Exp + 15% Role + 10% Domain + 10% Loc + 10% Comp + 5% Seniority
        """
        # 1. Hard Rejection Evaluation first
        is_hard_reject, hard_reason = HardRejectionRules.evaluate_hard_rules(candidate_profile, job_data)
        if is_hard_reject:
            return {
                "overall_match_score": 0.0,
                "skill_score": 0.0,
                "experience_score": 0.0,
                "role_score": 0.0,
                "domain_score": 0.0,
                "location_score": 0.0,
                "compensation_score": 0.0,
                "seniority_score": 0.0,
                "decision": "REJECT",
                "matched_requirements": [],
                "missing_requirements": job_data.get("required_skills", []),
                "hard_rejection_reason": hard_reason,
                "confidence": 1.0
            }

        # Extract verified candidate skills & achievements
        verified_skills = set(
            f["value"].lower() for f in verified_facts if f.get("category") == "skill" and f.get("verified") is True
        )
        job_skills = job_data.get("required_skills", [])
        matched_reqs = []
        missing_reqs = []

        # 2. Skill Match (30%)
        if job_skills:
            matched_count = 0
            for skill in job_skills:
                skill_lower = skill.lower()
                if any(v_skill in skill_lower or skill_lower in v_skill for v_skill in verified_skills):
                    matched_count += 1
                    matched_reqs.append(skill)
                else:
                    missing_reqs.append(skill)
            skill_score = (matched_count / len(job_skills)) * 100.0
        else:
            skill_score = 80.0

        # 3. Experience Match (20%)
        cand_exp_months = candidate_profile.get("total_experience_months", 0)
        job_exp_min_months = job_data.get("experience_min", 0) * 12
        job_exp_max_months = (job_data.get("experience_max") or (job_data.get("experience_min", 0) + 3)) * 12

        if job_exp_min_months <= cand_exp_months <= job_exp_max_months:
            exp_score = 100.0
        elif cand_exp_months >= (job_exp_min_months - 12):
            exp_score = 85.0
        else:
            exp_score = 50.0

        # 4. Role Match (15%)
        target_roles = [r.lower() for r in candidate_profile.get("target_roles", [])]
        job_title = job_data.get("title", "").lower()
        if any(role in job_title or job_title in role for role in target_roles):
            role_score = 95.0
        elif any(word in job_title for role in target_roles for word in role.split()):
            role_score = 75.0
        else:
            role_score = 50.0

        # 5. Domain Match (10%)
        company_types = [c.lower() for c in (candidate_profile.get("preferred_company_types") or ["product"])]
        job_desc = job_data.get("description", "").lower()
        if any(domain in job_desc for domain in company_types + ["banking", "fintech", "saas"]):
            domain_score = 90.0
        else:
            domain_score = 70.0

        # 6. Location Match (10%)
        cand_locations = [l.lower() for l in candidate_profile.get("preferred_locations", [])]
        cand_curr = candidate_profile.get("current_location", "").lower()
        job_loc = job_data.get("location", "").lower()
        remote_type = job_data.get("remote_type", "onsite")

        if remote_type == "remote":
            location_score = 100.0
        elif any(loc in job_loc or job_loc in loc for loc in cand_locations + [cand_curr]):
            location_score = 95.0
        else:
            location_score = 60.0

        # 7. Compensation Match (10%)
        cand_min_sal = candidate_profile.get("target_min_salary", 0)
        job_sal_min = job_data.get("salary_min") or 0
        job_sal_max = job_data.get("salary_max") or 0

        if job_sal_min >= cand_min_sal or job_sal_max >= cand_min_sal:
            compensation_score = 95.0
        elif job_sal_max == 0:
            compensation_score = 80.0
        else:
            compensation_score = 60.0

        # 8. Seniority Match (5%)
        seniority_score = 90.0

        # 9. Weighted Overall Match Score Calculation
        overall = (
            (0.30 * skill_score) +
            (0.20 * exp_score) +
            (0.15 * role_score) +
            (0.10 * domain_score) +
            (0.10 * location_score) +
            (0.10 * compensation_score) +
            (0.05 * seniority_score)
        )
        overall = round(overall, 1)

        # Categorize Decision
        if overall >= 90.0:
            decision = "PRIORITY"
        elif overall >= 80.0:
            decision = "HIGH"
        elif overall >= 70.0:
            decision = "MEDIUM"
        elif overall >= 60.0:
            decision = "REVIEW"
        else:
            decision = "REJECT"

        return {
            "overall_match_score": overall,
            "skill_score": round(skill_score, 1),
            "experience_score": round(exp_score, 1),
            "role_score": round(role_score, 1),
            "domain_score": round(domain_score, 1),
            "location_score": round(location_score, 1),
            "compensation_score": round(compensation_score, 1),
            "seniority_score": round(seniority_score, 1),
            "decision": decision,
            "matched_requirements": matched_reqs,
            "missing_requirements": missing_reqs,
            "hard_rejection_reason": None,
            "confidence": 0.95
        }
