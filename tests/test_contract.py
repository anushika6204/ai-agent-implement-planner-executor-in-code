import pytest
from dataclasses import replace
from implement_planner_executor_in_code.contract import Step, Status, validate_plan
def test_valid_contract(plan): validate_plan(plan)
@pytest.mark.parametrize("change",[{"correlation_id":"bad id"},{"plan_id":""},{"revision":2},{"owner":""},{"scope":""},{"status":Status.COMPLETE},{"generated_by":"executor"}])
def test_required_and_trust_boundary_rejections(plan,change):
 from dataclasses import replace
 with pytest.raises(ValueError): validate_plan(replace(plan,**change))
def test_wrong_steps_and_duplicate_rejected(plan):
 with pytest.raises(ValueError): validate_plan(replace(plan,steps=(Step("load"),Step("load"),Step("validate"))))
 with pytest.raises(ValueError): validate_plan(replace(plan,steps=(Step("load"),Step("summarize"),Step("exfiltrate"))))
def test_arguments_are_closed_schema(plan):
 with pytest.raises(ValueError): validate_plan(replace(plan,steps=(Step("load",{"path":"private"}),*plan.steps[1:])))
