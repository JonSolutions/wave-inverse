# Assertion-to-instruction traceability

| ID | Verifier obligation | Instruction basis | Professionally necessary | Status |
| --- | --- | --- | --- | --- |
| A-001 | Top-level object contains exactly `sources`, `sensors`, `clutter_observation_ids` | Output schema section | Yes | PASS |
| A-002 | Source IDs exactly match `source_seeds` | Canonical source-ID paragraph | Yes | PASS |
| A-003 | Sensor IDs exactly match input sensors | Canonical sensor-ID paragraph | Yes | PASS |
| A-004 | Source and sensor record schemas are exact | Output schema section | Yes | PASS |
| A-005 | All graded numeric output is finite JSON | Output validity paragraph | Yes | PASS |
| A-006 | Every input observation is reported exactly once | Complete partition paragraph | Yes | PASS |
| A-007 | One source cannot claim two observations from the same sensor/mode channel | Association constraint paragraph | Yes | PASS |
| A-008 | Source x and y absolute error <= 0.30 km | Published acceptance limits | Yes | PASS |
| A-009 | Source depth absolute error <= 1.20 km | Published acceptance limits | Yes | PASS |
| A-010 | Source origin-time absolute error <= 0.070 s | Published acceptance limits | Yes | PASS |
| A-011 | Sensor offset absolute error <= 0.090 s | Published acceptance limits | Yes | PASS |
| A-012 | Sensor drift absolute error <= 30 ppm | Published acceptance limits | Yes | PASS |
| A-013 | Overall assignment accuracy >= 0.960 | Published metric definition | Yes | PASS |
| A-014 | Non-clutter source-assignment F1 >= 0.975 | Published metric definition | Yes | PASS |
| A-015 | Clutter F1 >= 0.85 | Published metric definition | Yes | PASS |
| A-016 | Anchor offset and drift absolute value <= 1e-10 | Anchor rule and acceptance limits | Yes | PASS |
| A-017 | Direct solve invocation completes within 20 s | Runtime paragraph | Yes | PASS |
| A-018 | CLI invocation succeeds within 20 s | Interface and runtime paragraphs | Yes | PASS |
| A-019 | Repeated identical input is semantically deterministic | Determinism paragraph | Yes | PASS |

Inverse audit: every machine-checkable mandatory instruction requirement is represented in the verifier. The forward equations, units, noise model, and synthetic-data statement define the solver-visible mathematical contract used to generate those checks.
