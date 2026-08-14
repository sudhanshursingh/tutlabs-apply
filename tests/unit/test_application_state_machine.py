import pytest
from jobpilot_applications.state_machine import ApplicationStateMachine, ApplicationState

def test_application_state_machine_valid_and_invalid():
    # Valid step-by-step state transitions
    assert ApplicationStateMachine.can_transition(ApplicationState.DISCOVERED, ApplicationState.VALIDATED) is True
    assert ApplicationStateMachine.can_transition(ApplicationState.VALIDATED, ApplicationState.QUALIFIED) is True
    assert ApplicationStateMachine.can_transition(ApplicationState.QUALIFIED, ApplicationState.TAILORED) is True
    assert ApplicationStateMachine.can_transition(ApplicationState.TAILORED, ApplicationState.READY_FOR_SUBMISSION) is True
    assert ApplicationStateMachine.can_transition(ApplicationState.READY_FOR_SUBMISSION, ApplicationState.SUBMITTED) is True
    assert ApplicationStateMachine.can_transition(ApplicationState.READY_FOR_SUBMISSION, ApplicationState.HUMAN_INTERVENTION_REQUIRED) is True

    # Invalid out-of-order transitions -> Exception raised
    with pytest.raises(ValueError) as exc:
        ApplicationStateMachine.validate_transition(ApplicationState.DISCOVERED, ApplicationState.SUBMITTED)
    assert "Invalid state transition" in str(exc.value)

    with pytest.raises(ValueError) as exc2:
        ApplicationStateMachine.validate_transition(ApplicationState.VALIDATED, ApplicationState.TAILORED)
    assert "Invalid state transition" in str(exc2.value)
