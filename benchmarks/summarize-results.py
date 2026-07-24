from __future__ import annotations

import csv
import argparse
import gzip
import hashlib
import json
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--result-set", default="default")
arguments = parser.parse_args()
OUT = ROOT / "benchmark-results" / arguments.result_set
RAW = OUT / "raw"
NAME = re.compile(r"(?P<variant>.+)-t(?P<threads>\d+)-r(?P<repetition>\d+)\.jtl(?:\.gz)?")


def percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] * (upper - position) + ordered[upper] * (position - lower)


def ci95(values: list[float]) -> float:
    """Two-sided 95% t interval half-width for the supported replicate counts."""
    if len(values) < 2:
        return 0.0
    critical = {
        2: 12.706,
        3: 4.303,
        4: 3.182,
        5: 2.776,
        6: 2.571,
        7: 2.447,
        8: 2.365,
        9: 2.306,
        10: 2.262,
    }.get(len(values), 1.96)
    return critical * statistics.stdev(values) / math.sqrt(len(values))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


run_rows: list[dict[str, object]] = []
raw_manifest_rows: list[dict[str, object]] = []
for path in sorted(RAW.glob("*.jtl*")):
    match = NAME.fullmatch(path.name)
    if not match:
        continue
    elapsed: list[float] = []
    timestamps: list[int] = []
    successes = 0
    opener = gzip.open if path.suffix == ".gz" else path.open
    with opener(path, "rt", encoding="utf-8-sig", newline="") if path.suffix == ".gz" else opener("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            elapsed.append(float(row["elapsed"]))
            timestamps.append(int(row["timeStamp"]))
            successes += row["success"].lower() == "true"
    if not elapsed:
        continue
    end_timestamps = [timestamp + duration for timestamp, duration in zip(timestamps, elapsed)]
    span_seconds = max((max(end_timestamps) - min(timestamps)) / 1000, 0.001)
    run_rows.append(
        {
            **match.groupdict(),
            "threads": int(match["threads"]),
            "repetition": int(match["repetition"]),
            "samples": len(elapsed),
            "throughput_rps": len(elapsed) / span_seconds,
            "mean_ms": statistics.fmean(elapsed),
            "median_ms": statistics.median(elapsed),
            "p95_ms": percentile(elapsed, 0.95),
            "p99_ms": percentile(elapsed, 0.99),
            "error_rate": 1 - successes / len(elapsed),
        }
    )
    raw_manifest_rows.append(
        {
            "file": path.name,
            "compressed_bytes": path.stat().st_size,
            "sha256": sha256(path),
            "samples": len(elapsed),
        }
    )

if not run_rows:
    raise SystemExit(f"No benchmark JTL files found in {RAW}")

with (OUT / "per-run-summary.csv").open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(run_rows[0]))
    writer.writeheader()
    writer.writerows(run_rows)

with (OUT / "raw-file-manifest.csv").open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(raw_manifest_rows[0]))
    writer.writeheader()
    writer.writerows(raw_manifest_rows)

groups: dict[tuple[str, int], list[dict[str, object]]] = defaultdict(list)
for row in run_rows:
    groups[(str(row["variant"]), int(row["threads"]))].append(row)

aggregate_rows: list[dict[str, object]] = []
for (variant, threads), rows in sorted(groups.items()):
    item: dict[str, object] = {
        "variant": variant,
        "threads": threads,
        "runs": len(rows),
    }
    for metric in ("throughput_rps", "mean_ms", "median_ms", "p95_ms", "p99_ms", "error_rate"):
        values = [float(row[metric]) for row in rows]
        item[f"{metric}_mean"] = statistics.fmean(values)
        item[f"{metric}_sd"] = statistics.stdev(values) if len(values) > 1 else 0.0
        item[f"{metric}_ci95"] = ci95(values)
    aggregate_rows.append(item)

with (OUT / "aggregate-summary.csv").open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(aggregate_rows[0]))
    writer.writeheader()
    writer.writerows(aggregate_rows)

by_case = {
    (str(row["variant"]), int(row["threads"]), int(row["repetition"])): row
    for row in run_rows
}
comparisons = [
    ("full-cache", "plain", "full versus plain"),
    ("full-cache", "hardcoded", "full versus hard-coded"),
    ("db-instruction-cache", "db-interpreted", "instruction-cache contribution"),
    ("rule-cache", "db-instruction-cache", "rule-cache contribution"),
    ("full-cache", "rule-cache", "role-cache contribution"),
]
comparison_rows: list[dict[str, object]] = []
for candidate, reference, label in comparisons:
    for threads in sorted({int(row["threads"]) for row in run_rows}):
        throughput_changes: list[float] = []
        latency_changes: list[float] = []
        p95_changes: list[float] = []
        for repetition in sorted({int(row["repetition"]) for row in run_rows}):
            candidate_row = by_case.get((candidate, threads, repetition))
            reference_row = by_case.get((reference, threads, repetition))
            if candidate_row is None or reference_row is None:
                continue
            throughput_changes.append(
                (float(candidate_row["throughput_rps"]) / float(reference_row["throughput_rps"]) - 1) * 100
            )
            latency_changes.append(
                (float(candidate_row["mean_ms"]) / float(reference_row["mean_ms"]) - 1) * 100
            )
            p95_reference = float(reference_row["p95_ms"])
            if p95_reference > 0:
                p95_changes.append(
                    (float(candidate_row["p95_ms"]) / p95_reference - 1) * 100
                )
        if not throughput_changes:
            continue
        comparison_rows.append(
            {
                "comparison": label,
                "candidate": candidate,
                "reference": reference,
                "threads": threads,
                "paired_runs": len(throughput_changes),
                "throughput_change_pct_mean": statistics.fmean(throughput_changes),
                "throughput_change_pct_sd": statistics.stdev(throughput_changes) if len(throughput_changes) > 1 else 0.0,
                "throughput_change_pct_ci95": ci95(throughput_changes),
                "mean_latency_change_pct_mean": statistics.fmean(latency_changes),
                "mean_latency_change_pct_sd": statistics.stdev(latency_changes) if len(latency_changes) > 1 else 0.0,
                "mean_latency_change_pct_ci95": ci95(latency_changes),
                "p95_latency_change_pct_mean": statistics.fmean(p95_changes) if p95_changes else "",
                "p95_latency_change_pct_sd": statistics.stdev(p95_changes) if len(p95_changes) > 1 else 0.0,
                "p95_latency_change_pct_ci95": ci95(p95_changes) if p95_changes else "",
            }
        )

with (OUT / "paired-comparisons.csv").open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(comparison_rows[0]))
    writer.writeheader()
    writer.writerows(comparison_rows)

manifest = {
    "rawFiles": len(list(RAW.glob("*.jtl*"))),
    "analyzedRuns": len(run_rows),
    "aggregateCells": len(aggregate_rows),
    "pairedComparisonCells": len(comparison_rows),
}
(OUT / "analysis-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest))
