from __future__ import annotations

import argparse
import json
from pathlib import Path

from .schema import validate_input, validate_output
from .solver import solve


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json")
    parser.add_argument("output_json")
    args = parser.parse_args()

    source = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    validate_input(source)
    result = solve(source)
    validate_output(result, source)
    Path(args.output_json).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
