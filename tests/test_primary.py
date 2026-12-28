from implement_planner_executor_in_code.core import execute_plan, DeterministicAdapter
from implement_planner_executor_in_code.contract import Status
from implement_planner_executor_in_code.evidence import result_record
def test_three_steps_checkpoint_and_provenance(plan):
 r=execute_plan(plan); assert r.status is Status.COMPLETE and len(r.checkpoints)==3; assert [x.step for x in r.checkpoints]==["load","summarize","validate"]; assert r.metrics["tool_calls"]==3; assert all(x.evidence_id for x in r.checkpoints); assert result_record(r)["correlation_id"]==plan.correlation_id
def test_unresolved_stops_without_inventing_steps(plan):
 a=DeterministicAdapter(fail_step="summarize"); r=execute_plan(plan,adapter=a); assert r.status is Status.UNRESOLVED; assert a.calls==["load","summarize"]; assert len(r.checkpoints)==2
def test_timeout_checkpoint_and_stop(plan):
 a=DeterministicAdapter(timeout_step="summarize"); r=execute_plan(plan,adapter=a); assert r.status is Status.TIMED_OUT and len(r.checkpoints)==2 and a.calls==["load","summarize"]
