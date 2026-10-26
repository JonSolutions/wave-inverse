# Difficulty calibration plan

The intended failure is technical rather than contractual: a capable solver can implement a plausible local or partially joint estimator and still miss the interaction between sensor calibration, source reconstruction, clutter rejection, and globally consistent association.

Low-effort strategies are expected to fail by trusting provisional labels, holding clocks fixed, calibrating only once, or attaching each observation independently. A stronger attempt has a path to success by recognizing the coupled structure, repeatedly revising both continuous parameters and associations, and enforcing the channel invariant.

Development controls already establish a nontrivial partial-solution boundary: the starter passes 0/8 scientific families, the static-label joint control passes 0/8, the greedy joint control passes 0/8, and the reference passes 8/8.

External model calibration is still mandatory. The preferred easiness result is 0/3 or 1/3 solved. The full eight-run probe must remain inside the accepted 1-6/8 band, with a project target around 2-4/8. A 0/8 result is treated as a defect or excessive difficulty until trajectory review shows otherwise; 7/8 or 8/8 is too easy.
