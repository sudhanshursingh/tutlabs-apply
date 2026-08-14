import pytest
from jobpilot_validation.normalizer import JobNormalizer

def test_job_normalization():
    raw_job = {
        "job_title": "  Senior Java Developer  ",
        "company": "Acme Technologies Pvt Ltd",
        "domain": "acme.example.com",
        "city": "Mumbai",
        "experience": "2-4 years",
        "description": "Looking for a backend engineer skilled in Java 17, Spring Boot, and PostgreSQL. Remote work available.",
        "skills": ["Java"]
    }

    normalized = JobNormalizer.normalize(raw_job, source="naukri")

    assert normalized["title"] == "Senior Java Developer"
    assert normalized["company_name"] == "Acme Technologies Pvt Ltd"
    assert normalized["normalized_company_name"] == "Acme"
    assert normalized["location"] == "Mumbai"
    assert normalized["remote_type"] == "remote"
    assert normalized["experience_min"] == 2
    assert normalized["experience_max"] == 4
    assert "Spring Boot" in normalized["required_skills"]
    assert "PostgreSQL" in normalized["required_skills"]
