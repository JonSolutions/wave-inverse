# Identifiability and contract audit

The task fixes the global timing gauge by declaring one anchor sensor whose offset and drift are exactly zero. Source IDs are canonical, so source-permutation ambiguity is removed. The two propagation speeds, units, signs, drift reference, output schema, classification metrics, and every pass/fail threshold are stated in `instruction.md`.

The generated cases contain multiple sensors spread over a two-dimensional region and sources spanning a substantial time interval. This gives clock drift a measurable time baseline and gives source coordinates/depth multiple independent travel-time constraints. Missing observations and clutter remove information but do not introduce an alternate contractual interpretation.

Wrong-reading and partial-solution checks provide an empirical identifiability audit. Treating provisional labels as truth fails. Treating sensor clocks as exact fails. Performing joint continuous estimation but greedy observation attachment fails. The reference construction succeeds with numerical margin on all six development families.

This evidence does not claim a symbolic proof of global uniqueness for every possible payload within the numeric bounds. The verifier instead uses cases for which the seeded construction is recoverable under the published tolerances, and the agent is graded on those observable tolerances rather than on reproducing a particular optimization path.
