import pytest
from jobpilot_matching.hard_rules import HardRejectionRules

def test_hard_rejection_rules():
    candidate = {
        "total_experience_months": 24, # 2 YOE
        "target_min_salary": 1200000,
        "preferred_locations": ["mumbai", "pune"],
        "current_location": "mumbai"
    }

    # 1. Experience gap (Required 5 YOE -> Hard Reject)
    job_high_exp = {"experience_min": 5, "location": "mumbai", "remote_type": "hybrid"}
    is_reject_exp, reason_exp = HardRejectionRules.evaluate_hard_rules(candidate, job_high_exp)
    assert is_reject_exp is True
    assert "Experience gap" in reason_exp

    # 2. Salary ceiling (Max salary 8L vs target 12L -> Hard Reject)
    job_low_sal = {"experience_min": 2, "salary_max": 800000, "location": "mumbai", "remote_type": "hybrid"}
    is_reject_sal, reason_sal = HardRejectionRules.evaluate_hard_rules(candidate, job_low_sal)
    assert is_reject_sal is True
    assert "Salary gap" in reason_sal

    # 3. Location mismatch (Onsite in Chennai vs candidate Mumbai/Pune -> Hard Reject)
    job_bad_loc = {"experience_min": 2, "salary_max": 1400000, "location": "Chennai", "remote_type": "onsite"}
    is_reject_loc, reason_loc = HardRejectionRules.evaluate_hard_rules(candidate, job_bad_loc)
    assert is_reject_loc is True
    assert "Location mismatch" in reason_loc

    # 4. Qualified job -> Hard Rules Pass
    job_good = {"experience_min": 2, "salary_max": 1500000, "location": "mumbai", "remote_type": "hybrid"}
    is_reject_good, _ = HardRejectionRules.evaluate_hard_rules(candidate, job_good)
    assert is_reject_good is False
