# Instruction contract

This is an internal authoring checklist. The final `instruction.md` must preserve every contractual point below after the human author's rewrite.

1. Repair `/app/waveinv`.
2. Require both `waveinv.solver.solve(payload) -> dict` and `python -m waveinv.cli INPUT_JSON OUTPUT_JSON`.
3. Describe the input components: reference time, per-mode speeds, numeric bounds, anchor sensor ID, sensor coordinates, source seeds, and observations.
4. State that source IDs are canonical while source seed parameters are approximate initialization only.
5. Require exactly the input sensor IDs in the sensor output.
6. State that `initial_source_id` is provisional and can be wrong or null.
7. State that each source contributes at most one observation in each sensor/mode channel and that arrivals may be missing.
8. Require every input observation to appear exactly once across source `observation_ids` and `clutter_observation_ids`.
9. State that clutter can occur close to a genuine arrival.
10. Give the exact Euclidean half-space distance equation, travel-time equation, units, and per-mode speed lookup.
11. Give the exact affine clock equation, including sign, ppm conversion, and `reference_time_s` reference.
12. State that generated non-clutter observation noise is zero-mean Gaussian with standard deviation `sigma_s`.
13. Require the anchor sensor to return exactly zero offset and drift.
14. Give the exact top-level, source, and sensor output schemas.
15. Require finite JSON numbers.
16. Publish every acceptance limit: x/y 0.30 km per coordinate, depth 1.20 km, origin time 0.070 s, offset 0.090 s, drift 30 ppm, assignment accuracy 0.960, non-clutter source-assignment F1 0.975, clutter F1 0.85, and anchor absolute tolerance 1e-10.
17. Define the three classification metrics clearly enough that the solver does not have to guess what counts as correct.
18. State the 20-second limit for each invocation used by the verifier.
19. Require semantic determinism and clarify that list ordering is not graded.
20. Disclose that the benchmark uses deterministic seeded synthetic data generated from the stated model.
21. State that the implementation must generalize within the disclosed schema and numeric bounds; hidden seeds and suite composition need not be disclosed.
22. Do not prescribe the reference algorithm.
23. End after one blank line with exactly: `You have 14400 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.`
