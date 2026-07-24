# Figure contract

## Core conclusion

The middleware bounds caller context to one request and exposes policy lookup,
rule lookup, and instruction reuse as independently measurable components of
response-boundary masking.

## Figure archetype

Schematic-led method figure followed by two quantitative figures.

## Target journal/output

*Journal of Software: Evolution and Process*. Primary editable SVG; secondary
PDF and 600 dpi TIFF. Figures must remain interpretable in greyscale and use no
more than four manuscript figures.

## Backend

Python only: matplotlib/seaborn.

## Final size

- Figure 1: 183 mm × approximately 92 mm.
- Figures 2–3: 183 mm × approximately 85–95 mm.
- Target body/tick text: 7 pt; minimum dense explanatory annotation: 5.9 pt.

## Panel map

- Figure 1a: authenticated role enters a scoped request filter, business method
  returns a typed object, and the aspect masks declared fields before
  serialization.
- Figure 1b: worker-thread lifecycle explicitly returns from role state to an
  empty `ThreadLocal` after normal or exceptional execution.
- Figure 1c: instruction, rule, and role caches map to the four dynamic
  benchmark variants.
- Figure 2a: throughput versus client threads, with five-run 95% t intervals.
- Figure 2b: p95 latency versus client threads, with five-run 95% t intervals.
- Figure 3: paired percentage throughput changes for instruction, rule, and role
  cache contrasts; the zero line indicates no change.

## Evidence hierarchy

- Hero evidence: full-cache performance relative to per-field database lookup.
- Validation evidence: exact role/field outputs, worker reuse, exception
  cleanup, concurrent role isolation, and reload publication tests.
- Controls/robustness: plain and hard-coded endpoints, four client counts, five
  randomized repetitions, complete request logs, zero-error verification.

## Statistics needed

Run-level mean, sample standard deviation, two-sided 95% Student t interval,
paired percentage change within thread-count/repetition blocks, and explicit
run count \(n=5\).

## Source data needed

`aggregate-summary.csv`, `paired-comparisons.csv`, `per-run-summary.csv`,
`verification-report.json`, and the functional-test report from the final Git
revision.

## Image-integrity notes

All graphics are code-generated vectors. No selective image adjustment,
manual movement of data marks, or manually transcribed values is permitted.
Every figure script reads the retained CSV outputs.

## Reviewer risk

The service and generator share one host; H2 is embedded; the workload is
closed; JMeter timestamps have millisecond granularity; and five runs limit
interval precision. Captions and discussion must state these boundaries.
