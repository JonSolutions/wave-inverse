# Difficulty

This is an applied-mathematics and scientific-computing task built around a coupled nonlinear inverse problem. The starter looks reasonable because it refines source seeds with robust least squares, but it trusts provisional labels and assumes every sensor clock is exact. That local strategy breaks once clock drift, source reconstruction, missing observations, nearby clutter, and reassignment begin to interact.

The central difficulty is circular. Better source parameters improve association. Better association improves clock calibration. Better calibration changes the residuals used to reconstruct the sources. In addition, each sensor/mode channel has a one-observation-per-source constraint, so independently taking the nearest observation can produce a set of locally plausible choices that is globally impossible.

The task uses deterministic seeded synthetic data. The generator creates the observations from the travel-time and affine clock equations stated in `instruction.md`, while retaining latent source, clock, and observation-provenance values separately from the reference solver.

# Reference solution

The reference implementation uses a joint numerical approach. It repeatedly solves a constrained association problem inside each sensor/mode channel and then performs robust nonlinear least-squares estimation of the source parameters together with the non-anchor clock offsets and drifts. Unsupported observations remain clutter. The residual gate is tightened as the state improves.

The reference implementation uses only the payload and the solver-visible equations. It does not read hidden seeds, verifier code, or expected outputs. It is one working numerical method rather than a claim of a unique optimal algorithm.

# Verification

The verifier runs in a separate container with networking disabled. Only the declared `/app/waveinv` artifact is transferred from the agent environment. Hidden cases are regenerated deterministically from sealed seeds. Ground truth comes from the generator's latent values, not from reference-solver output.

The verifier checks the exact output schema, complete observation accounting, the sensor/mode uniqueness invariant, all published parameter tolerances, overall association accuracy, non-clutter source-assignment F1, clutter F1, the anchor gauge, CLI behavior, semantic determinism, and runtime. Reward is binary and every verifier test must pass.
