#!/usr/bin/env bash
set -euo pipefail
if [[ $# -lt 1 ]]; then echo "Usage: ./run_reproduction.sh PATH_TO_EXTRACTED_DATA/Reproducibility" >&2; exit 2; fi
python3 reproduce_p4.py --data-dir "$1" --output-dir "reproduction_output"
