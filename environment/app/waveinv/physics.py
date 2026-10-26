from __future__ import annotations

from math import sqrt


def true_arrival_time(source: dict, sensor: dict, mode: str, speeds: dict) -> float:
    speed = float(speeds[mode])
    dx = float(source["x_km"]) - float(sensor["x_km"])
    dy = float(source["y_km"]) - float(sensor["y_km"])
    depth = float(source["depth_km"])
    distance = sqrt(dx * dx + dy * dy + depth * depth)
    return float(source["origin_time_s"]) + distance / speed


def observed_time_from_clock(
    true_arrival_s: float,
    offset_s: float,
    drift_ppm: float,
    reference_time_s: float,
) -> float:
    return (
        true_arrival_s
        + float(offset_s)
        + float(drift_ppm) * 1e-6 * (true_arrival_s - float(reference_time_s))
    )


def predict_observed_time(
    source: dict,
    sensor: dict,
    mode: str,
    speeds: dict,
    reference_time_s: float,
    offset_s: float,
    drift_ppm: float,
) -> float:
    arrival = true_arrival_time(source, sensor, mode, speeds)
    return observed_time_from_clock(arrival, offset_s, drift_ppm, reference_time_s)
