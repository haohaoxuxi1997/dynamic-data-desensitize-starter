# Publication benchmark result set

This is the manuscript result set. It was collected from clean Git revision
`9b3d39883ff822e2714a3f2ec2cd2596808b2ef6` with no concurrent build, plotting,
network-transfer, or document-generation workload.

## Protocol

- H2 in-memory database, Spring Boot 3.5.3, Java 17.0.12
- Apache JMeter 5.6.3 on the same host as the system under test
- six matched endpoint variants
- 1, 8, 32, and 64 client threads
- 10 s per-variant warm-up and 15 s measurement
- five repetitions with case order randomized by seed `20260724`

## Verification

- 120/120 expected run files analyzed
- 24/24 variant × thread aggregate cells
- 20/20 planned paired-comparison cells
- zero request errors in every run
- `verification-report.json`: `PASS`
- the recorded server process stopped and TCP port 8080 was free after the run

The interrupted earlier run is not part of this folder or the manuscript.
It was retained separately as an ignored pilot because concurrent figure and
Git operations could have added uncontrolled same-host load.

## Files

- `environment.json`: revision, hashes, runtimes, hardware, and protocol
- `per-run-summary.csv`: one row per independent 15 s run
- `aggregate-summary.csv`: run-level means, SDs, and 95% Student t intervals
- `paired-comparisons.csv`: within-block percentage changes and intervals
- `raw-file-manifest.csv`: request-log hashes and sample counts
- `raw/*.jtl.gz`: compressed request-level JMeter records
- `verification-report.json`: deterministic completeness/error audit

All manuscript values are generated from these files; no plotted or tabulated
value is manually transcribed.
