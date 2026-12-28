from __future__ import annotations
from dataclasses import asdict
from .contract import ExecutionResult
def result_record(result: ExecutionResult) -> dict:
    return {"correlation_id": result.correlation_id, "plan_id": result.plan_id, "status": result.status.value, "reason": result.reason, "metrics": result.metrics, "checkpoints": [{"index": c.index, "step": c.step, "status": c.status.value, "result": c.result, "evidence_id": c.evidence_id, "provenance": "deterministic_adapter"} for c in result.checkpoints]}
