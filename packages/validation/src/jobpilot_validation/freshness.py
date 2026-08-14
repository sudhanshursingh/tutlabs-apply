import re
import datetime
from typing import Optional, Tuple

class FreshnessCalculator:
    """Calculates job freshness score (0-100) and identifies expired listings."""

    @staticmethod
    def calculate_freshness(posted_at: Optional[datetime.datetime], description: str = "") -> Tuple[int, bool]:
        """
        Returns: (freshness_score: int, is_expired: bool)
        Scoring brackets:
          0-24 hours   = 100
          1-3 days     = 90
          4-7 days     = 75
          8-14 days    = 50
          15-30 days   = 20
          30+ days     = 0
        """
        if description and re_search_expired(description):
            return 0, True

        if not posted_at:
            # Default fallback for listings without explicit post date
            return 80, False

        now = datetime.datetime.utcnow()
        if posted_at > now:
            posted_at = now

        age_hours = (now - posted_at).total_seconds() / 3600.0
        age_days = age_hours / 24.0

        if age_days <= 1.0:
            return 100, False
        elif age_days <= 3.0:
            return 90, False
        elif age_days <= 7.0:
            return 75, False
        elif age_days <= 14.0:
            return 50, False
        elif age_days <= 30.0:
            return 20, False
        else:
            return 0, True


def re_search_expired(text: str) -> bool:
    keywords = [
        "has expired", "expired", "listing closed", "no longer accepting",
        "position filled", "deadline passed", "job closed", "application closed"
    ]
    text_lower = text.lower()
    return any(kw in text_lower for kw in keywords)
