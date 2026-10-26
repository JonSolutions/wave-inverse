# Design gate

Situation: A scientific-computing package receives approximate source seeds and noisy travel-time observations from a distributed sensor network. The observations arrive in two propagation modes. Some provisional labels are wrong, some observations are clutter, and every non-reference sensor has an unknown clock offset and linear drift.

Discovery/failure: Source reconstruction, observation association, and sensor calibration are coupled. A solver that handles any one of them in isolation can produce numerically plausible parameters while leaving systematic timing residuals or globally inconsistent channel assignments. The hard boundary is the one-observation-per-source rule inside each sensor/mode channel, especially when a clutter observation is deliberately placed close to a genuine arrival.

Verifier signal: A deterministic synthetic generator retains source parameters, sensor clocks, and observation provenance independently of the reference implementation. The verifier therefore measures numerical reconstruction error, association quality, clutter quality, gauge handling, determinism, and runtime directly against latent truth.

Crux statement: The agent must realize that calibration and association change the inverse problem seen by each other, apply a genuinely joint numerical strategy, and preserve the one-observation-per-source-per-sensor/mode invariant while allowing clutter.

Originality check: The task is not a scheduling, queueing, CDC, calendar, or simple regression problem. Its core is a nonlinear inverse problem with nuisance calibration variables and a combinatorial association layer. The reference implementation and verifier are built around continuous residual geometry plus channel-level matching rather than a reused discrete workflow template.
