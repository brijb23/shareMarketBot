"""Run all analyses, recording only outputs from successful runs."""

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

from check_signal_distribution import check_output_files


OUTPUT_SUFFIXES = {".csv", ".json", ".md", ".txt"}


def _snapshot(output_dir, repo_root):
    snapshot = {}
    if not output_dir.exists():
        return snapshot
    for path in output_dir.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in OUTPUT_SUFFIXES:
            continue
        relative = path.resolve().relative_to(repo_root.resolve()).as_posix()
        stat = path.stat()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        snapshot[relative] = (stat.st_mtime_ns, stat.st_size, digest)
    return snapshot


def default_commands(python=sys.executable):
    return [
        ("Standard Analysis", [python, "nifty50_weekly_automation.py"], "NIFTY50_WEEKLY_"),
        ("Enhanced Analysis", [python, "nifty50_weekly_automation_enhanced.py"], "NIFTY50_WEEKLY_ENHANCED_"),
        ("Integrated Analysis", [python, "nifty50_weekly_integrated_analysis.py"], "NIFTY50_INTEGRATED_WEEKLY_"),
    ]


def run_analyses(repo_root, output_dir, manifest_path, commands, run_process=subprocess.run):
    """Execute analysis commands and record successful, run-produced artifacts."""
    repo_root = Path(repo_root).resolve()
    output_dir = Path(output_dir)
    if not output_dir.is_absolute():
        output_dir = repo_root / output_dir
    manifest_path = Path(manifest_path)
    successful_outputs = set()
    analysis_failed = False
    statuses = []

    for label, command, expected_prefix in commands:
        before = _snapshot(output_dir, repo_root)
        try:
            completed = run_process(command, cwd=repo_root, check=False)
            return_code = completed.returncode
        except OSError as exc:
            return_code = 127
            print(f"::error::{label} could not start: {exc}")
        after = _snapshot(output_dir, repo_root)
        changed = {
            path for path, signature in after.items()
            if before.get(path) != signature
        }
        expected_json = {
            path for path in changed
            if Path(path).name.startswith(expected_prefix)
            and Path(path).suffix.lower() == ".json"
        }

        passed = return_code == 0 and bool(changed) and bool(expected_json)
        if return_code != 0:
            print(f"::error::{label} exited with status {return_code}")
        elif not changed:
            print(f"::error::{label} wrote no output")
        elif not expected_json:
            print(f"::error::{label} did not write its required JSON output")
        if passed:
            successful_outputs.update(changed)
        else:
            analysis_failed = True
        statuses.append({"label": label, "passed": passed, "outputs": sorted(changed)})

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        "".join(f"{path}\n" for path in sorted(successful_outputs)),
        encoding="utf-8",
    )

    successful_json = [
        path for path in successful_outputs
        if _analysis_json_kind(Path(path).name) is not None
    ]
    warnings, errors = check_output_files(
        [repo_root / path for path in successful_json]
    )
    for warning in warnings:
        print(f"::warning::{warning}")
    for error in errors:
        print(f"::error::{error}")
    if errors:
        analysis_failed = True

    return {
        "analysis_failed": analysis_failed,
        "statuses": statuses,
        "outputs": sorted(successful_outputs),
        "warnings": warnings,
        "errors": errors,
    }


def _analysis_json_kind(filename):
    if filename.startswith("NIFTY50_WEEKLY_ENHANCED_") and filename.endswith(".json"):
        return "enhanced"
    if filename.startswith("NIFTY50_WEEKLY_") and filename.endswith(".json"):
        return "standard"
    if filename.startswith("NIFTY50_INTEGRATED_WEEKLY_") and filename.endswith(".json"):
        return "integrated"
    return None


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--output-dir", type=Path, default=Path("nifty50_analysis"))
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args(argv)
    result = run_analyses(
        args.repo_root,
        args.output_dir,
        args.manifest,
        default_commands(),
    )
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as stream:
            stream.write(f"analysis_failed={'true' if result['analysis_failed'] else 'false'}\n")
    print(
        f"Analysis run status: {'FAILED' if result['analysis_failed'] else 'SUCCESS'}; "
        f"successful output files: {len(result['outputs'])}"
    )
    # Keep this step green so the workflow can commit successful outputs first.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
