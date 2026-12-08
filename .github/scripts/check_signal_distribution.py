"""Validate only explicitly supplied analysis JSON files."""

import json
from collections import Counter
from pathlib import Path


def _analysis_kind(path):
    name = Path(path).name
    if name.startswith("NIFTY50_WEEKLY_ENHANCED_"):
        return "enhanced"
    if name.startswith("NIFTY50_WEEKLY_"):
        return "standard"
    if name.startswith("NIFTY50_INTEGRATED_WEEKLY_"):
        return "integrated"
    return None


def inspect_distribution(records, field):
    values = [str(record.get(field, "")).strip().upper() for record in records]
    values = [value for value in values if value]
    if not values:
        return [], [f"No values found for {field}"]

    counts = Counter(values)
    warnings = []
    if len(counts) == 1:
        only_value = next(iter(counts))
        warnings.append(f"{field}={only_value} covers 100% of stocks")
    if field == "trade_signal" and "BUY" not in counts:
        warnings.append("No BUY trade signals today; this is allowed")
    return warnings, []


def check_output_files(paths):
    """Check distributions for output paths recorded during this run only."""
    warnings = []
    errors = []
    recognized = 0
    for raw_path in paths:
        path = Path(raw_path)
        kind = _analysis_kind(path)
        if kind is None or path.suffix.lower() != ".json":
            continue
        recognized += 1
        try:
            with path.open(encoding="utf-8") as stream:
                output = json.load(stream)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: invalid output JSON ({exc})")
            continue

        if kind == "integrated":
            records = output if isinstance(output, list) else None
            field = "trade_signal"
        else:
            records = output.get("Recommendations") if isinstance(output, dict) else None
            field = "Signal"
        if not isinstance(records, list) or not records:
            errors.append(f"{path.name}: no stock recommendations")
            continue
        local_warnings, local_errors = inspect_distribution(records, field)
        warnings.extend(f"{path.name}: {message}" for message in local_warnings)
        errors.extend(f"{path.name}: {message}" for message in local_errors)

    if recognized == 0:
        errors.append("No run-produced analysis JSON files were supplied")
    return warnings, errors
