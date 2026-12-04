# P4 data terms and provenance

The code and original repository documentation in this GitHub project are licensed under Apache-2.0 (see `LICENSE`). That license applies to the repository software; it does not relicense the upstream OpenBMI recordings or the separately deposited P4 derived-data archive.

## Companion derived-data archive

The P4 derived-data archive (v1.0.2; DOI: https://doi.org/10.5281/zenodo.24835790) contains canonical held-out trial predictions, participant-level metrics, and statistical outputs. It does not redistribute raw EEG recordings, intermediate feature caches, or fitted model weights. The archive is released under GPL-3.0-only.

## Upstream source

The analysis uses the OpenBMI NEMAR derivative `nm000338`, version `v1.0.5` (DOI: https://doi.org/10.82901/nemar.nm000338), whose current record lists GPL-3.0. The derived-data release retains GPL-family terms rather than applying the software repository's Apache-2.0 license to third-party-derived material.

NEMAR's [data-use policy](https://docs.nemar.org/policies/data-use/) states that the source dataset license governs sharing of the dataset and material derived from it. Users should consult the upstream record and its current terms before reusing or redistributing the source data or derivatives.

The public P4 reproduction boundary begins with retained trial-level predictions and supports statistical re-analysis; it does not reproduce the raw-recording-to-model pipeline. See `P4_REPRODUCIBILITY_SCOPE.md` in the companion data archive.
