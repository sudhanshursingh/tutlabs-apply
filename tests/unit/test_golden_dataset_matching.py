import json
import pytest
from jobpilot_matching.engine import MatchEngine

def test_golden_dataset_matching_benchmark():
    with open("data/fixtures/jobs/100_golden_jds.json", "r") as f:
        golden_jobs = json.load(f)

    with open("data/fixtures/sample_candidate_profile.json", "r") as f:
        candidate_profile = json.load(f)

    verified_facts = candidate_profile.get("verified_facts", [])

    correct_matches = 0
    total_evaluated = 0

    for job in golden_jobs:
        expected_cat = job.get("expected_category")
        match = MatchEngine.calculate_match(candidate_profile, verified_facts, job)

        if expected_cat == "LEGITIMATE":
            total_evaluated += 1
            if match["overall_match_score"] >= 75.0 and match["decision"] in ["PRIORITY", "HIGH", "MEDIUM"]:
                correct_matches += 1
            else:
                print(f"[MATCH MISSED] ID: {job['id']}, Title: {job['title']}, Score: {match['overall_match_score']}")
        elif expected_cat == "HARD_REJECT":
            total_evaluated += 1
            if match["decision"] == "REJECT" and match["overall_match_score"] == 0.0:
                correct_matches += 1
            else:
                print(f"[HARD REJECT MISSED] ID: {job['id']}, Title: {job['title']}, Score: {match['overall_match_score']}")

    matching_accuracy = (correct_matches / total_evaluated) * 100.0 if total_evaluated > 0 else 100.0
    print(f"\nGolden Dataset Matching Accuracy: {matching_accuracy:.2f}% ({correct_matches}/{total_evaluated})")

    assert matching_accuracy >= 95.0
