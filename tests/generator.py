from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class CaseSpec:
    seed: int
    sources: int = 7
    sensors: int = 11
    span_s: float = 7200.0
    clutter_fraction: float = 0.10
    near_clutter_fraction: float = 0.06
    wrong_label_fraction: float = 0.12
    dropout_fraction: float = 0.12
    observation_sigma_s: float = 0.008
    offset_max_s: float = 0.20
    drift_max_ppm: float = 60.0
    seed_xy_sigma_km: float = 1.5
    seed_depth_sigma_km: float = 1.2
    seed_time_sigma_s: float = 0.30
    close_pair_min_s: float = 3.5
    close_pair_max_s: float = 6.5


def generate_case(spec: CaseSpec) -> tuple[dict, dict]:
    rng = np.random.default_rng(spec.seed)
    reference_time_s = spec.span_s / 2.0
    speeds = {"fast": 6.0, "slow": 3.5}

    sensors = []
    truth_sensors = {}
    for idx in range(spec.sensors):
        if idx == 0:
            x_km, y_km = 5.0, 5.0
            offset_s, drift_ppm = 0.0, 0.0
        else:
            x_km, y_km = rng.uniform(0.0, 50.0, 2)
            offset_s = float(rng.uniform(-spec.offset_max_s, spec.offset_max_s))
            drift_ppm = float(rng.uniform(-spec.drift_max_ppm, spec.drift_max_ppm))
        sid = f"SEN{idx:02d}"
        sensors.append({"id": sid, "x_km": float(x_km), "y_km": float(y_km)})
        truth_sensors[sid] = {"offset_s": offset_s, "drift_ppm": drift_ppm}

    base_count = max(spec.sources - 2, 1)
    base_times = np.sort(rng.uniform(300.0, spec.span_s - 300.0, base_count))
    extras = []
    if spec.sources >= 2:
        extras.append(float(base_times[min(1, len(base_times) - 1)] + rng.uniform(spec.close_pair_min_s, spec.close_pair_max_s)))
    if spec.sources >= 3:
        extras.append(float(base_times[max(0, len(base_times) - 2)] + rng.uniform(spec.close_pair_min_s + 0.5, spec.close_pair_max_s + 1.0)))
    times = np.sort(np.concatenate([base_times, np.asarray(extras)]))[: spec.sources]

    truth_sources = {}
    sources = []
    for idx, origin_time_s in enumerate(times):
        x_km, y_km = rng.uniform(7.0, 43.0, 2)
        depth_km = float(rng.uniform(3.0, 14.0))
        eid = f"SRC{idx:02d}"
        source = {
            "id": eid,
            "x_km": float(x_km),
            "y_km": float(y_km),
            "depth_km": depth_km,
            "origin_time_s": float(origin_time_s),
        }
        sources.append(source)
        truth_sources[eid] = source

    observations_internal = []
    observation_index = 0
    for source in sources:
        for sensor in sensors:
            st_truth = truth_sensors[sensor["id"]]
            for mode, speed in (("fast", speeds["fast"]), ("slow", speeds["slow"])):
                if rng.random() < spec.dropout_fraction:
                    continue
                dx = source["x_km"] - sensor["x_km"]
                dy = source["y_km"] - sensor["y_km"]
                distance = math.sqrt(dx * dx + dy * dy + source["depth_km"] ** 2)
                true_arrival = source["origin_time_s"] + distance / speed
                observed = (
                    true_arrival
                    + st_truth["offset_s"]
                    + st_truth["drift_ppm"] * 1e-6 * (true_arrival - reference_time_s)
                    + rng.normal(0.0, spec.observation_sigma_s)
                )
                pid = f"OBS{observation_index:04d}"
                observations_internal.append({
                    "id": pid,
                    "sensor_id": sensor["id"],
                    "mode": mode,
                    "observed_time_s": float(observed),
                    "sigma_s": float(spec.observation_sigma_s),
                    "true_source_id": source["id"],
                })
                observation_index += 1

    clutter_count = int(round(spec.clutter_fraction * len(observations_internal)))
    for _ in range(clutter_count):
        sensor = sensors[int(rng.integers(0, len(sensors)))]
        mode = "fast" if rng.random() < 0.5 else "slow"
        pid = f"OBS{observation_index:04d}"
        observations_internal.append({
            "id": pid,
            "sensor_id": sensor["id"],
            "mode": mode,
            "observed_time_s": float(rng.uniform(100.0, spec.span_s + 50.0)),
            "sigma_s": float(spec.observation_sigma_s),
            "true_source_id": None,
        })
        observation_index += 1

    # Near-arrival clutter is a realistic hard case for automatic association methods. These
    # decoys sit close enough to a valid source prediction to fool independent
    # nearest-source attachment, but the true observation is systematically closer.
    true_snapshot = [p for p in observations_internal if p["true_source_id"] is not None]
    near_count = int(round(spec.near_clutter_fraction * len(true_snapshot)))
    if true_snapshot:
        chosen = rng.choice(len(true_snapshot), size=min(near_count, len(true_snapshot)), replace=False)
        for observation_pos in np.atleast_1d(chosen):
            base_observation = true_snapshot[int(observation_pos)]
            signed = -1.0 if rng.random() < 0.5 else 1.0
            delta = signed * float(rng.uniform(0.060, 0.090))
            pid = f"OBS{observation_index:04d}"
            observations_internal.append({
                "id": pid,
                "sensor_id": base_observation["sensor_id"],
                "mode": base_observation["mode"],
                "observed_time_s": float(base_observation["observed_time_s"] + delta),
                "sigma_s": float(spec.observation_sigma_s),
                "true_source_id": None,
                "decoy_of_source_id": base_observation["true_source_id"],
            })
            observation_index += 1

    source_ids = [source["id"] for source in sources]
    for observation in observations_internal:
        truth_id = observation["true_source_id"]
        if truth_id is None:
            decoy_eid = observation.get("decoy_of_source_id")
            if decoy_eid is not None and rng.random() < 0.65:
                initial = decoy_eid
            else:
                candidates = [None] * 9 + source_ids
                initial = candidates[int(rng.integers(0, len(candidates)))]
        elif rng.random() < spec.wrong_label_fraction:
            candidates = [None] + [eid for eid in source_ids if eid != truth_id]
            initial = candidates[int(rng.integers(0, len(candidates)))]
        else:
            initial = truth_id
        observation["initial_source_id"] = initial

    source_seeds = []
    for source in sources:
        source_seeds.append({
            "id": source["id"],
            "x_km": float(source["x_km"] + rng.normal(0.0, spec.seed_xy_sigma_km)),
            "y_km": float(source["y_km"] + rng.normal(0.0, spec.seed_xy_sigma_km)),
            "depth_km": float(np.clip(source["depth_km"] + rng.normal(0.0, spec.seed_depth_sigma_km), 1.0, 18.0)),
            "origin_time_s": float(source["origin_time_s"] + rng.normal(0.0, spec.seed_time_sigma_s)),
        })

    rng.shuffle(observations_internal)
    public_observations = [
        {
            "id": p["id"],
            "sensor_id": p["sensor_id"],
            "mode": p["mode"],
            "observed_time_s": p["observed_time_s"],
            "sigma_s": p["sigma_s"],
            "initial_source_id": p["initial_source_id"],
        }
        for p in observations_internal
    ]

    payload = {
        "reference_time_s": reference_time_s,
        "speeds_km_s": speeds,
        "bounds": {
            "x_km": [0.0, 50.0],
            "y_km": [0.0, 50.0],
            "depth_km": [1.0, 20.0],
            "origin_time_s": [0.0, spec.span_s],
            "offset_s": [-0.8, 0.8],
            "drift_ppm": [-150.0, 150.0],
        },
        "anchor_sensor_id": "SEN00",
        "sensors": sensors,
        "source_seeds": source_seeds,
        "observations": public_observations,
    }
    truth = {
        "sources": truth_sources,
        "sensors": truth_sensors,
        "observation_to_source": {p["id"]: p["true_source_id"] for p in observations_internal},
    }
    return payload, truth
