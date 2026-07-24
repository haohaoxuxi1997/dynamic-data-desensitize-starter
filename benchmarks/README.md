# Benchmark protocol

The benchmark compares six endpoints with identical response payloads. It is a
closed, same-host HTTP workload intended for relative comparison, not a
production capacity forecast.

## Paper protocol

```powershell
.\benchmarks\run-benchmarks.ps1 `
  -JMeterHome D:\apache-jmeter-5.6.3 `
  -Threads 1,8,32,64 `
  -WarmupSeconds 10 `
  -DurationSeconds 15 `
  -Repetitions 5 `
  -RandomSeed 20260724 `
  -ResultSet formal-h2-final

python .\benchmarks\summarize-results.py --result-set formal-h2-final
python .\benchmarks\verify-results.py --result-set formal-h2-final
```

The runner records the seed and exact case order. Each JTL is compressed
immediately after its run. The summarizer hashes every compressed file and
reports run-level results, aggregate intervals, and paired contrasts. The
verifier fails if any variant/thread/repetition cell is missing, if replicate
counts differ, or if any request error rate is non-zero.

## Interpretation boundary

- Requests within one JTL are observations; the five run-level repetitions are
  the experimental replicates.
- Throughput is sample count divided by the observed request span.
- The 95% interval is a two-sided Student t interval over five run-level values.
- The load generator and service share a host, so CPU and scheduler contention
  affect both.
- H2 is used to make the primary experiment self-contained. It does not model
  remote-database latency.
- The JMeter thread group is closed and can exhibit coordinated omission.

These limitations must accompany any reported result.
