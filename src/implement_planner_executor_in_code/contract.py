from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
import re

class Status(str, Enum):
    PROPOSED = "proposed"
    COMPLETE = "complete"
    BLOCKED = "blocked"
    FAILED = "failed"
    PARTIAL = "partial"
    UNRESOLVED = "unresolved"
    TIMED_OUT = "timed_out"
    REPLAN_REQUIRED = "replan_required"

@dataclass(frozen=True)
class Step: name: str; arguments: dict[str, Any] = field(default_factory=dict)
@dataclass(frozen=True)
class Plan:
    correlation_id: str
    plan_id: str
    revision: int
    owner: str
    scope: str
    steps: tuple[Step, ...]
    status: Status = Status.PROPOSED
    generated_by: str = "planner"
@dataclass(frozen=True)
class Checkpoint:
    index: int; step: str; status: Status; result: dict[str, Any]; evidence_id: str
@dataclass(frozen=True)
class ExecutionResult:
    correlation_id: str; plan_id: str; status: Status; checkpoints: tuple[Checkpoint, ...]
    reason: str | None = None; metrics: dict[str, int | float] = field(default_factory=dict)

ALLOWED_STEPS = {"load", "summarize", "validate"}
CORRELATION_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")

def validate_plan(plan: Plan) -> None:
    if not CORRELATION_RE.fullmatch(plan.correlation_id): raise ValueError("invalid correlation_id")
    if not plan.plan_id or len(plan.plan_id) > 64: raise ValueError("invalid plan_id")
    if plan.revision != 1: raise ValueError("stale or unsupported plan revision")
    if not plan.owner or not plan.scope: raise ValueError("owner and scope are required")
    if plan.status is not Status.PROPOSED or plan.generated_by != "planner": raise ValueError("plan must be an unverified planner proposal")
    if len(plan.steps) != 3: raise ValueError("exactly three steps are required")
    seen=set()
    for step in plan.steps:
        if not isinstance(step.name, str) or step.name not in ALLOWED_STEPS: raise ValueError(f"unauthorized step: {step.name}")
        if step.name in seen: raise ValueError(f"duplicate step: {step.name}")
        seen.add(step.name)
        if not isinstance(step.arguments, dict) or step.arguments: raise ValueError("step arguments must be an empty object in this fixture")
    if tuple(s.name for s in plan.steps) != ("load", "summarize", "validate"): raise ValueError("step order differs from the authorized task")
