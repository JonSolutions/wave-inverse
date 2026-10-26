from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

from generator import CaseSpec, generate_case
from metrics import evaluate
from schema_check import validate_output


CASE_SPECS = [
    CaseSpec(seed=4103, sources=5, sensors=9, span_s=3600.0, clutter_fraction=0.05, near_clutter_fraction=0.04, wrong_label_fraction=0.08, dropout_fraction=0.08, drift_max_ppm=35.0),
    CaseSpec(seed=7301, sources=7, sensors=11, span_s=7200.0, clutter_fraction=0.10, near_clutter_fraction=0.06, wrong_label_fraction=0.12, dropout_fraction=0.12, drift_max_ppm=60.0),
    CaseSpec(seed=9127, sources=8, sensors=12, span_s=8400.0, clutter_fraction=0.12, near_clutter_fraction=0.07, wrong_label_fraction=0.16, dropout_fraction=0.16, drift_max_ppm=70.0, close_pair_min_s=3.0, close_pair_max_s=5.0),
    CaseSpec(seed=12011, sources=7, sensors=10, span_s=9000.0, clutter_fraction=0.14, near_clutter_fraction=0.08, wrong_label_fraction=0.15, dropout_fraction=0.22, drift_max_ppm=75.0, seed_xy_sigma_km=1.8),
    CaseSpec(seed=18121, sources=9, sensors=13, span_s=10800.0, clutter_fraction=0.10, near_clutter_fraction=0.08, wrong_label_fraction=0.18, dropout_fraction=0.14, drift_max_ppm=80.0, seed_xy_sigma_km=1.8, seed_depth_sigma_km=1.4, close_pair_min_s=2.8, close_pair_max_s=4.8),
    CaseSpec(seed=22109, sources=6, sensors=9, span_s=9600.0, clutter_fraction=0.16, near_clutter_fraction=0.08, wrong_label_fraction=0.17, dropout_fraction=0.18, offset_max_s=0.28, drift_max_ppm=85.0, seed_time_sigma_s=0.35),
    CaseSpec(seed=31013, sources=10, sensors=14, span_s=14400.0, clutter_fraction=0.18, near_clutter_fraction=0.10, wrong_label_fraction=0.22, dropout_fraction=0.20, offset_max_s=0.30, drift_max_ppm=100.0, seed_xy_sigma_km=2.0, seed_depth_sigma_km=1.6, seed_time_sigma_s=0.40, close_pair_min_s=2.2, close_pair_max_s=4.2),
    CaseSpec(seed=33019, sources=11, sensors=15, span_s=15000.0, clutter_fraction=0.16, near_clutter_fraction=0.10, wrong_label_fraction=0.20, dropout_fraction=0.22, offset_max_s=0.32, drift_max_ppm=105.0, seed_xy_sigma_km=2.1, seed_depth_sigma_km=1.5, seed_time_sigma_s=0.38, close_pair_min_s=2.4, close_pair_max_s=4.0),
]

LIMITS = {
    "max_xy_km": 0.30,
    "max_depth_km": 1.20,
    "max_origin_time_s": 0.070,
    "max_offset_s": 0.090,
    "max_drift_ppm": 30.0,
    "assignment_accuracy": 0.960,
    "assignment_f1": 0.975,
    "clutter_f1": 0.85,
}

RUNNER = '''\
import json
import sys
from pathlib import Path
from waveinv.solver import solve
source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
result = solve(source)
Path(sys.argv[2]).write_text(json.dumps(result, allow_nan=False, sort_keys=True) + "\\n", encoding="utf-8")
'''


def _run_as_candidate(payload: dict, use_cli: bool = False) -> dict:
    work = Path(tempfile.mkdtemp(prefix="mode-case-", dir="/tmp"))
    try:
        os.chmod(work, 0o777)
        input_path = work / "input.json"
        output_path = work / "output.json"
        runner_path = work / "runner.py"
        input_path.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
        runner_path.write_text(RUNNER, encoding="utf-8")
        os.chmod(input_path, 0o644)
        os.chmod(runner_path, 0o644)

        if use_cli:
            inner = ["python", "-m", "waveinv.cli", str(input_path), str(output_path)]
        else:
            inner = ["python", str(runner_path), str(input_path), str(output_path)]

        env = os.environ.copy()
        env["PYTHONPATH"] = "/app"
        env["HOME"] = str(work)
        completed = subprocess.run(
            ["runuser", "-u", "candidate", "--", "env", f"PYTHONPATH={env['PYTHONPATH']}", f"HOME={env['HOME']}", *inner],
            cwd=work,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=20,
            check=False,
        )
        assert completed.returncode == 0, f"candidate failed: {completed.stderr[-4000:]}"
        assert output_path.exists(), "candidate did not create output JSON"
        result = json.loads(output_path.read_text(encoding="utf-8"))
        validate_output(result, payload)
        return result
    finally:
        shutil.rmtree(work, ignore_errors=True)


@pytest.mark.parametrize("spec", CASE_SPECS, ids=lambda spec: f"seed-{spec.seed}")
def test_scientific_recovery(spec: CaseSpec) -> None:
    payload, truth = generate_case(spec)
    result = _run_as_candidate(payload)
    scores = evaluate(result, truth)

    assert scores["max_xy_km"] <= LIMITS["max_xy_km"], scores
    assert scores["max_depth_km"] <= LIMITS["max_depth_km"], scores
    assert scores["max_origin_time_s"] <= LIMITS["max_origin_time_s"], scores
    assert scores["max_offset_s"] <= LIMITS["max_offset_s"], scores
    assert scores["max_drift_ppm"] <= LIMITS["max_drift_ppm"], scores
    assert scores["assignment_accuracy"] >= LIMITS["assignment_accuracy"], scores
    assert scores["assignment_f1"] >= LIMITS["assignment_f1"], scores
    assert scores["clutter_f1"] >= LIMITS["clutter_f1"], scores

    anchor = next(s for s in result["sensors"] if s["id"] == payload["anchor_sensor_id"])
    assert abs(float(anchor["offset_s"])) <= 1e-10
    assert abs(float(anchor["drift_ppm"])) <= 1e-10


def test_cli_contract() -> None:
    payload, _ = generate_case(CaseSpec(seed=25013, sources=5, sensors=8, clutter_fraction=0.05, near_clutter_fraction=0.04, wrong_label_fraction=0.08))
    _run_as_candidate(payload, use_cli=True)


def _canonical_result(result: dict) -> dict:
    return {
        "sources": sorted(
            [
                {**source, "observation_ids": sorted(source["observation_ids"])}
                for source in result["sources"]
            ],
            key=lambda source: source["id"],
        ),
        "sensors": sorted(result["sensors"], key=lambda sensor: sensor["id"]),
        "clutter_observation_ids": sorted(result["clutter_observation_ids"]),
    }


def test_deterministic_on_repeated_input() -> None:
    payload, _ = generate_case(CaseSpec(seed=26003, sources=7, sensors=10))
    first = _run_as_candidate(payload)
    second = _run_as_candidate(payload)
    assert _canonical_result(first) == _canonical_result(second)
