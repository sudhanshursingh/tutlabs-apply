import pytest
from jobpilot_resume.integrity_guard import ResumeIntegrityGuard

def test_resume_integrity_guard_pass_and_fail():
    verified_facts = [
        {"value": "Java 17", "verified": True},
        {"value": "Spring Boot", "verified": True},
        {"value": "SQL / PostgreSQL", "verified": True},
        {"value": "Built high-throughput payment microservices", "verified": True}
    ]

    # 1. Fully verified resume content -> PASS
    valid_resume = {
        "skills": ["Java 17", "Spring Boot", "SQL / PostgreSQL"],
        "achievements": ["Built high-throughput payment microservices"]
    }
    passed, violations = ResumeIntegrityGuard.validate_resume(valid_resume, verified_facts)
    assert passed is True
    assert len(violations) == 0

    # 2. Resume containing unverified skill (e.g. AWS Lambda) -> FAIL
    unverified_resume = {
        "skills": ["Java 17", "Spring Boot", "AWS Lambda"], # AWS Lambda is unverified
        "achievements": ["Built high-throughput payment microservices"]
    }
    passed_fail, violations_fail = ResumeIntegrityGuard.validate_resume(unverified_resume, verified_facts)
    assert passed_fail is False
    assert len(violations_fail) > 0
    assert any("AWS Lambda" in v for v in violations_fail)
