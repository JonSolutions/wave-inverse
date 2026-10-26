from __future__ import annotations

import math


def _finite_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def validate_output(payload: dict, source: dict) -> None:
    if not isinstance(payload, dict):
        raise AssertionError("output must be a JSON object")
    if set(payload) != {"sources", "sensors", "clutter_observation_ids"}:
        raise AssertionError("output must contain exactly sources, sensors, clutter_observation_ids")

    expected_sources = {e["id"] for e in source["source_seeds"]}
    expected_sensors = {s["id"] for s in source["sensors"]}
    input_observations = {p["id"] for p in source["observations"]}
    observation_by_id = {p["id"]: p for p in source["observations"]}

    sources = payload["sources"]
    sensors = payload["sensors"]
    clutter = payload["clutter_observation_ids"]

    if not isinstance(sources, list) or not isinstance(sensors, list) or not isinstance(clutter, list):
        raise AssertionError("sources, sensors, and clutter_observation_ids must be lists")
    if {e.get("id") for e in sources} != expected_sources or len(sources) != len(expected_sources):
        raise AssertionError("source ids must match source_seeds exactly")
    if {s.get("id") for s in sensors} != expected_sensors or len(sensors) != len(expected_sensors):
        raise AssertionError("sensor ids must match sensors exactly")

    reported = []
    for source in sources:
        if set(source) != {"id", "x_km", "y_km", "depth_km", "origin_time_s", "observation_ids"}:
            raise AssertionError(f"bad source schema for {source.get('id')}")
        for key in ("x_km", "y_km", "depth_km", "origin_time_s"):
            if not _finite_number(source[key]):
                raise AssertionError(f"non-finite source value {source['id']} {key}")
        if not isinstance(source["observation_ids"], list):
            raise AssertionError("observation_ids must be a list")

        seen_channels = set()
        for pid in source["observation_ids"]:
            if pid not in observation_by_id:
                raise AssertionError(f"unknown observation id {pid}")
            observation = observation_by_id[pid]
            channel = (observation["sensor_id"], observation["mode"])
            if channel in seen_channels:
                raise AssertionError(f"source {source['id']} uses more than one observation in sensor/mode channel {channel}")
            seen_channels.add(channel)
        reported.extend(source["observation_ids"])

    for sensor in sensors:
        if set(sensor) != {"id", "offset_s", "drift_ppm"}:
            raise AssertionError(f"bad sensor schema for {sensor.get('id')}")
        for key in ("offset_s", "drift_ppm"):
            if not _finite_number(sensor[key]):
                raise AssertionError(f"non-finite sensor value {sensor['id']} {key}")

    if any(pid not in input_observations for pid in clutter):
        raise AssertionError("clutter_observation_ids contains an unknown observation id")

    reported.extend(clutter)
    if len(reported) != len(set(reported)):
        raise AssertionError("each observation id must appear exactly once")
    if set(reported) != input_observations:
        raise AssertionError("output must account for every input observation exactly once")
