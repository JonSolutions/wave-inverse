from __future__ import annotations

from collections import defaultdict


def evaluate(result: dict, truth: dict) -> dict:
    by_source = {e["id"]: e for e in result["sources"]}
    by_sensor = {s["id"]: s for s in result["sensors"]}

    max_xy = 0.0
    max_depth = 0.0
    max_time = 0.0
    for eid, target in truth["sources"].items():
        got = by_source[eid]
        max_xy = max(max_xy, abs(float(got["x_km"]) - target["x_km"]), abs(float(got["y_km"]) - target["y_km"]))
        max_depth = max(max_depth, abs(float(got["depth_km"]) - target["depth_km"]))
        max_time = max(max_time, abs(float(got["origin_time_s"]) - target["origin_time_s"]))

    max_offset = 0.0
    max_drift = 0.0
    for sid, target in truth["sensors"].items():
        got = by_sensor[sid]
        max_offset = max(max_offset, abs(float(got["offset_s"]) - target["offset_s"]))
        max_drift = max(max_drift, abs(float(got["drift_ppm"]) - target["drift_ppm"]))

    predicted = {}
    for source in result["sources"]:
        for pid in source["observation_ids"]:
            predicted[pid] = source["id"]
    for pid in result["clutter_observation_ids"]:
        predicted[pid] = None

    total = len(truth["observation_to_source"])
    correct = sum(predicted.get(pid) == eid for pid, eid in truth["observation_to_source"].items())
    accuracy = correct / total if total else 1.0

    true_source_observations = {pid for pid, eid in truth["observation_to_source"].items() if eid is not None}
    predicted_source_observations = {pid for pid, eid in predicted.items() if eid is not None}
    correct_source_observations = {pid for pid in true_source_observations if predicted.get(pid) == truth["observation_to_source"][pid]}
    precision = len(correct_source_observations) / len(predicted_source_observations) if predicted_source_observations else 1.0
    recall = len(correct_source_observations) / len(true_source_observations) if true_source_observations else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    true_clutter = {pid for pid, eid in truth["observation_to_source"].items() if eid is None}
    predicted_clutter = {pid for pid, eid in predicted.items() if eid is None}
    clutter_correct = len(true_clutter & predicted_clutter)
    clutter_precision = clutter_correct / len(predicted_clutter) if predicted_clutter else (1.0 if not true_clutter else 0.0)
    clutter_recall = clutter_correct / len(true_clutter) if true_clutter else 1.0
    clutter_f1 = 2 * clutter_precision * clutter_recall / (clutter_precision + clutter_recall) if clutter_precision + clutter_recall else 0.0

    return {
        "max_xy_km": max_xy,
        "max_depth_km": max_depth,
        "max_origin_time_s": max_time,
        "max_offset_s": max_offset,
        "max_drift_ppm": max_drift,
        "assignment_accuracy": accuracy,
        "assignment_f1": f1,
        "clutter_f1": clutter_f1,
    }
