# Dynamic Data Desensitize Starter

Research artifact for a context-aware, rule-driven response-masking architecture for
Spring web services. The artifact separates request context capture, role-to-policy
resolution, rule retrieval, rule execution, and response mutation so that each
component can be tested or disabled independently.

The repository does **not** claim production readiness or a fixed performance
number. Performance depends on hardware, runtime, database placement, workload,
and measurement protocol. Raw measurements produced by the supplied scripts are
the source of all manuscript results.

## Requirements

- JDK 17
- Apache JMeter 5.6.3
- Windows PowerShell 5.1 or PowerShell 7

The default profile uses an in-memory H2 database initialized from
`src/main/resources/schema.sql` and `data.sql`. This keeps the artifact
self-contained. `application-mysql.yml` provides an optional MySQL profile whose
credentials are read from environment variables.

## Build and functional tests

```powershell
.\mvnw.cmd clean test
.\mvnw.cmd spring-boot:run
```

Example:

```powershell
Invoke-RestMethod `
  -Headers @{"X-Role" = "analyst"} `
  -Uri http://127.0.0.1:8080/test/user/info
```

Every request receives a scoped `ThreadLocal` context. The servlet filter closes
that scope in a `finally`-equivalent try-with-resources block, including exceptional
request paths.

## Experimental variants

| Endpoint suffix | Rule source | Role mapping | QLExpress instruction cache |
|---|---|---|---|
| `plain` | none | none | none |
| `hardcoded` | Java branch | request context | none |
| `db-interpreted` | database per field | database per field | off |
| `db-instruction-cache` | database per field | database per field | on |
| `rule-cache` | memory | database per field | on |
| `full-cache` | memory | memory | on |

Each protected response contains three independently masked fields: phone number,
email address, and identity-card number.

## Reproduce the benchmark

The default protocol performs a 10-second warm-up for every variant, then five
30-second measurement repetitions at 1, 8, 32, and 64 client threads. Case order is
randomized within each thread-count/repetition block from a recorded seed. JMeter
runs in non-GUI mode.

```powershell
.\benchmarks\run-benchmarks.ps1 `
  -JMeterHome D:\apache-jmeter-5.6.3 `
  -ResultSet formal-h2

python .\benchmarks\summarize-results.py --result-set formal-h2
python .\benchmarks\verify-results.py --result-set formal-h2
```

Outputs:

- `benchmark-results/<result-set>/environment.json`: hardware and runtime metadata
- `benchmark-results/<result-set>/case-order.csv`: seeded execution order
- `benchmark-results/<result-set>/raw/*.jtl.gz`: compressed request-level measurements
- `benchmark-results/<result-set>/raw-file-manifest.csv`: file sizes, sample counts,
  and SHA-256 digests
- `benchmark-results/<result-set>/per-run-summary.csv`: one row per run
- `benchmark-results/<result-set>/aggregate-summary.csv`: mean, sample standard
  deviation, and 95% t interval across runs
- `benchmark-results/<result-set>/paired-comparisons.csv`: repetition-matched cache
  contrasts
- `benchmark-results/<result-set>/verification-report.json`: completeness and
  zero-error checks

The supplied protocol runs the load generator and server on the same host. This
reduces network variability but introduces resource competition, and that limitation
must be disclosed when reporting the results.

## Optional MySQL profile

```powershell
$env:DB_URL = "jdbc:mysql://127.0.0.1:3308/dynamic_desensitize"
$env:DB_USERNAME = "root"
$env:DB_PASSWORD = "change-me"
.\mvnw.cmd spring-boot:run "-Dspring-boot.run.profiles=mysql"
```

## Research-integrity notes

- Do not describe HTTP status success as evidence that sensitive values never leak.
- Do not infer zero overhead from equal rounded mean latency.
- Preserve the raw JTL files and analysis script with the submitted artifact.
- Report the exact Git revision, environment metadata, warm-up, duration, repetitions,
  percentiles, throughput, error rate, and known limitations.
