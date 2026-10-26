"""Starter implementation.

This baseline is intentionally plausible but incomplete. It trusts provisional
labels, fits each source independently, and assumes sensor clocks are exact.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy.optimize import least_squares

from .physics import true_arrival_time


def _fit_source(seed: dict, observations: list[dict], sensors: dict, speeds: dict, bounds: dict) -> dict:
    if len(observations) < 4:
        return dict(seed)

    x0 = np.array([
        float(seed["x_km"]),
        float(seed["y_km"]),
        float(seed["depth_km"]),
        float(seed["origin_time_s"]),
    ])

    lo = [bounds["x_km"][0], bounds["y_km"][0], bounds["depth_km"][0], bounds["origin_time_s"][0]]
    hi = [bounds["x_km"][1], bounds["y_km"][1], bounds["depth_km"][1], bounds["origin_time_s"][1]]

    def residuals(x: np.ndarray) -> np.ndarray:
        source = {
            "x_km": x[0],
            "y_km": x[1],
            "depth_km": x[2],
            "origin_time_s": x[3],
        }
        values = []
        for observation in observations:
            predicted = true_arrival_time(source, sensors[observation["sensor_id"]], observation["mode"], speeds)
            values.append((float(observation["observed_time_s"]) - predicted) / max(float(observation["sigma_s"]), 0.01))
        return np.asarray(values)

    result = least_squares(residuals, x0, bounds=(lo, hi), loss="soft_l1", max_nfev=120)
    return {
        "id": seed["id"],
        "x_km": float(result.x[0]),
        "y_km": float(result.x[1]),
        "depth_km": float(result.x[2]),
        "origin_time_s": float(result.x[3]),
    }


def solve(payload: dict) -> dict:
    sensors = {s["id"]: s for s in payload["sensors"]}
    groups: dict[str, list[dict]] = defaultdict(list)
    clutter: list[str] = []

    for observation in payload["observations"]:
        initial = observation.get("initial_source_id")
        if initial is None:
            clutter.append(observation["id"])
        else:
            groups[initial].append(observation)

    sources = []
    for seed in payload["source_seeds"]:
        fitted = _fit_source(seed, groups.get(seed["id"], []), sensors, payload["speeds_km_s"], payload["bounds"])
        fitted["observation_ids"] = sorted(p["id"] for p in groups.get(seed["id"], []))
        sources.append(fitted)

    sensor_output = []
    for sensor in payload["sensors"]:
        sensor_output.append({"id": sensor["id"], "offset_s": 0.0, "drift_ppm": 0.0})

    return {
        "sources": sources,
        "sensors": sensor_output,
        "clutter_observation_ids": sorted(clutter),
    }
