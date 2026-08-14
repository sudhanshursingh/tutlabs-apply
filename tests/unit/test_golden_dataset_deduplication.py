import json
import pytest
from jobpilot_validation.normalizer import JobNormalizer
from jobpilot_validation.deduplicator import JobDeduplicator

def test_golden_dataset_deduplication_benchmark():
    with open("data/fixtures/jobs/100_golden_jds.json", "r") as f:
        golden_jobs = json.load(f)

    assert len(golden_jobs) == 100

    normalized_jobs = []
    correct_duplicate_classifications = 0
    total_duplicate_test_cases = 0

    for raw_job in golden_jobs:
        normalized = JobNormalizer.normalize(raw_job, source=raw_job.get("source", "direct_ats"))
        normalized["id"] = raw_job["id"]

        is_duplicate, matched_id, sim_score = JobDeduplicator.check_duplicate(normalized, normalized_jobs, threshold=0.75)
        expected_cat = raw_job.get("expected_category")

        if expected_cat == "DUPLICATE":
            total_duplicate_test_cases += 1
            if is_duplicate:
                correct_duplicate_classifications += 1
        elif expected_cat in ["LEGITIMATE", "HARD_REJECT"]:
            if not is_duplicate:
                correct_duplicate_classifications += 1

        normalized_jobs.append(normalized)

    total_evaluated = 60 + total_duplicate_test_cases
    accuracy = (correct_duplicate_classifications / total_evaluated) * 100.0
    print(f"\nDeduplication Benchmark Accuracy: {accuracy:.2f}% ({correct_duplicate_classifications}/{total_evaluated})")

    assert accuracy >= 95.0
