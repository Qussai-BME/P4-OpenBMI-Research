<div align="center">

# P4 — Strict Zero-Calibration EEG Motor-Imagery Decoding on OpenBMI

**A protocol-transparent, participant-held-out evaluation of five fixed EEG decoders**

[![License: Apache-2.0](https://img.shields.io/badge/Code%20License-Apache--2.0-blue.svg)](LICENSE)

[![Architecture diagram](https://gitdiagram.com/diagram-badge.svg)](https://gitdiagram.com/qussai-bme/p4-openbmi-research?utm_source=readme&utm_medium=badge)

</div>

## Part of the Human Motor Intelligence (HMI) Research Programme

This research repository is part of the **Human Motor Intelligence (HMI)** programme, a coordinated research initiative focused on **Cross-Subject Biosignal Decoding, Generalization, and Reliable Intent-to-Action Systems**.

HMI brings together six independent research studies (P1–P6), organized into three complementary research tracks:

| Research Track | Focus | Studies |
|---|---|---|
| **Track I — sEMG-Based Motor Decoding** | Surface electromyography (sEMG), motor representation, and cross-subject decoding | P1–P3 |
| **Track II — EEG and Multimodal Biosignal Decoding** | EEG-based decoding, multimodal biosignal analysis, and generalization across subjects | P4–P5 |
| **Track III — Reliable Intent-to-Action Systems** | Reliability-oriented approaches connecting decoded intent with dependable action-level systems | P6 |

### Programme Resources

- **Programme Repository:** [Human Motor Intelligence — HMI](https://github.com/Qussai-BME/Human-Motor-Intelligence-Programme-)
- **Programme DOI:** [10.5281/zenodo.24850757](https://doi.org/10.5281/zenodo.24850757)
- **Programme Scope:** Cross-subject biosignal decoding, generalization, research reproducibility, and reliable intent-to-action systems.

### Research Structure and Independence

HMI provides a unified programme-level structure for research organization, study indexing, evidence governance, and cross-study scientific context. However, **P1–P6 remain independent research studies**, each retaining its own repository, methodology, datasets and data provenance, experimental protocols, implementation, results, publications, and study-specific persistent identifiers.

Programme membership does not imply shared datasets, merged implementations, identical experimental protocols, or interchangeable results. Each study's scientific claims and reproducibility boundaries are defined by its own documented evidence.

For the programme-wide research structure, study registry, and documentation, visit the [official HMI repository](https://github.com/Qussai-BME/Human-Motor-Intelligence-Programme-).

P4 evaluates how five deliberately fixed electroencephalography (EEG) motor-imagery decoders generalize to a participant who contributes **no calibration or model-development information**. The study uses the public OpenBMI dataset distributed through NEMAR and applies strict leave-one-subject-out (LOSO) validation, participant-level statistical inference, multiplicity correction, effect-size estimation, sensitivity analysis, and a reproducible statistical re-analysis from the released trial-level predictions.

The central question is not which architecture wins a benchmark. It is how much performance can be expected from a fixed decoder when the entire test participant is held out—and how strongly the answer depends on the evaluation metric and the individual.

> **Reproducibility boundary:** this public release reproduces the participant-level metrics and statistical analysis from 54,000 retained held-out predictions. It does **not** rerun raw-EEG preprocessing, feature extraction, or model fitting.

## Release records

| Record | Version | Persistent identifier |
|---|---:|---|
| Analysis software and reproduction tools | `v1.0.2` | [10.5281/zenodo.24834663](https://doi.org/10.5281/zenodo.24834663) |
| Canonical derived predictions and statistical results | `v1.0.2` | [10.5281/zenodo.24835790](https://doi.org/10.5281/zenodo.24835790) |
| Upstream OpenBMI NEMAR derivative | `v1.0.5` | [10.82901/nemar.nm000338](https://doi.org/10.82901/nemar.nm000338) |

The software and derived-data records are separate deposits. The software DOI identifies the code release; the derived-data DOI identifies the prediction and statistical archive. The NEMAR DOI identifies the upstream dataset derivative and is not a P4 release DOI.

## Study at a glance

| Component | P4 design |
|---|---|
| Signal modality | EEG only |
| Source | OpenBMI, NEMAR derivative `nm000338`, version `v1.0.5` |
| Participants | 54 |
| Task | Binary left-hand versus right-hand motor imagery |
| Evaluation | 54-fold leave-one-subject-out (LOSO) |
| Test data per fold | 200 trials per held-out participant (100 per class) |
| Total retained predictions | 54,000 (54 participants × 5 models × 200 trials) |
| Primary endpoint | Macro-F1 |
| Secondary endpoints | Balanced accuracy and accuracy |
| Main inference unit | Participant |

## What the study evaluates

Five fixed decoding pipelines are compared:

1. **Linear logistic regression** using six-block time-summary features (`eeg-linear-v1`).
2. **Shrinkage LDA** using time-summary features (`eeg-lda-v1`).
3. **Spectral logistic regression** using three-band spectral features (`eeg-spectral-v1`).
4. **Linear support-vector classifier** using spectral features (`eeg-linear-svm-v1`).
5. **Compact 1D CNN–TCN** in the EEGNet lineage (`eeg-lightweight-cnn-tcn-v1`).

The model set is fixed for the evaluation. The study does not use target-subject calibration, target-side feature selection, target-driven model selection, or target-subject data for fitting any transformation.

## Dataset and signal-processing protocol

The analysis uses the NEMAR-native OpenBMI derivative `nm000338` (`v1.0.5`). For each of the 54 participants, the locked analysis uses the session-1 `acq-train_run-1` and `acq-test_run-4` BDF recordings and their event tables.

The reported preparation pipeline is:

- retain 62 named EEG channels after excluding channels named `EMG1`–`EMG4`;
- apply a fourth-order 8–30 Hz band-pass filter;
- epoch each labelled event from 0.5 to 3.5 seconds after event onset;
- decimate from 1,000 Hz to 125 Hz;
- retain 200 trials per participant, balanced between left-hand and right-hand imagery.

Within each LOSO fold, every fitted transformation and model is estimated using the 53 training participants only. The held-out participant is excluded from scaling, feature selection, calibration, adaptation, and model fitting.

## Main findings

The results are metric-dependent and show substantial between-participant variation.

### Primary endpoint — Macro-F1

| Model | Mean macro-F1 |
|---|---:|
| Linear logistic regression | 0.5968 |
| Shrinkage LDA | 0.5980 |
| Linear SVM | 0.6122 |
| Spectral logistic regression | 0.6136 |
| Compact CNN–TCN | 0.6363 |

The Friedman omnibus test was significant (`χ²(4) = 13.48`, `p = 0.0091`), but **no pairwise macro-F1 comparison remained significant after Holm correction**. The study therefore does not claim a confirmed model ranking on its primary endpoint.

### Secondary endpoint — Balanced accuracy

Mean balanced accuracy ranged from **0.6079 to 0.6666**. The compact CNN–TCN exceeded each of the other four models after Holm correction on this secondary endpoint. This is a secondary result and should not be substituted for the primary macro-F1 conclusion.

### Participant variability and chance-referenced interpretation

A descriptive two-way decomposition attributed **83.5%** of macro-F1 variance to participants and **1.3%** to model condition. All five model means exceeded 0.5 balanced accuracy, while 16–25 participants (depending on model) did not meet the post hoc one-sided binomial accuracy screen of at least 113 correct trials out of 200. This screen is descriptive: it is not a diagnosis of BCI illiteracy and does not establish that an individual cannot use a BCI.

The findings characterize these five fixed pipelines on this cohort, task, and offline protocol. They do not establish a universal model ranking or clinical readiness.

## Reproducibility

### What is included

The companion derived-data archive contains:

- canonical trial-level predictions for all 54 participants and five fixed models (54,000 rows);
- participant-level metric tables;
- final statistical results in CSV and JSON formats;
- chance-reference counts;
- a reproducibility-scope record, file index, and SHA-256 manifest.

### What can be reproduced

Starting from the released predictions, the software re-derives the 270 participant-by-model metric values and reruns the inferential chain covered by the release, including Friedman tests, ten paired Wilcoxon contrasts per metric, Holm-adjusted p-values, bootstrap confidence intervals, effect sizes, sensitivity calculations, and chance-referenced counts. The archived results are compared against the regenerated values.

### What is outside the release boundary

The public release does not include raw BDF recordings, intermediate feature caches, fitted model weights, or the complete raw-to-prediction execution environment. Consequently, it does not rerun raw-data preprocessing, feature extraction, or model fitting. The retained trial-level predictions are the input to the public statistical re-analysis.

This distinction is intentional: **statistical re-analysis from retained predictions is not the same as end-to-end reproduction from raw EEG.**

## Quick start

### 1. Environment

The release was tested with Python 3.12. Install the pinned dependencies:

```bash
python -m pip install -r requirements.txt
```

### 2. Download the companion derived-data archive

Download [P4 derived data v1.0.2](https://doi.org/10.5281/zenodo.24835790) and extract it. The expected data directory is the archive's `Reproducibility/` folder.

### 3. Re-run the statistical analysis

From the root of this software repository:

```bash
python reproduce_p4.py \
  --data-dir /path/to/P4_derived_data_v1.0.2/Reproducibility \
  --output-dir reproduction_output
```

The script writes `P4_REPRODUCTION_REPORT.json` and returns a non-zero exit status if a check fails.

### 4. Verify the software release

```bash
python verify_release.py
```

To verify the derived-data archive itself, run `python verify_data.py` from the extracted data-archive root.

## Regenerate figures

The data-driven figures can be regenerated from the derived-data archive:

```bash
python scripts/p4_make_figures.py \
  --data-dir /path/to/P4_derived_data_v1.0.2/Reproducibility \
  --output-dir figure_output
```

This generates main Figures 2–7 and Supplementary Figure S2. Figure 1 and Supplementary Figure S1 are static workflow and reproducibility-boundary assets supplied with the submission package.

## Repository map

```text
.
├── reproduce_p4.py                 # Statistical re-analysis from retained predictions
├── scripts/
│   ├── p4_chance_reference.py       # Chance-referenced participant summaries
│   └── p4_make_figures.py           # Regenerate data-driven figures
├── requirements.txt                # Pinned Python dependencies
├── verify_release.py               # Verify the software release files
├── SHA256SUMS.csv                  # Software-file integrity manifest
├── CITATION.cff                    # Machine-readable software citation
├── LICENSE                         # Apache-2.0 (repository code)
└── DATA_TERMS.md                   # Separate derived-data terms
```

## Citation and provenance

Please cite the software and data records separately when using both components:

- **P4 software:** [https://doi.org/10.5281/zenodo.24834663](https://doi.org/10.5281/zenodo.24834663)
- **P4 derived data:** [https://doi.org/10.5281/zenodo.24835790](https://doi.org/10.5281/zenodo.24835790)
- **Upstream NEMAR dataset derivative:** [https://doi.org/10.82901/nemar.nm000338](https://doi.org/10.82901/nemar.nm000338)
- **OpenBMI source publication:** Lee et al., *Scientific Data* (2019), [https://doi.org/10.1038/s41597-019-0104-8](https://doi.org/10.1038/s41597-019-0104-8)

The current NEMAR record identifies the upstream derivative as `nm000338`, version `v1.0.5`, with a `GPL-3.0` license. See the [NEMAR data-use policy](https://docs.nemar.org/policies/data-use/) for the conditions governing reuse and sharing of source and derived data.

## Licensing

- **This GitHub repository (original source code and repository documentation): Apache-2.0.** See [`LICENSE`](LICENSE).
- **P4 derived-data archive:** GPL-3.0-only, as declared for the companion data deposit to follow the upstream OpenBMI/NEMAR source record's GPL-3.0 terms.
- **Upstream dataset:** governed by its own NEMAR record and license. No raw EEG recordings are redistributed by this repository or the companion derived-data archive.

The Apache-2.0 license in this repository does not replace, broaden, or relicense the terms of the upstream dataset or the companion derived-data archive.

## Scope and limitations

P4 is an offline methodological evaluation of five fixed binary EEG motor-imagery decoders under strict participant-held-out validation. It is not a clinical validation study, a real-time BCI deployment, a diagnosis of BCI illiteracy, or evidence that one model is universally superior. Interpret the results within the specified OpenBMI derivative, cohort, preprocessing, task, model set, and endpoints.

## Maintainer

**Qussai Adlbi**  
ORCID: [0009-0000-7667-1992](https://orcid.org/0009-0000-7667-1992)
