# MZmine batch templates

Validated MZmine **4.10.90** batch templates for the lab's Orbitrap, positive-mode UPLC-MS
method. You don't hand-edit these — `code/mzmine_processing/update_mzmine_batch.py` fills in your
sample list, library, model paths, and output names to produce a run-ready project batch (see the
[main README](../../README.md#run-your-own-data) and its *Changing settings or the batch template* section).

| Template | Use when | Processing |
|---|---|---|
| **`UT_orbitrap_pos_normal_v1.mzbatch`** | Normal projects (≲ 1,000 samples) — **the default** | All steps, incl. molecular networking (MS2Deepscore + DreaMS) and GNPS export; MS1 noise factor 50 |
| **`UT_orbitrap_pos_large_v1.mzbatch`** | Large projects that hit memory limits (≳ 1,000 samples) | Networking dropped (too memory-heavy); MS1 noise factor 100 |

## How these were chosen

Both templates come from a systematic parameter sweep that validated every MZmine step against
two standard cocktails (22 known compounds across a dilution series, 205 injections), using the
standards as ground truth. The methodology, per-parameter evidence, and final-vs-baseline results
are documented there:

- **Repo:** https://github.com/dale-forrister/UT_Metabolomics_Pipeline_Batch_Validation
- **Release:** `v1.0` (commit `1702133`)
- **Validation summary:** see that repo's README, *§15 Final batch: how well it works*.

`normal` = `config/templates/final_normal.mzbatch` and `large` = `config/templates/final_large.mzbatch`
in that repo, at `v1.0`.

## Notes

- The templates ship with the validation project's example paths (sample list, cocktail library,
  pod model files). `update_mzmine_batch.py` overwrites the sample list (`--metadata`), the library
  (`--library`), the outputs (`--output_dir`/`--project_name`), and — if they ever move — the
  DreaMS / MS2Deepscore model files (`--model_dir` or `--path-sub OLD::NEW`). The model paths are
  already correct for this pod.
- To re-validate or regenerate the templates (e.g. a new instrument, column, or method), rerun the
  sweep in the validation repo and bump the version here (`..._v2.mzbatch`).
- Superseded: `r12_networking_libV3.mzbatch` (predated the final validated settings).
