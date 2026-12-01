# <div align="center"> Getting Started on the Sedio POD </div>

[← Back to Main README](../README.md)

This page welcomes a new lab member to the POD: how the cluster is laid out, how to get an
account, how to connect, and how to set up the two tools you'll actually need (`rclone` for
moving data, and `conda` for `msconvert` / running mzmine by hand). For the deeper reference
on storage, backups, and advanced conda/rclone use, see
[Overview of Resources](overview_of_resources.md).

---

> ⚠️ **The POD is a shared resource.** Everyone in the group — and other labs — runs on the same
> nodes and the same storage. **Before running anything heavy, read the BRCF wiki's**
> [Using POD resources wisely](https://cloud.wikis.utexas.edu/wiki/spaces/RCTFusers/pages/31976509/POD+Resources+and+Access#Using-POD-resources-wisely)
> **(UT login required).** Watch your Home quota, run memory-heavy jobs (mzmine, SIRIUS) **one at a
> time**, stage heavy I/O on scratch, and be considerate of others sharing the nodes and disk.
> **New users: read this first.**

## 1. How the POD is organized

The pipeline runs on the UT Austin **BRCF POD** cluster. Three storage areas matter:

| Area | Path | Use |
|---|---|---|
| **Home** | `/stor/home/<EID>` | Your personal config and small files. 100 GB quota (incl. snapshots) — keep it small. |
| **Work** | `/stor/work/Sedio` | The lab's large, shared, backed-up group space. Everything below lives here. |
| **Scratch** | `/stor/scratch/Sedio` (also `…/Sedio/scratch`) | Fast, **not backed up**. Stage here for heavy read/write, treat as temporary. |

Everything shared by the lab lives under the **group directory `/stor/work/Sedio`**. The four
things you'll use most:

1. **`Converted_UPLCMS_Data/`** — converted UPLC-MS data (`.mzML`), one folder per project. This
   is where instrument data lands on the POD after conversion.
2. **`github_repos/`** — the lab's key pipelines (this one, `ms_auto_converter`, `DreaMS`,
   `eCOMET`, …), maintained by DLF. Clone shared, maintained code here; put personal or one-off
   repos in your own user directory instead.
3. **`software/`** — shared installs available to everyone in the group (mzmine, SIRIUS,
   msconvert, …) so nobody installs their own copy.
4. **`user_directories/<EID>/`** — your personal space in Work. **Create one named by your UT
   EID** (e.g. `dlf2493`) and put large projects that don't fit in your 100 GB Home here:
   ```bash
   mkdir -p /stor/work/Sedio/user_directories/$USER
   ```

## 2. Get a POD account

Access is controlled by a BRCF (RCTF) account. Creating an account does **not** by itself grant
POD access — the lab's resources are granted by a POD account manager, so **you must ask Dale
Forrister (Sedio lab) to approve your access**.

Steps (the BRCF [POD Accounts](https://cloud.wikis.utexas.edu/wiki/x/2ernAQ) page is the
authoritative source):

1. From the **UT campus network or the UT VPN** — the request site is not reachable otherwise —
   open the [RCTF account request site](https://rctf-account-request.icmb.utexas.edu/cqb/) and
   submit the **New Account Request** form.
2. Under **Your Affiliation**, select your PI (the **Sedio** lab) so the request is routed to the
   lab's POD account manager for approval.
3. Once approved you'll have access to `/stor/work/Sedio`; check your granted resources any time
   by logging in to the Account Management page on the same site.

## 3. Connect to a node

Two ways in:

- **Browser (easiest):** the POD OnDemand portal.
- **SSH / VS Code Remote-SSH:** connect to a compute node directly (best for running the pipeline).

The login endpoints, OnDemand URL, compute-node specs, **and how to connect and transfer files**
(SSH/SFTP, OnDemand, passwordless keys) are on the UT RCTFusers wiki (login required) — see
[POD Resources and Access → POD access](https://cloud.wikis.utexas.edu/wiki/spaces/RCTFusers/pages/31976509/POD+Resources+and+Access#POD-access).

## 4. Set up `rclone` (move data to/from UT Box)

`rclone` moves large files between the POD and UT Box from the terminal. It already ships inside
the shared conda env (next section), so once that's set up you have it — no separate install on
the POD. For the one-time login you also need `rclone` on your **laptop**
([install](https://rclone.org/install/)), because the POD is headless.

One-time: create a remote named exactly **`UT_Box`** (the lab scripts expect that name):

```bash
rclone config          # n (new remote) → name: UT_Box → storage: box
                       # Use auto config? -> n  (headless)
                       # it prints a command to run on your laptop:
#   on your laptop:  rclone authorize "box"   -> log in to UT Box -> paste the JSON token back
rclone lsd UT_Box:     # verify: lists your Box folders
```

Then copy/sync, e.g.:

```bash
rclone copy UT_Box:some/folder /stor/work/Sedio/user_directories/$USER/incoming
```

Full options (sync, cron) are in [Overview of Resources](overview_of_resources.md#rclone).

## 5. Set up `conda` (for `msconvert` or running mzmine by hand)

You only need this if you'll convert raw data with `msconvert` or run mzmine/SIRIUS manually;
the Snakemake pipeline uses the shared venv on its own. Install Miniforge once in your Home, then
point conda at the lab's shared environments:

```bash
# install Miniforge (community conda)
curl -L https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh -o ~/miniforge.sh
bash ~/miniforge.sh -b -p ~/miniforge3
source ~/miniforge3/etc/profile.d/conda.sh && conda init bash && exec $SHELL

# see the lab's shared, group-maintained envs
conda config --add envs_dirs /stor/work/Sedio/conda_envs
conda env list
```

Activate a shared env (read-only, maintained by DLF) when running a standard task:

```bash
conda activate /stor/work/Sedio/conda_envs/mzmine_processing   # mzmine helpers, pandas, rclone
# or: .../conda_envs/msconvert   (raw→mzML)   .../conda_envs/sirius622   (SIRIUS)
```

Make your own envs in Home for experiments; clone a shared env only if you need to change it.
See [Overview of Resources](overview_of_resources.md#using-conda) for the full conda guide.

## 6. Next step

You're set up. Go to **[Part 1: Sample metadata and UPLC run setup](metabolomics_pipeline_part_1.md)**
and follow Parts 1→5 in order, or use the quickstart in the [main README](../README.md).
