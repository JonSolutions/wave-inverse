# Scientific and numerical provenance

All benchmark observations are synthetic and generated locally from the equations stated in `instruction.md`. No expected answer is copied from a publication or an external dataset. The generator stores its latent source parameters, sensor clock parameters, and observation provenance separately from the reference solver, which is why verifier truth does not depend on reference-solver output.

The task is grounded in standard applied-mathematics techniques:

- SciPy documents bounded nonlinear least-squares solvers and robust loss functions of the kind used in the reference implementation: https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html
- SciPy documents the linear-sum assignment problem used by the reference implementation for globally consistent matching inside a sensor/mode channel: https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linear_sum_assignment.html
- The inverse-problem structure follows the standard distinction between a forward model, noisy observations, nuisance parameters, and reconstruction from incomplete data. A general reference is A. Tarantola, *Inverse Problem Theory and Methods for Model Parameter Estimation*, SIAM, 2005, DOI 10.1137/1.9780898717921.

These references motivate the numerical work and provide established terminology. They do not define hidden seeds, hidden cases, expected outputs, grading thresholds, or the reference implementation.
