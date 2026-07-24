# Reproducible manuscript figures

The manuscript uses Python only. The validated development environment was
CPython 3.12.13 on Windows with the pinned packages in `requirements.txt`.

## Render

```powershell
python plot_architecture.py
python plot_graphical_abstract.py
python plot_performance.py `
  --result-dir D:\dynamic-data-desensitize-starter\benchmark-results\formal-h2-publication-clean
```

`plot_performance.py` stops if the final aggregate and paired-comparison CSV
files do not exist. It never generates substitute or simulated values.

## Submission files

- Prefer SVG or PDF when the portal accepts editable vector figures.
- The `*_600dpi.tiff` files are RGB, LZW-compressed journal-upload versions.
- PNG files are visual-QA previews and may be embedded in the initial
  free-format manuscript.
- Files containing `rgba-raw` are intermediate Matplotlib exports and are not
  part of the submission package.

See `figure_contract.md` for the evidence logic and `qa_notes.md` for
statistical definitions and validation status.
