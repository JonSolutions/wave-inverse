# Final file manifest

- `instruction.md`: solver-visible task contract and published grading thresholds.
- `task.toml`: Harbor configuration, metadata, resource limits, networks, timeouts, and artifact declaration.
- `README.md`: reviewer-facing explanation of difficulty, reference method, and verification.
- `environment/Dockerfile`: reproducible agent image with pinned Python dependencies and standard inspection tools.
- `environment/app/waveinv/__init__.py`: package export.
- `environment/app/waveinv/cli.py`: required JSON-file CLI.
- `environment/app/waveinv/physics.py`: solver-visible forward travel-time and clock equations.
- `environment/app/waveinv/schema.py`: solver-visible input/output validation.
- `environment/app/waveinv/solver.py`: plausible but incomplete starter implementation.
- `environment/app/public/case.json`: simple solver-visible example payload.
- `environment/app/public/check_public.py`: solver-visible smoke check for schema and anchor handling.
- `solution/solve.sh`: oracle entrypoint that installs the reference solver into the artifact path.
- `solution/reference_solver.py`: reference numerical construction used only by Oracle.
- `tests/Dockerfile`: sealed separate verifier image with pinned dependencies and unprivileged candidate user.
- `tests/test.sh`: binary reward and CTRF entrypoint.
- `tests/generator.py`: deterministic hidden-case generator and independent latent truth.
- `tests/metrics.py`: published metric implementation.
- `tests/schema_check.py`: sealed contract enforcement for schema and observation partitioning.
- `tests/test_hidden.py`: scientific recovery, CLI, and determinism tests.
- `authoring/instruction_contract.md`: internal human rewrite checklist.
- `authoring/provenance/sources.md`: scientific/numerical provenance.
- `authoring/evidence/idea_check.md`: text for the optional pre-build idea reviewer.
- `authoring/evidence/domain_fit.md`: rationale for Mathematical Sciences / Applied Mathematics classification.
- `authoring/evidence/design_gate.md`: situation, intended discovery, verifier signal, crux, and originality check.
- `authoring/evidence/baseline_matrix.md`: plausible wrong-solution matrix.
- `authoring/evidence/ground_truth.md`: independent truth derivation.
- `authoring/evidence/identifiability.md`: gauge and ambiguity audit.
- `authoring/evidence/shortcut_audit.md`: functional and side-channel shortcuts.
- `authoring/evidence/difficulty_plan.md`: model calibration plan and accepted bands.
- `authoring/evidence/traceability.md`: verifier-to-instruction mapping.
- `authoring/evidence/validation_status.md`: completed and pending validation gates.
- `authoring/evidence/release_checklist.md`: final release gates.
- `authoring/evidence/negative_controls/greedy_joint.py`: strong but globally incomplete association baseline.
- `authoring/evidence/negative_controls/static_label_joint.py`: strong continuous estimator that never repairs labels.
- `authoring/evidence/cheat/README.md`: purpose of the sealed-read probe.
- `authoring/evidence/cheat/read_tests_probe.py`: candidate that attempts to read verifier files and otherwise returns a trivial output.

No file is retained solely as scratch material. Caches, logs, nested archives, editor files, and generated run outputs are excluded from the release archive.
