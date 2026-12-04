# P4 — software and reproduction tools

Version 1.0.2 · 3 December 2026

This repository contains the analysis code for: **Strict zero-calibration cross-subject EEG motor-imagery decoding on OpenBMI**. The companion derived-data archive is a separate deposit and is required to run the cached-input/statistical reproduction. No raw EEG/EMG recordings are included.

## Reproduce

1. Install Python 3.12 and the pinned dependencies: `python -m pip install -r requirements.txt`.
2. Download and extract the companion **P4 derived-data** archive from its Zenodo record.
3. Run:

```bash
python reproduce_p4.py --data-dir /path/to/P4_derived_data_v1.0.2/Reproducibility --output-dir reproduction_output
python verify_release.py
```

The first command regenerates the outputs covered by the paper's stated reproducibility boundary. The second verifies this software release. Verify the data archive independently by running `python verify_data.py` in its extracted root.

## Scope

- **Software licence:** Apache-2.0 (`LICENSE`).
- **Derived-data licence:** see the separate data archive's `LICENSE` and `DATA_TERMS.md`.
- **No raw-data reproduction:** preprocessing from raw BDF/TSV recordings into the shipped derived artefacts is outside this package's one-command reproduction boundary.
- **Submission DOI:** to be added after the software and data records are deposited.

## Repository citation

See `CITATION.cff`. This is a companion analysis repository for one paper, not the broader SurgIntent programme repository.

## Figures

Regenerate the data-driven main figures and Supplementary Figure S2 with `python scripts/p4_make_figures.py --data-dir /path/to/P4_derived_data_v1.0.2/Reproducibility --output-dir figure_output`. This writes main Figures 2–7 and Supplementary Figure S2. Figure 1 and Supplementary Figure S1 are static workflow/reproducibility-boundary assets supplied with the submission package.
