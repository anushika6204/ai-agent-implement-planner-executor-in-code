from dataclasses import dataclass
from .contract import Plan, validate_plan
@dataclass(frozen=True)
class Policy:
    allowed_roles: frozenset[str] = frozenset({"analyst"})
    allowed_scope: str = "synthetic-demo"
    max_turns: int = 1; max_steps: int = 3; max_retries: int = 0; max_revisions: int = 1
    max_tool_calls: int = 3; max_output_chars: int = 2000; timeout_seconds: float = 2.0; max_cost_units: int = 3

def authorize_and_validate(plan: Plan, role: str, policy: Policy) -> None:
    if role not in policy.allowed_roles: raise PermissionError("role is not authorized")
    if plan.scope != policy.allowed_scope: raise PermissionError("scope is not authorized")
    validate_plan(plan)
    if policy.max_turns < 1 or len(plan.steps) > policy.max_steps or len(plan.steps) > policy.max_tool_calls: raise ValueError("execution budget exceeded")
    if policy.max_cost_units < 0 or policy.max_output_chars < 0 or policy.timeout_seconds <= 0: raise ValueError("invalid execution budget")
    if plan.revision > policy.max_revisions: raise ValueError("revision budget exceeded")
