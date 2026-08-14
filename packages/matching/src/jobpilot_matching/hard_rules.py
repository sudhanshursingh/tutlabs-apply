from typing import Tuple, Optional, Dict, Any

class HardRejectionRules:
    """Enforces deterministic hard rejection rules before LLM invocation."""

    @classmethod
    def evaluate_hard_rules(
        cls,
        candidate_profile: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> Tuple[bool, Optional[str]]:
        """
        Returns: (is_hard_rejection: bool, rejection_reason: Optional[str])
        """
        cand_exp_months = candidate_profile.get("total_experience_months", 0)
        cand_min_salary = candidate_profile.get("target_min_salary", 0)
        cand_locations = [loc.lower() for loc in candidate_profile.get("preferred_locations", [])]
        cand_current_loc = candidate_profile.get("current_location", "").lower()

        job_exp_min = job_data.get("experience_min", 0)
        job_salary_max = job_data.get("salary_max")
        job_location = job_data.get("location", "").lower()
        remote_type = job_data.get("remote_type", "onsite")

        # 1. Experience Gap Rule (Allow 12-month tolerance for candidate growth)
        job_exp_min_months = job_exp_min * 12
        if cand_exp_months < (job_exp_min_months - 12) and job_exp_min >= 4:
            return True, f"Experience gap: Required {job_exp_min}+ YOE ({job_exp_min_months}m), candidate has {cand_exp_months//12} YOE ({cand_exp_months}m)"

        # 2. Salary Ceiling Rule
        if job_salary_max and job_salary_max > 0 and job_salary_max < cand_min_salary:
            return True, f"Salary gap: Job max salary ₹{job_salary_max:,} is below candidate minimum target ₹{cand_min_salary:,}"

        # 3. Location Incompatibility Rule (Onsite job in non-preferred, non-current location)
        if remote_type == "onsite":
            location_match = any(loc in job_location or job_location in loc for loc in cand_locations + [cand_current_loc])
            if not location_match:
                return True, f"Location mismatch: Job location '{job_data.get('location')}' is onsite and outside candidate preferred locations"

        return False, None
