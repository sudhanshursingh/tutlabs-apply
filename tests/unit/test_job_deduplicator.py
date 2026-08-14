import pytest
from jobpilot_validation.deduplicator import JobDeduplicator

def test_job_deduplication():
    job_original = {
        "id": "job_orig_101",
        "title": "Senior Java Developer",
        "company_name": "Fintech Solutions Inc",
        "normalized_company_name": "Fintech",
        "location": "Mumbai",
        "remote_type": "hybrid",
        "description": "We are looking for a Java Spring Boot backend engineer to build financial microservices with SQL databases."
    }

    # Duplicate posting from a different portal (e.g. LinkedIn vs Naukri)
    job_duplicate = {
        "id": "job_dup_102",
        "title": "Senior Java Developer",
        "company_name": "Fintech Solutions Private Limited",
        "normalized_company_name": "Fintech",
        "location": "Mumbai",
        "remote_type": "hybrid",
        "description": "We are hiring a Java Spring Boot backend engineer to build financial microservices with SQL databases."
    }

    # Completely different job
    job_different = {
        "id": "job_diff_103",
        "title": "Python Data Scientist",
        "company_name": "DataCorp",
        "normalized_company_name": "DataCorp",
        "location": "Bangalore",
        "remote_type": "onsite",
        "description": "Seeking Python data scientist experienced in PyTorch, Pandas, and Machine Learning models."
    }

    existing_jobs = [job_original, job_different]

    # Test Duplicate Identification
    is_dup, dup_id, score = JobDeduplicator.check_duplicate(job_duplicate, existing_jobs, threshold=0.75)
    assert is_dup is True
    assert dup_id == "job_orig_101"
    assert score >= 0.75

    # Test Non-Duplicate Identification
    new_job = {
        "id": "job_new_104",
        "title": "React Frontend Developer",
        "company_name": "Fintech Solutions Inc",
        "normalized_company_name": "Fintech",
        "location": "Mumbai",
        "remote_type": "hybrid",
        "description": "Hiring React TypeScript developer to build web dashboards."
    }
    is_dup_new, _, new_score = JobDeduplicator.check_duplicate(new_job, existing_jobs, threshold=0.75)
    assert is_dup_new is False
