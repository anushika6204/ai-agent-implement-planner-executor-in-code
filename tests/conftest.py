import pytest
from implement_planner_executor_in_code.contract import Plan, Step
@pytest.fixture
def plan(): return Plan("test-001","plan-1",1,"learner","synthetic-demo",(Step("load"),Step("summarize"),Step("validate")))
