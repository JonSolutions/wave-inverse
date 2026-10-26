# Phase-1 idea check

Paste the following into the optional idea reviewer before submission:

Repair a scientific-computing package for a coupled nonlinear travel-time inverse problem. From noisy synthetic observations, the solver must jointly recover continuous source parameters, calibrate per-sensor clock offset and linear drift, enforce globally consistent one-to-one observation association inside each sensor/mode channel, and reject clutter even when provisional labels and source seeds are unreliable.

The verifier regenerates deterministic hidden cases from sealed seeds and compares the candidate with independently retained latent truth. It checks published numerical tolerances, assignment and clutter metrics, exact anchor constraints, schema, determinism, and runtime. The core work is applied mathematics: robust nonlinear estimation coupled to constrained data association, not domain-specific factual recall or hidden information.
