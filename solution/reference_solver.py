from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy.optimize import least_squares, linear_sum_assignment

from waveinv.physics import predict_observed_time


def solve(payload: dict) -> dict:
    sensors = payload["sensors"]
    sensor_by_id = {s["id"]: s for s in sensors}
    sensor_ids = [s["id"] for s in sensors]
    sensor_index = {sid: idx for idx, sid in enumerate(sensor_ids)}
    seeds = payload["source_seeds"]
    observations = payload["observations"]
    source_ids = [e["id"] for e in seeds]
    source_index = {eid: idx for idx, eid in enumerate(source_ids)}
    anchor_id = payload["anchor_sensor_id"]
    anchor_index = sensor_index[anchor_id]

    non_anchor = [idx for idx in range(len(sensors)) if idx != anchor_index]
    clock_slot = {idx: pos for pos, idx in enumerate(non_anchor)}

    values = []
    for seed in seeds:
        values.extend([
            float(seed["x_km"]),
            float(seed["y_km"]),
            float(seed["depth_km"]),
            float(seed["origin_time_s"]),
        ])
    for _ in non_anchor:
        values.extend([0.0, 0.0])
    theta = np.asarray(values, dtype=float)

    def unpack(vector: np.ndarray):
        sources = []
        for idx, seed in enumerate(seeds):
            base = 4 * idx
            sources.append({
                "id": seed["id"],
                "x_km": float(vector[base]),
                "y_km": float(vector[base + 1]),
                "depth_km": float(vector[base + 2]),
                "origin_time_s": float(vector[base + 3]),
            })
        offsets = np.zeros(len(sensors), dtype=float)
        drifts = np.zeros(len(sensors), dtype=float)
        base = 4 * len(seeds)
        for idx in non_anchor:
            slot = clock_slot[idx]
            offsets[idx] = vector[base + 2 * slot]
            drifts[idx] = vector[base + 2 * slot + 1]
        return sources, offsets, drifts

    lower = []
    upper = []
    bounds = payload["bounds"]
    for _ in seeds:
        lower.extend([bounds["x_km"][0], bounds["y_km"][0], bounds["depth_km"][0], bounds["origin_time_s"][0]])
        upper.extend([bounds["x_km"][1], bounds["y_km"][1], bounds["depth_km"][1], bounds["origin_time_s"][1]])
    for _ in non_anchor:
        lower.extend([bounds["offset_s"][0], bounds["drift_ppm"][0]])
        upper.extend([bounds["offset_s"][1], bounds["drift_ppm"][1]])
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)

    groups = defaultdict(list)
    for observation in observations:
        groups[(observation["sensor_id"], observation["mode"])].append(observation)

    assignment = None
    gate_s = 0.95
    label_bonus = 0.06

    for _iteration in range(14):
        sources, offsets, drifts = unpack(theta)
        new_assignment = {p["id"]: None for p in observations}

        for (sensor_id, mode), channel_observations in groups.items():
            sensor_i = sensor_index[sensor_id]
            sensor = sensor_by_id[sensor_id]
            rows = len(channel_observations)
            cols = len(sources) + rows
            clutter_cost = (gate_s / 0.05) ** 2
            cost = np.full((rows, cols), clutter_cost, dtype=float)

            for row, observation in enumerate(channel_observations):
                for col, source in enumerate(sources):
                    predicted = predict_observed_time(
                        source,
                        sensor,
                        mode,
                        payload["speeds_km_s"],
                        payload["reference_time_s"],
                        offsets[sensor_i],
                        drifts[sensor_i],
                    )
                    residual = float(observation["observed_time_s"]) - predicted
                    value = (residual / 0.05) ** 2
                    if observation.get("initial_source_id") == source["id"]:
                        value -= label_bonus
                    cost[row, col] = value

            row_ind, col_ind = linear_sum_assignment(cost)
            for row, col in zip(row_ind, col_ind):
                if col >= len(sources):
                    continue
                source = sources[col]
                observation = channel_observations[row]
                predicted = predict_observed_time(
                    source,
                    sensor,
                    mode,
                    payload["speeds_km_s"],
                    payload["reference_time_s"],
                    offsets[sensor_i],
                    drifts[sensor_i],
                )
                if abs(float(observation["observed_time_s"]) - predicted) <= gate_s:
                    new_assignment[observation["id"]] = source["id"]

        fitted_observations = [p for p in observations if new_assignment[p["id"]] is not None]

        def residuals(vector: np.ndarray) -> np.ndarray:
            sources_now, offsets_now, drifts_now = unpack(vector)
            residual = []
            for observation in fitted_observations:
                eid = new_assignment[observation["id"]]
                eidx = source_index[eid]
                sidx = sensor_index[observation["sensor_id"]]
                predicted = predict_observed_time(
                    sources_now[eidx],
                    sensor_by_id[observation["sensor_id"]],
                    observation["mode"],
                    payload["speeds_km_s"],
                    payload["reference_time_s"],
                    offsets_now[sidx],
                    drifts_now[sidx],
                )
                scale = max(float(observation["sigma_s"]), 0.012)
                residual.append((float(observation["observed_time_s"]) - predicted) / scale)

            # Weak regularization keeps early bad assignments from moving the state outside
            # the basin implied by the provided source seeds. It does not determine the answer.
            for idx, seed in enumerate(seeds):
                source = sources_now[idx]
                residual.extend([
                    (source["x_km"] - float(seed["x_km"])) / 8.0,
                    (source["y_km"] - float(seed["y_km"])) / 8.0,
                    (source["depth_km"] - float(seed["depth_km"])) / 8.0,
                    (source["origin_time_s"] - float(seed["origin_time_s"])) / 2.0,
                ])
            for idx in non_anchor:
                residual.extend([offsets_now[idx] / 1.0, drifts_now[idx] / 220.0])
            return np.asarray(residual, dtype=float)

        fitted = least_squares(
            residuals,
            theta,
            bounds=(lower, upper),
            loss="soft_l1",
            f_scale=2.0,
            max_nfev=400,
        )
        delta = float(np.max(np.abs(fitted.x - theta)))
        theta = fitted.x

        stable = assignment == new_assignment
        assignment = new_assignment
        gate_s = max(0.11, gate_s * 0.58)
        label_bonus *= 0.4
        if stable and delta < 1e-6:
            break

    sources, offsets, drifts = unpack(theta)
    observations_by_source = {eid: [] for eid in source_ids}
    clutter = []
    for observation in observations:
        eid = assignment[observation["id"]]
        if eid is None:
            clutter.append(observation["id"])
        else:
            observations_by_source[eid].append(observation["id"])

    source_output = []
    for source in sources:
        source_output.append({
            **source,
            "observation_ids": sorted(observations_by_source[source["id"]]),
        })

    sensor_output = []
    for idx, sensor in enumerate(sensors):
        sensor_output.append({
            "id": sensor["id"],
            "offset_s": float(offsets[idx]),
            "drift_ppm": float(drifts[idx]),
        })

    return {
        "sources": source_output,
        "sensors": sensor_output,
        "clutter_observation_ids": sorted(clutter),
    }
