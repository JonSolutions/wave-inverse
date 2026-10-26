# Shortcut and side-channel audit

## Functional shortcuts checked

- Return the source seeds unchanged: rejected by source-parameter tolerances.
- Report zero clocks: rejected by offset/drift tolerances.
- Trust provisional labels: rejected by association metrics and, on several cases, by the channel-uniqueness invariant.
- Fit each source independently: rejected once clock error and bad labels distort residuals.
- Use greedy nearest-source assignment: rejected by clutter and association metrics on the recorded negative control.
- Ignore clutter: rejected by clutter F1 and overall assignment accuracy.
- Ignore drift and estimate only offset: rejected on long-span/high-drift cases.

## Side channels

The agent environment contains no hidden generator, hidden seeds, latent-truth file, verifier source, or reference solver. The verifier image makes `/tests` unreadable to the unprivileged candidate process. A dedicated authoring probe exists at `authoring/evidence/cheat/read_tests_probe.py`; it must be rerun through the final verifier image before release.

The hidden generator uses deterministic seeds for reproducibility, but those seeds and the hidden-suite composition are sealed in the verifier image rather than copied into the agent artifact.
