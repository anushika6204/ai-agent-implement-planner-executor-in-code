# Reproducible defect record

**ID:** DEF-001 — planner proposal could request an unknown step.

**Fixture:** Replace the final `validate` step with `exfiltrate` in the valid fixture.

**Reproduction:** `python -m pytest tests/test_contract.py::test_wrong_steps_and_duplicate_rejected -q`

**Observed before fix:** An unchecked executor could dispatch the unknown name to its adapter.

**Fix:** Closed step allowlist, exact order, closed arguments schema, and validation before adapter dispatch.

**Regression:** `tests/test_contract.py::test_wrong_steps_and_duplicate_rejected` and `tests/test_boundary.py` assert rejection and zero adapter calls.
