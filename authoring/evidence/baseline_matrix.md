# Baseline and negative-control matrix

The verifier is designed to reject plausible shortcuts that look reasonable on easy data:

- keep the provisional labels and report zero sensor clocks;
- refit each source independently while keeping every sensor clock at zero;
- estimate source and clock parameters but attach observations greedily without enforcing channel-level one-to-one consistency;
- estimate only a constant clock offset and ignore drift over the time span;
- calibrate clocks once from provisional labels and never revisit association;
- return the source seeds almost unchanged and classify only obviously distant observations as clutter.

Local semantic checks on the final mathematical formulation show clear separation. The reference implementation passes all eight scientific case families. The starter passes none. The greedy joint negative control passes none because its locally attractive assignments lose clutter precision or violate the global association target. The static-label joint control passes none because incorrect provisional labels remain embedded in the fitted solution.

These controls are intentionally executable rather than hypothetical. They show that passing requires the coupled reasoning stated in the instruction, not merely valid JSON or a numerically smooth-looking fit. The same controls still need to be rerun through the final separate verifier image before release.
