import re
from typing import Dict, Any, List, Optional, Tuple

class JobDeduplicator:
    """Calculates cross-channel job similarity and flags duplicate listings."""

    @staticmethod
    def calculate_text_jaccard(text1: str, text2: str) -> float:
        if not text1 or not text2:
            return 0.0
        words1 = set(re.findall(r"\w+", text1.lower()))
        words2 = set(re.findall(r"\w+", text2.lower()))
        if not words1 or not words2:
            return 0.0
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        return intersection / union if union > 0 else 0.0

    @staticmethod
    def calculate_company_similarity(comp1: str, comp2: str) -> float:
        if not comp1 or not comp2:
            return 0.0
        
        c1_clean = re.sub(r"[^\w\s]", "", comp1.lower()).strip()
        c2_clean = re.sub(r"[^\w\s]", "", comp2.lower()).strip()

        if c1_clean == c2_clean:
            return 1.0

        words1 = set(c1_clean.split())
        words2 = set(c2_clean.split())

        if not words1 or not words2:
            return 0.0

        # Word-level Jaccard similarity for company names (handles Inc vs Pvt Ltd vs Corp)
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        similarity = intersection / union if union > 0 else 0.0

        # Require high similarity threshold (>=0.75) for company match
        return similarity if similarity >= 0.75 else 0.0

    @staticmethod
    def calculate_title_similarity(title1: str, title2: str) -> float:
        t1 = re.sub(r"[^\w\s]", "", title1.lower()).split()
        t2 = re.sub(r"[^\w\s]", "", title2.lower()).split()
        set1, set2 = set(t1), set(t2)
        if not set1 or not set2:
            return 0.0
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        return intersection / union

    @classmethod
    def calculate_similarity_score(cls, job1: Dict[str, Any], job2: Dict[str, Any]) -> float:
        """
        Calculate multi-factor similarity score between two jobs.
        Score >= 0.75 indicates high probability of duplicate.
        """
        # 1. Company Name Similarity
        comp1 = job1.get("normalized_company_name") or job1.get("company_name", "")
        comp2 = job2.get("normalized_company_name") or job2.get("company_name", "")

        company_sim = cls.calculate_company_similarity(comp1, comp2)
        if company_sim == 0.0:
            return 0.0 # Different companies are NOT duplicates

        # 2. Title Similarity
        title_sim = cls.calculate_title_similarity(job1.get("title", ""), job2.get("title", ""))

        # 3. Description Similarity
        desc_sim = cls.calculate_text_jaccard(job1.get("description", ""), job2.get("description", ""))

        # 4. Location Match
        loc1 = job1.get("location", "").lower()
        loc2 = job2.get("location", "").lower()
        loc_match = 1.0 if (loc1 in loc2 or loc2 in loc1 or job1.get("remote_type") == job2.get("remote_type")) else 0.5

        # Weighted combination
        overall_score = (0.35 * company_sim) + (0.35 * title_sim) + (0.20 * desc_sim) + (0.10 * loc_match)
        return round(overall_score, 4)

    @classmethod
    def check_duplicate(cls, target_job: Dict[str, Any], existing_jobs: List[Dict[str, Any]], threshold: float = 0.75) -> Tuple[bool, Optional[str], float]:
        """
        Compares target_job against existing_jobs list.
        Returns: (is_duplicate: bool, duplicate_of_id: Optional[str], highest_score: float)
        """
        highest_score = 0.0
        matched_job_id = None

        for existing in existing_jobs:
            score = cls.calculate_similarity_score(target_job, existing)
            if score > highest_score:
                highest_score = score
                matched_job_id = existing.get("id")

        if highest_score >= threshold and matched_job_id:
            return True, matched_job_id, highest_score

        return False, None, highest_score
