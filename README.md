# Planner–Executor in Code: hands-on assessment

A small, deterministic Python 3.11+ implementation of a planner–executor contract. It uses synthetic fixtures only and does not call live providers or external services.

## Setup

From this project directory, create and activate an isolated environment, then install the pinned test dependency:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```powershell
$env:PYTHONPATH = "src"
python -m implement_planner_executor_in_code
python -m implement_planner_executor_in_code --fail-step summarize
python -m implement_planner_executor_in_code --timeout-step summarize
```

The normal run emits `complete` with three ordered checkpoints. Failure and timeout stop at the affected step and preserve prior checkpoints.

## Tests and evidence

```powershell
python -m pytest -q
```

Review the saved trace samples in `traces/`, test matrix in `reports/test_matrix.md`, measurements in `reports/measurements.json`, and defect record in `reports/defect-record.md`. The test output is recorded in `reports/test-output.txt`.

## Design and safety

The trust boundary is `contract.validate_plan`, called through policy checks before dispatch. The only accepted plan has revision 1, authorized owner context, the `synthetic-demo` scope, empty step arguments, and the exact `load → summarize → validate` sequence. Roles and scope are checked in application code. There are explicit complete, blocked, failed, unresolved, timed-out, and replan-required outcomes. Checkpoints include correlation and evidence IDs; generated plan text is not evidence. See `reports/architecture.md` for invariants, threat analysis, recovery, trade-offs, and residual risk.

## Recovery

A blocked proposal requires corrected authorization context. A malformed/stale proposal requires a new validated planner proposal. Unresolved and timed-out results preserve checkpoints and stop further calls. Do not replay a consequential real operation without an explicit new authorization; this example adapter is deterministic and side-effect free.

## Limits

This assessment fixture has no live planner, provider, personal data, or secrets. The synchronous runner checks the run deadline between calls; a production adapter must enforce a per-call deadline. Cost is a simple one-unit-per-tool-call estimate. The saved complete trace is a redacted sample; runtime latency is emitted by the CLI.
