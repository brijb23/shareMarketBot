"""Validate daily signal distributions without rejecting a no-BUY day."""

import json
import sys
from collections import Counter
from pathlib import Path


def inspect_distribution(records, field, allow_none=False):
    values = [str(record.get(field, "NONE" if allow_none else "")).strip().upper() for record in records]
    values = [value for value in values if value]
    if not values:
        return [], [f"No values found for {field}"]

    counts = Counter(values)
    warnings = []
    errors = []
    if allow_none and "BUY" not in counts:
        warnings.append("No BUY trade signals today; this is allowed")
    if len(counts) == 1:
        only_value = next(iter(counts))
        if allow_none and only_value == "NONE":
            warnings.append("Trade signal NONE covers 100% of stocks; no-BUY days are allowed")
        else:
            errors.append(f"{field}={only_value} covers 100% of stocks")
    return warnings, errors


def _latest_json(directory, prefix):
    candidates = list(directory.glob(f"{prefix}*.json"))
    return max(candidates, key=lambda path: path.stat().st_mtime) if candidates else None


def check_outputs(directory):
    warnings = []
    errors = []
    for prefix in ("NIFTY50_WEEKLY_", "NIFTY50_WEEKLY_ENHANCED_"):
        path = _latest_json(directory, prefix)
        if prefix == "NIFTY50_WEEKLY_" and path and "_ENHANCED_" in path.name:
            standard_candidates = [
                item for item in directory.glob("NIFTY50_WEEKLY_*.json")
                if "_ENHANCED_" not in item.name
            ]
            path = max(standard_candidates, key=lambda item: item.stat().st_mtime) if standard_candidates else None
        if path is None:
            errors.append(f"Missing output for {prefix}")
            continue
        with path.open(encoding="utf-8") as stream:
            output = json.load(stream)
        records = output.get("Recommendations", [])
        local_warnings, local_errors = inspect_distribution(records, "Signal")
        warnings.extend(f"{path.name}: {message}" for message in local_warnings)
        errors.extend(f"{path.name}: {message}" for message in local_errors)

    path = _latest_json(directory, "NIFTY50_INTEGRATED_WEEKLY_")
    if path is None:
        errors.append("Missing output for NIFTY50_INTEGRATED_WEEKLY_")
    else:
        with path.open(encoding="utf-8") as stream:
            records = json.load(stream)
        local_warnings, local_errors = inspect_distribution(
            records, "trade_signal", allow_none=True
        )
        warnings.extend(f"{path.name}: {message}" for message in local_warnings)
        errors.extend(f"{path.name}: {message}" for message in local_errors)
    return warnings, errors


def main():
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("nifty50_analysis")
    warnings, errors = check_outputs(directory)
    for warning in warnings:
        print(f"::warning::{warning}")
    for error in errors:
        print(f"::error::{error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
