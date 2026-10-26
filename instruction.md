# Wave inverse repair

The scientific-computing package at `/app/waveinv` is incomplete. It processes a synthetic multi-speed travel-time experiment in which several transient sources are observed by a network of imperfectly synchronized sensors. Repair the package so that one call reconstructs the source parameters, calibrates the sensor clocks, associates the observations consistently, and separates unexplained observations as clutter.

Both public entry points are required:

```text
waveinv.solver.solve(payload) -> dict
python -m waveinv.cli INPUT_JSON OUTPUT_JSON
```

The input payload contains `reference_time_s`, `speeds_km_s`, numeric `bounds`, one `anchor_sensor_id`, sensor coordinates, `source_seeds`, and `observations`. The public example at `/app/public/case.json` shows the concrete JSON layout.

Source IDs in `source_seeds` are canonical identifiers. Return exactly those IDs, with no additions or omissions. A seed's `x_km`, `y_km`, `depth_km`, and `origin_time_s` values are approximate starting estimates, not ground truth. Return exactly one sensor record for every input sensor ID.

Each observation contains a provisional `initial_source_id`. It can be correct, wrong, or `null`, and it is not binding. An observation may be reassigned to another canonical source or classified as clutter when that is the result consistent with the model.

Each physical source contributes at most one observation for a given sensor and propagation mode. Therefore, inside one `(sensor_id, mode)` channel, one observation can belong to at most one source and one source can use at most one observation. Some source/sensor/mode arrivals can be missing. Clutter observations are allowed anywhere in the time record, including close to a genuine arrival.

Every input observation must be represented exactly once in the result. It must appear either in one source's `observation_ids` list or in the top-level `clutter_observation_ids` list. It must not appear in both places, in two sources, or nowhere.

The data are deterministic seeded synthetic observations generated from the disclosed model below. They are not measurements from a real experiment. Distances are in kilometres and times are in seconds. Sensors lie on the surface.

For a source and sensor, define

```text
distance_km = sqrt(
    (source_x_km - sensor_x_km)^2
    + (source_y_km - sensor_y_km)^2
    + depth_km^2
)
```

For an observation with propagation `mode`,

```text
true_arrival_s = origin_time_s + distance_km / speeds_km_s[mode]
```

The sensor clock reports

```text
observed_time_s = true_arrival_s
                + offset_s
                + drift_ppm * 1e-6 * (true_arrival_s - reference_time_s)
                + observation_noise_s
```

`offset_s` is a constant offset in seconds. `drift_ppm` is linear clock drift in parts per million. The drift term is referenced to `true_arrival_s - reference_time_s`, with the `1e-6` conversion shown above. For generated non-clutter observations, `observation_noise_s` is zero-mean Gaussian noise with standard deviation equal to that observation's `sigma_s` field.

The sensor named by `anchor_sensor_id` fixes the timing gauge. Return that sensor with exactly `offset_s = 0` and `drift_ppm = 0`.

The result must be a JSON-compatible object with exactly these top-level keys:

```text
sources
sensors
clutter_observation_ids
```

`sources` must be a list. Every source object must contain exactly:

```text
id
x_km
y_km
depth_km
origin_time_s
observation_ids
```

`sensors` must be a list. Every sensor object must contain exactly:

```text
id
offset_s
drift_ppm
```

`observation_ids` and `clutter_observation_ids` must contain only input observation IDs. Every returned numeric value must be a finite JSON number. `NaN`, `Infinity`, and `-Infinity` are invalid.

Correctness is measured against latent values retained independently by the deterministic synthetic generator. Every graded case must satisfy all of the following requirements:

- For every source, absolute `x_km` error and absolute `y_km` error must each be at most 0.30 km.
- For every source, absolute `depth_km` error must be at most 1.20 km.
- For every source, absolute `origin_time_s` error must be at most 0.070 s.
- For every sensor, absolute `offset_s` error must be at most 0.090 s.
- For every sensor, absolute `drift_ppm` error must be at most 30 ppm.
- Overall observation assignment accuracy must be at least 0.960. An observation is correct only when the returned source ID, or the returned clutter classification, matches generator truth.
- Non-clutter source-assignment F1 must be at least 0.975. Precision and recall are computed over non-clutter observations, and a true positive requires assignment to the correct canonical source ID.
- Clutter F1 must be at least 0.85, with generator-labelled clutter as the positive class.
- The anchor sensor's absolute offset and drift values must each be at most `1e-10`.

Each solver or CLI invocation used by the verifier must finish within 20 seconds under the verifier resource limits. Repeated identical input must produce the same semantic result. Ordering of sources, sensors, and observation-ID lists is not graded, but the numeric values and classifications must be deterministic.

The implementation must generalize to cases following the disclosed schema, equations, and numeric bounds. Hidden seeds and the composition of the hidden case suite are not disclosed. No unstated mathematical convention is required to meet the checks above.

You have 14400 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
