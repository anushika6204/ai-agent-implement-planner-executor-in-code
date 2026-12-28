import pytest
from implement_planner_executor_in_code.state import RunState
from implement_planner_executor_in_code.contract import Checkpoint, Status
from implement_planner_executor_in_code.recovery import recovery_action
def test_terminal_state_cannot_be_mutated():
 s=RunState("x"); s.finish(Status.COMPLETE)
 with pytest.raises(RuntimeError): s.add(Checkpoint(0,"load",Status.COMPLETE,{},"e1"))
def test_state_requires_contiguous_checkpoints():
 s=RunState("x")
 with pytest.raises(RuntimeError): s.add(Checkpoint(1,"summarize",Status.COMPLETE,{},"e2"))
def test_recovery_is_explicit(): assert "new proposal" in recovery_action(Status.REPLAN_REQUIRED)
