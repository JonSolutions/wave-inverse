# Ground-truth construction

The verifier does not grade against a stored reference-solver answer.

For each sealed seed, `tests/generator.py` first samples latent source positions, depths, origin times, sensor clock offsets, sensor clock drifts, missing-arrival decisions, and clutter identities. It then computes non-clutter arrival times from the published travel-time equation, applies the published affine clock equation, and adds Gaussian observation noise with the published `sigma_s`. The latent values are returned to the verifier separately from the solver-visible payload.

The candidate receives only the payload: approximate source seeds, sensor coordinates, provisional labels, observations, model speeds, bounds, the reference time, and the anchor sensor ID. The reference solver receives exactly the same solver-visible information. Neither implementation is used to construct latent truth.

This separation provides the ground-truth proof required for the task. Changing or deleting the reference solver does not change what the hidden cases consider correct.
