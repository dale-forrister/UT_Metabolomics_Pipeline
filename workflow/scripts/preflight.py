#!/usr/bin/env python3
"""
preflight.py — gate checks run once before the pipeline starts (Snakemake onstart),
also usable standalone. Prints clear messages; exits non-zero on any ERROR so the
workflow aborts before doing expensive work.

Checks:
  1. MZmine user file exists and is non-empty  (login token for mzmine 4.x)
  2. SIRIUS is logged in  (`sirius login --show` says "Logged in as")
  3. Tool binaries exist at the configured absolute paths
  4. Project size: UV-aware. If the metadata has a Converted_File_Type column,
     count the mzML_w_UV rows; otherwise count all injections. Above --max-files
     this is a WARNING, and a hard ERROR unless --allow-large (because UV-containing
     mzML commonly OOM MZmine past ~250 files — convert MS-only instead).
"""
import argparse, csv, os, subprocess, sys

def load_rows(path):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        head = f.read(8192); f.seek(0)
        delim = "\t" if head.count("\t") > head.count(",") else ","
        return list(csv.DictReader(f, delimiter=delim))

def find_col(cols, *names):
    want = {n.lower() for n in names}
    for c in cols:
        if c.strip().lower() in want:
            return c
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata", required=True)
    ap.add_argument("--sirius-bin", required=True)
    ap.add_argument("--mzmine-bin", required=True)
    ap.add_argument("--mzmine-user", required=True)
    ap.add_argument("--max-files", type=int, default=250)
    ap.add_argument("--allow-large", action="store_true")
    ap.add_argument("--run-sirius", action="store_true",
                    help="only require SIRIUS login when SIRIUS will actually run")
    args = ap.parse_args()

    errors, warnings = [], []

    # 3. tool binaries present
    for label, p in (("mzmine_bin", args.mzmine_bin), ("sirius_bin", args.sirius_bin)):
        if not os.path.exists(p):
            errors.append(f"{label} not found at: {p}  (fix the path in config.yaml)")

    # 1. mzmine user file
    if not (os.path.isfile(args.mzmine_user) and os.path.getsize(args.mzmine_user) > 0):
        errors.append(
            f"MZmine user file missing/empty: {args.mzmine_user}\n"
            f"           Log in once in the MZmine GUI (or copy a valid .mzuser) and set the path in config.")

    # 2. SIRIUS login (only if SIRIUS will run)
    if args.run_sirius:
        try:
            out = subprocess.run([args.sirius_bin, "login", "--show"],
                                 capture_output=True, text=True, timeout=120)
            blob = (out.stdout or "") + (out.stderr or "")
            if "logged in as" not in blob.lower():
                errors.append("SIRIUS is not logged in.\n"
                              f"           Run:  {args.sirius_bin} login -u <you>@utexas.edu -p")
        except Exception as e:  # noqa: BLE001
            errors.append(f"Could not query SIRIUS login ({e}).\n"
                          f"           Run:  {args.sirius_bin} login -u <you>@utexas.edu -p")

    # 4. size / UV check
    try:
        rows = load_rows(args.metadata)
        cols = list(rows[0].keys()) if rows else []
        ft = find_col(cols, "Converted_File_Type")
        st = find_col(cols, "Sample_Type")
        # count injections (prefer real sample/blank/standard rows if Sample_Type present)
        n_total = len(rows)
        if ft:
            n_uv = sum(1 for r in rows if "w_uv" in (r.get(ft) or "").strip().lower())
            metric, n = f"UV-containing (mzML_w_UV) files", n_uv
        else:
            metric, n = "files (no Converted_File_Type column; counting all rows)", n_total
        print(f"  preflight: {n_total} injections; {metric}: {n}")
        if n > args.max_files:
            msg = (f"{n} {metric} exceeds max_files={args.max_files}. "
                   f"UV-containing mzML commonly OOM MZmine past ~{args.max_files}. "
                   f"Convert MS-only (no UV) — see README › 'Converting without UV'.")
            if args.allow_large:
                warnings.append(msg + "  (allow_large=true — proceeding)")
            else:
                errors.append(msg + "  Set allow_large: true in config to override.")
    except Exception as e:  # noqa: BLE001
        warnings.append(f"could not run size/UV check on {args.metadata}: {e}")

    print()
    for w in warnings:
        print(f"  ⚠ WARNING: {w}")
    for e in errors:
        print(f"  ✗ ERROR:   {e}")
    print()
    if errors:
        print(f"PREFLIGHT FAILED — {len(errors)} error(s). Fix and re-run.")
        sys.exit(1)
    print("PREFLIGHT OK ✓" + (f" ({len(warnings)} warning(s))" if warnings else ""))

if __name__ == "__main__":
    main()
