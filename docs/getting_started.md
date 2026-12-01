# <div align="center"> Getting Started: Account, Login & First Connection </div>

[← Back to Main README](../README.md)

This page gets a new lab member from "no account" to "logged in and ready to run the pipeline."
For storage, conda, and `rclone` details see [Overview of Resources](overview_of_resources.md).

---

## 1. Get a POD account

The pipeline runs on the UT Austin **BRCF POD** cluster, operated by the Research Computing
Task Force (RCTF). Access is controlled by a BRCF (RCTF) account. Creating an account does
**not** by itself grant POD access — the lab's resources are granted by a POD account manager,
so **you must ask Dale Forrister (Sedio lab) to approve your access**.

Steps (the BRCF [POD Accounts](https://cloud.wikis.utexas.edu/wiki/x/2ernAQ) page is the
authoritative source):

1. From the **UT campus network or the UT VPN** — the request site is not reachable otherwise —
   open the [RCTF account request site](https://rctf-account-request.icmb.utexas.edu/cqb/) and
   submit the **New Account Request** form.
2. Under **Your Affiliation**, select your PI (the **Sedio** lab) so the request is routed to the
   lab's POD account manager for approval.
3. Once approved you'll have access to `/stor/work/Sedio`; check your granted resources any time
   by logging in to the Account Management page on the same site.

For how to connect once you have access, see the UT RCTFusers wiki
[POD Resources and Access](https://cloud.wikis.utexas.edu/wiki/spaces/RCTFusers/pages/31976509/POD+Resources+and+Access)
(UT login required).

## 2. Connect to a node

Two ways in:

- **Browser (easiest):** the POD OnDemand portal.
- **SSH / VS Code Remote-SSH:** connect to a compute node directly (good for running the pipeline).

The current login endpoints, OnDemand URL, and compute-node specs are listed on the UT
RCTFusers wiki (login required) — see the *POD Resources and Access* link above.

## 3. Know your storage

| Location | Use for |
|---|---|
| `/stor/work/Sedio` | Persistent project data, scripts, results (backed up) |
| `/stor/scratch/Sedio` | Temporary high-speed scratch (not backed up) |
| `~` (home) | Small personal config only; has quota + snapshots |

Raw instrument data and converted `.mzML` stay in their canonical locations — the pipeline
**references** them by path, it does not copy them into project folders.

## 4. Activate the shared toolchain

You do **not** need to install anything — the lab ships ready-made conda environments:

```bash
# general pipeline tools (mzmine helpers, pandas, rclone)
conda activate /stor/work/Sedio/conda_envs/mzmine_processing
```

(SIRIUS fingerprint export uses a second env, `sirius622` — see the SIRIUS docs.)

## 5. Next step

You're ready. Go to **[Part 1: Sample metadata and UPLC run setup](metabolomics_pipeline_part_1.md)**
and follow Parts 1→5 in order, or use the quickstart in the [main README](../README.md).
