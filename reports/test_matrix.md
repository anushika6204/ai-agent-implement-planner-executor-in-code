# Test matrix

| Area | Evidence | Expected result |
|---|---|---|
| Contract and trust boundary | `tests/test_contract.py` | Malformed, untrusted, unknown, duplicate, and open-schema proposals rejected |
| Normal flow | `tests/test_primary.py` | Exactly three ordered checkpoints; correlated evidence IDs |
| Unresolved and timeout | `tests/test_primary.py` | Stop at failing step and preserve earlier checkpoints |
| Authorization and scope | `tests/test_boundary.py` | Deny before any adapter call |
| Stale, duplicate, malformed, over budget | `tests/test_boundary.py` | Replan required; zero protected calls |
| Output budget and replay | `tests/test_boundary.py` | Stop after oversized output; deterministic repeat |
| State integrity and recovery | `tests/test_recovery.py` | Terminal state immutable; recovery stated |
