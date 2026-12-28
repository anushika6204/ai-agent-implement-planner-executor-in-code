from __future__ import annotations
from time import perf_counter
from .contract import Checkpoint, ExecutionResult, Plan, Status
from .policy import Policy, authorize_and_validate
from .state import RunState
from .recovery import recovery_action

class StepFailure(Exception): pass
class StepTimeout(Exception): pass

class DeterministicAdapter:
    """Synthetic adapter; no external tools, network, or personal data."""
    def __init__(self, fail_step: str | None = None, timeout_step: str | None = None):
        self.fail_step, self.timeout_step, self.calls = fail_step, timeout_step, []
    def run(self, name: str) -> dict:
        self.calls.append(name)
        if name == self.timeout_step: raise StepTimeout("step exceeded deterministic time budget")
        if name == self.fail_step: return {"status": "unresolved", "detail": "fixture could not establish the expected fact"}
        return {"status": "success", "artifact": {"load":"synthetic_rows_loaded", "summarize":"synthetic_summary_created", "validate":"summary_schema_valid"}[name]}

def execute_plan(plan: Plan, role: str = "analyst", policy: Policy | None = None, adapter: DeterministicAdapter | None = None) -> ExecutionResult:
    policy = policy or Policy(); adapter = adapter or DeterministicAdapter(); start = perf_counter(); state = RunState(plan.correlation_id)
    try: authorize_and_validate(plan, role, policy)
    except PermissionError as exc: return ExecutionResult(plan.correlation_id, plan.plan_id, Status.BLOCKED, (), str(exc), {"tool_calls":0,"cost_units":0,"elapsed_ms":round((perf_counter()-start)*1000,3)})
    except (ValueError, TypeError) as exc: return ExecutionResult(plan.correlation_id, plan.plan_id, Status.REPLAN_REQUIRED, (), str(exc), {"tool_calls":0,"cost_units":0,"elapsed_ms":round((perf_counter()-start)*1000,3)})
    for i, step in enumerate(plan.steps):
        if len(adapter.calls) >= policy.max_cost_units:
            status=Status.FAILED; return ExecutionResult(plan.correlation_id,plan.plan_id,status,tuple(state.checkpoints),"cost budget exhausted",{"tool_calls":len(adapter.calls),"cost_units":len(adapter.calls),"elapsed_ms":round((perf_counter()-start)*1000,3)})
        if perf_counter()-start > policy.timeout_seconds:
            status=Status.TIMED_OUT; return ExecutionResult(plan.correlation_id, plan.plan_id, status, tuple(state.checkpoints), recovery_action(status), {"tool_calls":len(adapter.calls),"cost_units":len(adapter.calls),"elapsed_ms":round((perf_counter()-start)*1000,3)})
        try: raw=adapter.run(step.name)
        except StepTimeout:
            cp=Checkpoint(i, step.name, Status.TIMED_OUT, {"error":"step timed out"}, f"{plan.correlation_id}-e{i+1}"); state.add(cp); return ExecutionResult(plan.correlation_id,plan.plan_id,Status.TIMED_OUT,tuple(state.checkpoints),recovery_action(Status.TIMED_OUT),{"tool_calls":len(adapter.calls),"cost_units":len(adapter.calls),"elapsed_ms":round((perf_counter()-start)*1000,3)})
        if len(str(raw)) > policy.max_output_chars:
            status=Status.FAILED; return ExecutionResult(plan.correlation_id,plan.plan_id,status,tuple(state.checkpoints),"adapter output limit exceeded",{"tool_calls":len(adapter.calls),"cost_units":len(adapter.calls),"elapsed_ms":round((perf_counter()-start)*1000,3)})
        if raw.get("status") != "success":
            status=Status.UNRESOLVED; state.add(Checkpoint(i,step.name,status,{"detail":raw.get("detail","redacted")},f"{plan.correlation_id}-e{i+1}")); return ExecutionResult(plan.correlation_id,plan.plan_id,status,tuple(state.checkpoints),recovery_action(status),{"tool_calls":len(adapter.calls),"cost_units":len(adapter.calls),"elapsed_ms":round((perf_counter()-start)*1000,3)})
        state.add(Checkpoint(i,step.name,Status.COMPLETE,raw,f"{plan.correlation_id}-e{i+1}"))
    state.finish(Status.COMPLETE)
    return ExecutionResult(plan.correlation_id,plan.plan_id,Status.COMPLETE,tuple(state.checkpoints),None,{"tool_calls":len(adapter.calls),"cost_units":len(adapter.calls),"elapsed_ms":round((perf_counter()-start)*1000,3)})
