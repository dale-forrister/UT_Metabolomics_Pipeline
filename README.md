# UT Metabolomics Pipeline

**Author: [Dale Forrister](https://dale-forrister.github.io/)** · [website](https://dale-forrister.github.io/) · [GitHub](https://github.com/dale-forrister) —  Stengl-Wyer postdoctoral scholar, Integrative Biology, UT Austin 

This repository is how the **[Sedio Lab](https://briansedio.weebly.com/)**
(UT Austin) processes untargeted LC-MS/MS metabolomics data. You start with a sheet listing your
samples; the pipeline converts the raw instrument files, detects and groups features across all
samples, builds molecular networks, and annotates the features with **SIRIUS** (and, optionally,
**DreaMS** spectral embeddings).

The whole post-conversion pipeline runs from **one metadata sheet and a config file** with a single command — see [Run your own data](#run-your-own-data). It is used to process metabolomics datasets in the Sedio Lab and, more generally, at UT Austin's Biological Mass Spectrometry Facility.   

Most steps run on the UT Biomedical Research Computing Facility (BRCF) Rental Pod, and a Sedio-group account is required. See the BRCF user wiki and [Getting Started](docs/getting_started.md) to learn how to connect and set up your environment.

### This pipeline is Built on two UT Austin core facilities

- **[Biological Mass Spectrometry Facility](https://research.utexas.edu/cbrs/facilities/)**
  (UT CBRS; RRID:SCR_021728) — samples are run here on a high-resolution **Thermo Orbitrap**
  UPLC-MS/MS. The pipeline is **optimized for Orbitrap data**: high-resolution centroided spectra,
  and SIRIUS runs with its `orbitrap` instrument profile.
- **[Biomedical Research Computing Facility (BRCF)](https://research.utexas.edu/cbrs/facilities/brcf)**
  — all processing runs on its shared "POD" cluster
  ([users wiki](https://cloud.wikis.utexas.edu/wiki/spaces/RCTFusers)).

## Overview of Pipeline

![UT Metabolomics Pipeline overview](docs/UT_pipeline_overview.png)


## Pipeline Processing steps

The numbered steps match the diagram above.

| # | Step | Tool (version) | Output | Learn more |
|---|---|---|---|---|
| **1** | Submit sample & build the metadata sheet | UT Biological Mass Spec Facility (Thermo Orbitrap) · `check_metadata.py` | validated sample sheet | [Sample sheet](#what-you-provide-the-sample-sheet) |
| **2** | Convert RAW → mzML | MS_Autoconverter (nightly) or manual CSV · MSConvert / ProteoWizard | MS-only `.mzML` | [ms_auto_converter repo ↗](https://github.com/dale-forrister/ms_auto_converter) |
| **3** | Feature processing | MZmine 4.10.90 (+ Sedio-Lab mzbatch template) | quant table, molecular networks, GNPS & SIRIUS exports | [Batch templates](resources/mzbatch/README.md) |
| **4** | Structural annotation | SIRIUS 6.5.4 (CSI:FingerID, CANOPUS) | formulas, structures, fingerprints, compound classes | [Run your own data](#run-your-own-data) |
| **5** | Ecometabolomic analysis | eCOMET (R package) | diversity & enrichment statistics, plots | [eCOMET package ↗](https://github.com/phytoecia/eCOMET) |

Also in the pipeline: **MS2Deepscore / DreaMS** molecular networking (optional; can run
GPU-accelerated for large datasets — the "AMD Pod" in the diagram), **SIRIUS at scale** (chunked,
resumable; run automatically by the workflow), and **GNPS / FBMN** export. Built with
**rclone**, **Python 3** + pandas — all pre-installed on POD, nothing to install.

## What you provide: the sample sheet

A `.tsv` or `.csv` with **one row per injection**. Required columns (checked by `check_metadata.py`):

| Column | Required? | Meaning |
|---|---|---|
| `Sample_Type` | **yes** | one of `Sample` / `Blank` / `Standard` (≥ 1 `Blank` is needed for blank subtraction) |
| `Full_path` | **yes** | absolute path to the converted `.mzML` for that injection |
| anything else | optional | species, treatment, traits… — carried through into the results |

(If your files aren't listed by full path, `check_metadata.py --resolve-dir <dir>` can locate them by
filename instead.)

## The main pieces

- **MSConvert / ms_auto_converter** — a cron job
  ([ms_auto_converter](https://github.com/dale-forrister/ms_auto_converter)) converts new instrument
  files automatically each night and syncs them to Box. When you need to convert your own data, or
  the auto-converter is down, run it manually from a CSV. Both paths, and the three conversion
  presets, are documented in [`ms_auto_converter`](https://github.com/dale-forrister/ms_auto_converter).
- **MZmine batch updater** (`update_mzmine_batch.py`) — you don't hand-edit MZmine batch files. The
  updater takes your metadata sheet and fills the sample list, blank-subtraction groups, and output
  names into a **batch template**, producing a run-ready `.mzbatch`.
- **Default batch template** (`resources/mzbatch/`) — versioned MZmine templates whose parameters
  were **validated against standard cocktails** for the lab's Orbitrap positive-mode UPLC-MS method
  ([validation repo](https://github.com/dale-forrister/UT_Metabolomics_Pipeline_Batch_Validation)).
  `UT_orbitrap_pos_normal_v1.mzbatch` is the default; use `UT_orbitrap_pos_large_v1.mzbatch` for very
  large projects (it drops the memory-heavy networking steps). Details in
  [`resources/mzbatch/README.md`](resources/mzbatch/README.md). Point the updater at an
  **alternate template** (`--mzbatch <your_template>`) for a different method.
- **MS2Deepscore & DreaMS networking** — these run **inside the MZmine batch** as molecular-networking
  steps for normal-sized projects. For very large projects they can be computed **separately on a
  GPU** (they are the memory-heaviest steps) and merged back in.
- **SIRIUS at scale** (`code/sirius_batch_processing/`) — splits the SIRIUS MGF into chunks and runs
  them resumably, for projects too large to do in one pass.

## Run your own data

The whole post-conversion pipeline is driven by **one metadata sheet and one config file**. You
don't run MZmine or SIRIUS by hand — a Snakemake workflow (`workflow/`, launched by `run.sh`) does
every step in order, resuming on failure and scheduling the memory-heavy steps one at a time.

**Before you start:** a POD account with Sedio-group access
([Getting Started](docs/getting_started.md)); your raw files already converted to `.mzML` (the
nightly [ms_auto_converter](https://github.com/dale-forrister/ms_auto_converter) does this, or
convert manually); and a one-time SIRIUS login on the node (the run checks it for you):

```bash
conda activate /stor/work/Sedio/conda_envs/sirius622
sirius login -u <you>@utexas.edu -p
```

**1. Write your sample sheet** — a `.tsv`/`.csv`, one row per injection, with at least `Sample_Type`
and `Full_path` (see [What you provide](#what-you-provide-the-sample-sheet)).

**2. Point the config at it** — edit the per-run block at the top of
[`workflow/config/config.yaml`](workflow/config/config.yaml):

```yaml
project_name: MyProject
metadata:     /stor/work/Sedio/user_directories/<EID>/MyProject/metadata/samples.tsv
outdir:       /stor/work/Sedio/user_directories/<EID>/MyProject
path_col:     Full_path      # the column holding each .mzML path
run_sirius:   true           # false = stop after MZmine (feature table + sirius.mgf)
```

The batch template and spectral library are lab defaults — the validated
[`UT_orbitrap_pos_normal_v1.mzbatch`](resources/mzbatch/README.md) (use
`UT_orbitrap_pos_large_v1.mzbatch` for very large projects). Everything below `tools:` in the
config is pinned once by the lab and rarely changes.

**3. Run it:**

```bash
bash run.sh -n      # dry run: shows the plan, validates the sheet, checks tools + SIRIUS login
bash run.sh         # go
```

`run.sh` builds the MZmine batch from your sheet, runs MZmine, splits the SIRIUS MGF, runs SIRIUS
resumably, and merges the fingerprints — writing everything under your `outdir` (`mzmine_out/`,
`sirius_out/`, `logs/`). If a step fails, fix it and re-run `bash run.sh`: finished steps are
skipped. MZmine and SIRIUS are scheduled **one at a time** so concurrent `-Xmx48G` jobs never
exhaust the shared node.

> To see the exact commands without running them, `bash run.sh -n -p`. The underlying step scripts
> live in [`code/`](code/) and are called by the workflow's rules.

## Changing settings or the batch template

Two kinds of change, two places to make them.

**Run-level knobs — edit `workflow/config/config.yaml`.** Most per-project choices are already config
fields, no code required: `run_sirius` (stop after MZmine), the spectral `library`, `heap`/`cores`,
`max_features` (SIRIUS chunk size), `limits.max_files` / `allow_large` (the >250-file memory guard),
and the optional Box `backup`.

**MZmine processing — edit the batch template.** The feature-finding parameters and *which steps run*
(mass detection, resolver, alignment, blank subtraction, networking, …) live in the `.mzbatch`, not
the config. To change them:

1. Open the current template in the **MZmine GUI** (Batch mode → load
   `resources/mzbatch/UT_orbitrap_pos_normal_v1.mzbatch`), change parameters or add/remove steps, and
   **save it as a new, versioned file** — don't overwrite the validated one — e.g.
   `resources/mzbatch/UT_orbitrap_pos_normal_v2.mzbatch`.
2. Point the run at it: set `resources.mzbatch_template:` in the config (for a one-off, that's the
   only line you change). The large-project batch is simply a different template.

**What the updater needs from a template.** Before each run, `update_mzmine_batch.py` edits a copy of
the template *by module*, so a custom template keeps working as long as it still contains the steps
it touches:

- **Raw-data import** — the updater fills in your sample list and the generated metadata file. Keep
  this step (it's the first one).
- **Spectral library import** — set from the config `library`. Remove the step for no library
  annotation; keep it to use one.
- **Blank subtraction** — optional. To **drop blank removal**, delete that step in the GUI and the
  updater simply skips it. To **keep** it, leave its *Blank/Control raw data files* set to
  **“By metadata”** so it keys off the `Sample_Type = Blank` rows in your sheet (the updater warns if
  it's set any other way).
- **Molecular networking** (MS2Deepscore / DreaMS) — optional; present in the normal template, absent
  in the large one. Model-file paths are handled automatically for this POD.
- **Exports** — every output filename is relocated into your `outdir` and renamed to `project_name`
  automatically; you never edit these.

Any leftover `/Users/…` or `C:\…` paths from a template saved on a laptop are flagged at the end of
the batch-build step (fix via the config `library`/paths, or `--path-sub OLD::NEW`).

How the default templates were chosen — and how to re-validate your own — is in the
[batch-validation repo](https://github.com/dale-forrister/UT_Metabolomics_Pipeline_Batch_Validation)
(see [`resources/mzbatch/README.md`](resources/mzbatch/README.md)).

## Documentation

This README is the guide to running the pipeline. Two companion pages cover the POD environment:

| Guide | Covers |
|---|---|
| [Getting Started](docs/getting_started.md) | POD account, connecting, the group directory, rclone + conda setup |
| [Overview of Resources](docs/overview_of_resources.md) | POD storage, backups, conda, rclone — deeper reference |

Conversion (RAW → mzML) lives in [ms_auto_converter](https://github.com/dale-forrister/ms_auto_converter);
the validated MZmine batch templates and how they were chosen are in the
[batch-validation repo](https://github.com/dale-forrister/UT_Metabolomics_Pipeline_Batch_Validation).

## Repository layout

```
UT_Metabolomics_Pipeline/
├── README.md
├── run.sh                         ← one-command launcher (calls Snakemake)
├── workflow/                      ← Snakemake pipeline: Snakefile, config.yaml, POD profile, preflight
├── code/
│   ├── mzmine_processing/         ← check_metadata.py, update_mzmine_batch.py
│   ├── sirius_batch_processing/   ← split → run → merge SIRIUS at scale
│   └── Example_UV_VIS_extraction.R
├── resources/
│   ├── mzbatch/                   ← validated MZmine batch templates (normal + large)
│   └── libraries/                 ← spectral libraries (on POD, not in git — see its README)
└── docs/                          ← Getting Started + Overview of Resources (POD environment)
```

## Roadmap

**Working today** — one command (`bash run.sh`) runs the whole post-conversion pipeline from a
sample sheet + config: metadata validation, MZmine batch generation, MZmine feature finding /
grouping / molecular networking (cosine, MS2Deepscore, DreaMS), and SIRIUS annotation (resumable, at
scale) — with automatic ordering, resume-on-failure, and memory-safe scheduling (heavy steps never
run concurrently). Tools are pinned to exact versions by absolute path, and an `onstart` pre-flight
validates the sheet and checks the tools + SIRIUS login. Conversion (RAW → mzML) runs separately in
[`ms_auto_converter`](https://github.com/dale-forrister/ms_auto_converter).

**Next:**

- ◻ **Portability** — per-rule conda/container envs (`--use-conda`) so it runs off-POD; a SLURM profile for scheduler clusters (no rule changes needed).
- ◻ **Tests + CI** — a tiny demo dataset + GitHub Actions `--dry-run` / `--lint` and a `--dag` diagram.
- ◻ **GPU embeddings** on the AMD Pod (ROCm PyTorch build), plus a DreaMS / **eCOMET** (R) downstream handoff for statistics, plots, and figures.
- ◻ **Repo housekeeping** — MIT `LICENSE` + `CITATION.cff`; retire the stale `software/msconvert/` copy.

## Acknowledgments & citation

Developed by **Dale Forrister** (Sedio Lab, UT Austin). This work relies on two UT Austin core
facilities — the **Biological Mass Spectrometry Facility** (RRID:SCR_021728) and the **Biomedical
Research Computing Facility (BRCF)**; please acknowledge them (and the facility RRID) in publications
that use this pipeline. Built on the open-source [MZmine](https://mzio.io/),
[SIRIUS](https://bio.informatik.uni-jena.de/software/sirius/), and
[DreaMS](https://github.com/pluskal-lab/DreaMS) projects — please cite those tools as well.
