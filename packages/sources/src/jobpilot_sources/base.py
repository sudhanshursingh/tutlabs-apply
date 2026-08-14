from abc import ABC, abstractmethod
from typing import Dict, Any
from jobpilot_sources.policy_engine import SourcePolicyEngine

class BaseSourceAdapter(ABC):
    """Abstract base class for all job source adapters."""

    def __init__(self, source_name: str):
        self.source_name = source_name
        self.policy = SourcePolicyEngine.get_policy(source_name)

    @abstractmethod
    def discover(self, query: Dict[str, Any] = None) -> list:
        """
        Scans/discovers active job openings from the source.
        Returns list of raw job dict payloads.
        """
        pass

    @abstractmethod
    def apply(self, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes application strategy aligned with platform policy.
        Returns: Adapter execution summary result dictionary.
        """
        pass

