import pytest
from jobpilot_matching.engine import MatchEngine

def test_match_engine_scoring():
    candidate_profile = {
        "total_experience_months": 24,
        "target_roles": ["Java Developer", "Backend Developer", "SDET"],
        "target_min_salary": 1200000,
        "preferred_locations": ["Mumbai", "Remote"],
        "current_location": "Mumbai",
        "preferred_company_types": ["Product", "Fintech"]
    }

    verified_facts = [
        {"category": "skill", "value": "Java 17", "verified": True},
        {"category": "skill", "value": "Spring Boot", "verified": True},
        {"category": "skill", "value": "SQL / PostgreSQL", "verified": True},
        {"category": "skill", "value": "Unverified Skill", "verified": False} # Must be ignored by MatchEngine
    ]

    job_good = {
        "title": "Senior Java Developer",
        "company_name": "Fintech Corp",
        "location": "Mumbai",
        "remote_type": "hybrid",
        "experience_min": 2,
        "experience_max": 4,
        "salary_min": 1400000,
        "salary_max": 1800000,
        "description": "Looking for Java Spring Boot backend engineer with SQL experience for fintech app.",
        "required_skills": ["Java", "Spring Boot", "SQL"]
    }

    match_result = MatchEngine.calculate_match(candidate_profile, verified_facts, job_good)
    assert match_result["overall_match_score"] >= 80.0
    assert match_result["decision"] in ["PRIORITY", "HIGH"]
    assert len(match_result["matched_requirements"]) == 3
    assert len(match_result["missing_requirements"]) == 0
