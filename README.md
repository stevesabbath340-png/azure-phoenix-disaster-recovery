# Project PHOENIX | Azure Blob Storage disaster recovery

I simulated two incidents at Meridian Wealth, a fictional South African financial services firm. First, I overwrote a single CSV. Then I deleted every current file in the operational container. **I recovered all 20 files and verified all 1,000 synthetic client records against the original dataset.**

[Lab evidence](evidence/README.md) · [Technical overview](documentation/README.md) · [Single-file recovery](documentation/INC-001-blob-corruption.md) · [Mass deletion report](documentation/INC-002-mass-deletion.md) · [KQL queries](queries/README.md) · [Recovery tools](scripts/README.md)

## What happened in the lab

| Test | What I observed | How I verified it |
|---|---|---|
| Archive tampering | Azure blocked both deletion and overwrite of a test blob. | The [WORM investigation](queries/01-worm-test.kql) showed two HTTP 409 responses. The downloaded file still matched the original SHA-256 digest. |
| INC-001 · Corruption | A 43-byte overwrite replaced a 1,589-byte CSV. | I restored the earlier blob version, downloaded the current file and confirmed a byte-for-byte match. |
| INC-002 · Mass deletion | One OAuth identity issued 20 successful delete requests in 34.776 seconds. | I restored the archived CSVs, downloaded fresh copies and checked all 20 SHA-256 digests and the total row count. |

[View the detection result](evidence/06-threat-detection/SEC-016_Mass_Deletion_KQL_Detection.webp) · [View the recovery report](evidence/07-disaster-recovery/SEC-017_Disaster_Recovery_Report.webp) · [View the event timeline](evidence/08-monitoring/SEC-019_Incident_Recovery_Timeline.webp)

## Architecture

![Cloud Shell accesses two containers in one storage account. Blob logs flow to Log Analytics. The recovery script verifies archived data and writes it back to the operational container.](architecture/phoenix-architecture.png)

I deployed the lab in **South Africa North**. I used Microsoft Entra ID and role-based access for Blob operations, disabled Shared Key and anonymous blob access, and enabled versioning and seven-day soft delete. I tested a one-day, unlocked retention policy on the archive.

The two containers shared a storage account. The archive remained available during the deletion drill, but losing access to the whole account would affect both recovery paths. For a production deployment, I would separate backup administration and test recovery from another account.

## Where the recovery time went

On 22 December 2026, Azure recorded the first deletion at 13:12:04 UTC. I started the recovery script at 13:23:49 and completed verification at 13:24:09.

| Measurement | Time |
|---|---:|
| First deletion to script start | 11 min 45 sec |
| Script execution including verification | 20 sec |
| First deletion to verified recovery | **12 min 05 sec** |

The largest opportunity to reduce recovery time was before the script started. I ran the [mass-deletion query](queries/04-mass-deletion.kql) manually. The threshold was 10 distinct blob paths deleted by one requester in a fixed five-minute window. The query flagged all 20. My next test would measure how quickly a scheduled alert reaches an operator, including when a burst crosses a window boundary.

The [timeline query](queries/05-recovery-summary.kql) counted 20 deletions, 20 restoration writes and 20 validation reads. The checksums established that the restored files matched the baseline.

## Try the integrity check locally

From the repository root, run the demo with Python 3.9 or later. It creates temporary synthetic files, checks the archive and restored copies, then deliberately alters one copy. The final pass message confirms that the verifier caught the change.

~~~powershell
py scripts/records.py demo
~~~

On Linux or macOS, use `python3 scripts/records.py demo`. The demo needs no Azure subscription.

The published scripts and queries were reconstructed from the lab workflow. The Python demo and simulated Azure CLI tests ran offline. The original Azure drill used batch transfers. The [reconstructed restore script](scripts/restore.sh) uses sequential, create-only uploads and defaults to a read-only check. Its runtime may differ from the recorded result. The reconstructed queries and script have not been rerun against live Azure resources.

## Cleanup and cost

I removed the unlocked policy, deleted the lab resource group and confirmed that it no longer existed. On 23 December, [Azure Cost Analysis](evidence/09-cost-management/SEC-025_Post_Deployment_Cost_Analysis.webp) showed **less than US$0.01** for that resource group at the time of review. The final invoice was outside the scope of this exercise.
