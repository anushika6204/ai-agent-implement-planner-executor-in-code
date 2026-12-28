from dataclasses import replace
from implement_planner_executor_in_code.core import execute_plan, DeterministicAdapter
from implement_planner_executor_in_code.contract import Step, Status
from implement_planner_executor_in_code.policy import Policy
def test_unauthorized_role_no_calls(plan):
 a=DeterministicAdapter(); r=execute_plan(plan,role="viewer",adapter=a); assert r.status is Status.BLOCKED and a.calls==[]
def test_unauthorized_scope_no_calls(plan):
 a=DeterministicAdapter(); r=execute_plan(replace(plan,scope="production"),adapter=a); assert r.status is Status.BLOCKED and a.calls==[]
def test_stale_plan_no_calls(plan):
 a=DeterministicAdapter(); r=execute_plan(replace(plan,revision=2),adapter=a); assert r.status is Status.REPLAN_REQUIRED and a.calls==[]
def test_duplicate_or_malformed_no_calls(plan):
 for steps in [(Step("load"),Step("load"),Step("validate")),(Step("load",{"target":"x"}),*plan.steps[1:])]:
  a=DeterministicAdapter(); r=execute_plan(replace(plan,steps=steps),adapter=a); assert r.status is Status.REPLAN_REQUIRED and a.calls==[]
def test_over_budget_no_calls(plan):
 a=DeterministicAdapter(); r=execute_plan(plan,policy=Policy(max_steps=2),adapter=a); assert r.status is Status.REPLAN_REQUIRED and a.calls==[]
def test_output_limit_stops_later_steps(plan):
 class Large(DeterministicAdapter):
  def run(self,name): self.calls.append(name); return {"status":"success","data":"x"*5000}
 a=Large(); r=execute_plan(plan,policy=Policy(max_output_chars=100),adapter=a); assert r.status is Status.FAILED and a.calls==["load"]
def test_replay_is_deterministic(plan):
 a=execute_plan(plan); b=execute_plan(plan); assert [(x.step,x.status,x.result) for x in a.checkpoints]==[(x.step,x.status,x.result) for x in b.checkpoints]

def test_cost_budget_stops_dispatch(plan):
 a=DeterministicAdapter(); r=execute_plan(plan,policy=Policy(max_cost_units=2),adapter=a); assert r.status is Status.FAILED and a.calls==["load","summarize"] and r.metrics["cost_units"]==2
