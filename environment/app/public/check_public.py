from __future__ import annotations

import json
from pathlib import Path

from waveinv.schema import validate_output
from waveinv.solver import solve


HERE = Path(__file__).resolve().parent
source = json.loads((HERE / "case.json").read_text(encoding="utf-8"))
result = solve(source)
validate_output(result, source)

anchor_id = source["anchor_sensor_id"]
anchor = next(s for s in result["sensors"] if s["id"] == anchor_id)
assert abs(float(anchor["offset_s"])) <= 1e-10
assert abs(float(anchor["drift_ppm"])) <= 1e-10

print(json.dumps({
    "sources": len(result["sources"]),
    "sensors": len(result["sensors"]),
    "clutter": len(result["clutter_observation_ids"]),
    "status": "schema-valid",
}, sort_keys=True))
