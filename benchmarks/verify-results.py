from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = {
    "plain",
    "hardcoded",
    "db-interpreted",
    "db-instruction-cache",
    "rule-cache",
    "full-cache",
}
COMPARISONS = 5

parser = argparse.ArgumentParser()
parser.add_argument("--result-set", required=True)
arguments = parser.parse_args()
out = ROOT / "benchmark-results" / arguments.result_set

environment = json.loads((out / "environment.json").read_text(encoding="utf-8-sig"))
threads = {int(value) for value in environment["threads"]}
repetitions = int(environment["repetitions"])
expected_runs = len(VARIANTS) * len(threads) * repetitions


def read_csv(name: str) -> list[dict[str, str]]:
    with (out / name).open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


per_run = read_csv("per-run-summary.csv")
aggregate = read_csv("aggregate-summary.csv")
paired = read_csv("paired-comparisons.csv")
raw_manifest = read_csv("raw-file-manifest.csv")

failures: list[str] = []
if len(per_run) != expected_runs:
    failures.append(f"per-run rows: expected {expected_runs}, found {len(per_run)}")
if len(raw_manifest) != expected_runs:
    failures.append(
        f"raw manifest rows: expected {expected_runs}, found {len(raw_manifest)}"
    )
if len(aggregate) != len(VARIANTS) * len(threads):
    failures.append(
        f"aggregate rows: expected {len(VARIANTS) * len(threads)}, "
        f"found {len(aggregate)}"
    )
if len(paired) != COMPARISONS * len(threads):
    failures.append(
        f"paired rows: expected {COMPARISONS * len(threads)}, found {len(paired)}"
    )

observed_cases = {
    (row["variant"], int(row["threads"]), int(row["repetition"]))
    for row in per_run
}
expected_cases = {
    (variant, thread_count, repetition)
    for variant in VARIANTS
    for thread_count in threads
    for repetition in range(1, repetitions + 1)
}
missing = expected_cases - observed_cases
unexpected = observed_cases - expected_cases
if missing:
    failures.append(f"missing run cases: {sorted(missing)}")
if unexpected:
    failures.append(f"unexpected run cases: {sorted(unexpected)}")

nonzero_errors = [
    (row["variant"], row["threads"], row["repetition"], row["error_rate"])
    for row in per_run
    if float(row["error_rate"]) != 0.0
]
if nonzero_errors:
    failures.append(f"non-zero error rates: {nonzero_errors}")

wrong_replicates = [
    (row["variant"], row["threads"], row["runs"])
    for row in aggregate
    if int(row["runs"]) != repetitions
]
if wrong_replicates:
    failures.append(f"aggregate replicate mismatch: {wrong_replicates}")

report = {
    "resultSet": arguments.result_set,
    "expectedRuns": expected_runs,
    "verifiedRuns": len(per_run),
    "aggregateCells": len(aggregate),
    "pairedComparisonCells": len(paired),
    "allErrorRatesZero": not nonzero_errors,
    "status": "PASS" if not failures else "FAIL",
    "failures": failures,
}
(out / "verification-report.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print(json.dumps(report, indent=2))
if failures:
    raise SystemExit(1)
