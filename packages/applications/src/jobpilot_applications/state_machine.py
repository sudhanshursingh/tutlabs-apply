from enum import Enum
from typing import Dict, List

class ApplicationState(str, Enum):
    DISCOVERED = "DISCOVERED"
    VALIDATED = "VALIDATED"
    QUALIFIED = "QUALIFIED"
    TAILORED = "TAILORED"
    READY_FOR_SUBMISSION = "READY_FOR_SUBMISSION"
    HUMAN_INTERVENTION_REQUIRED = "HUMAN_INTERVENTION_REQUIRED"
    SUBMITTED = "SUBMITTED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    SCAM_BLOCKED = "SCAM_BLOCKED"

class ApplicationStateMachine:
    """Strict application lifecycle state machine preventing invalid out-of-order state transitions."""

    VALID_TRANSITIONS: Dict[str, List[str]] = {
        ApplicationState.DISCOVERED: [ApplicationState.VALIDATED, ApplicationState.EXPIRED, ApplicationState.SCAM_BLOCKED],
        ApplicationState.VALIDATED: [ApplicationState.QUALIFIED, ApplicationState.REJECTED],
        ApplicationState.QUALIFIED: [ApplicationState.TAILORED, ApplicationState.REJECTED],
        ApplicationState.TAILORED: [ApplicationState.READY_FOR_SUBMISSION],
        ApplicationState.READY_FOR_SUBMISSION: [ApplicationState.SUBMITTED, ApplicationState.HUMAN_INTERVENTION_REQUIRED],
        ApplicationState.HUMAN_INTERVENTION_REQUIRED: [ApplicationState.SUBMITTED, ApplicationState.REJECTED],
        ApplicationState.SUBMITTED: [ApplicationState.CONFIRMED, ApplicationState.REJECTED]
    }

    @classmethod
    def can_transition(cls, current_state: str, target_state: str) -> bool:
        allowed = cls.VALID_TRANSITIONS.get(current_state, [])
        return target_state in allowed

    @classmethod
    def validate_transition(cls, current_state: str, target_state: str) -> str:
        if not cls.can_transition(current_state, target_state):
            raise ValueError(f"Invalid state transition: Cannot transition from '{current_state}' to '{target_state}'")
        return target_state
