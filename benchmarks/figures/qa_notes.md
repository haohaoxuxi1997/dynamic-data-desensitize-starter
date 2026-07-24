# Figure QA notes

## Figure 1 — architecture and ablation

- Core claim: caller context is bounded to one request, while instruction,
  rule, and role lookups remain independently measurable.
- Source: `plot_architecture.py`; no quantitative or simulated data.
- Final size: 183 × 92 mm.
- Exports: editable-text SVG and PDF, 600 dpi TIFF, and 300 dpi PNG preview.
- Font: Arial-compatible sans serif; smallest explicit text is 5.9 pt.
- Colour: blue, teal, gold, and grey with direct labels and border differences;
  no red–green-only encoding.
- Integrity: all marks and labels are code generated; no post-render movement
  or selective image adjustment.
- Automated preflight: 14 pass, 0 warning, 0 failure under strict mode.
- Visual inspection: completed at native PNG size; borders, arrows, labels,
  panel letters, and table cells are visible without overlap or clipping.

## Figures 2–3 — performance and cache contributions

- Quantitative source: verified publication-clean `aggregate-summary.csv` and
  `paired-comparisons.csv`; no manual transcription or simulated values.
- Replicate definition: one 15 s HTTP measurement run.
- Repetitions: five randomized runs for each variant × thread-count cell.
- Centre: arithmetic mean across run-level estimates.
- Interval: two-sided 95% Student t interval with four degrees of freedom.
- Figure 2: run-level throughput and within-run p95 latency, aggregated across
  five runs.
- Figure 3: paired percentage throughput change within matching repetition and
  thread-count blocks.
- Baselines: Figure 2 includes plain and hard-coded endpoints; Figure 3 uses
  DBI→DBIC, DBIC→RC, and RC→FC cache contrasts.
- Figure 3 separates the dominant instruction-cache effect (panel a) from the
  smaller rule- and role-cache effects (panel b) so that all intervals remain
  legible without a misleading broken axis.
- Integrity: the verified result set contains 120/120 planned runs, 24
  aggregate cells, 20 paired-comparison cells, and zero HTTP errors.
- Automated preflight: 14 pass, 0 warning, 0 failure under strict mode.
- Visual inspection: completed at native PNG size after rendering the verified
  publication-clean result set; legends, axes, intervals, panel letters, and
  annotations are visible without overlap or clipping.

## Graphical table-of-contents figure

- Source: `plot_graphical_abstract.py`; schematic only, with no quantitative or
  simulated marks.
- Final size: 183 × 65 mm.
- Exports: editable SVG/PDF, RGB LZW-compressed 600 dpi TIFF, and 300 dpi PNG.
- Automated preflight: 14 pass, 0 warning, 0 failure under strict mode.
- Visual inspection: completed at native PNG size; the request path, three
  cacheable layers, cleanup path, and evidence strip remain legible.
