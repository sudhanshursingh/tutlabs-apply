import datetime
import pytest
from jobpilot_validation.freshness import FreshnessCalculator

def test_freshness_calculator_brackets():
    now = datetime.datetime.utcnow()

    # 12 hours old -> Score 100
    posted_12h = now - datetime.timedelta(hours=12)
    score, is_exp = FreshnessCalculator.calculate_freshness(posted_12h)
    assert score == 100
    assert is_exp is False

    # 2 days old -> Score 90
    posted_2d = now - datetime.timedelta(days=2)
    score, is_exp = FreshnessCalculator.calculate_freshness(posted_2d)
    assert score == 90
    assert is_exp is False

    # 5 days old -> Score 75
    posted_5d = now - datetime.timedelta(days=5)
    score, is_exp = FreshnessCalculator.calculate_freshness(posted_5d)
    assert score == 75
    assert is_exp is False

    # 35 days old -> Score 0, Expired
    posted_35d = now - datetime.timedelta(days=35)
    score, is_exp = FreshnessCalculator.calculate_freshness(posted_35d)
    assert score == 0
    assert is_exp is True

    # Description text containing 'job has expired'
    score_exp, is_exp_text = FreshnessCalculator.calculate_freshness(now, "This job listing has expired")
    assert score_exp == 0
    assert is_exp_text is True
