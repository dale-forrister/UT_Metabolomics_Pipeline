#!/usr/bin/env bash
# UT Metabolomics Pipeline launcher.
# Users edit workflow/config/config.yaml (project_name / metadata / outdir) and run:  ./run.sh
# No conda, no installs — this points at the shared venv in the group software folder.
# Pass extra snakemake args through, e.g.:  ./run.sh -n   (dry run)   ./run.sh --until mzmine
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNAKEMAKE=/stor/work/Sedio/software/ut_metabolomics_venv/bin/snakemake

exec "$SNAKEMAKE" \
  --snakefile  "$REPO/workflow/Snakefile" \
  --configfile "$REPO/workflow/config/config.yaml" \
  --workflow-profile "$REPO/workflow/profiles/pod" \
  "$@"
