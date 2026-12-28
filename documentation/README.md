# Project PHOENIX | Technical overview

**Azure Blob Storage recovery lab · South Africa North · 22 December 2026**

Could a financial services team recover from a bad overwrite and a mass deletion, then prove that the recovered files matched the originals? I tested both scenarios using 1,000 synthetic client records for a fictional firm, Meridian Wealth. I split the records into 20 CSV files with 50 records each and kept a SHA-256 checksum manifest as the baseline.

| Drill | Recovery source | Verified result |
|---|---|---|
| [INC-001 · Single-file corruption](INC-001-blob-corruption.md) | An earlier blob version | The restored CSV matched the original byte for byte. |
| [INC-002 · Mass deletion](INC-002-mass-deletion.md) | A second container in the same storage account | All 20 files matched the baseline and all 1,000 records were accounted for. |

## Architecture and trust boundaries

I used Azure Cloud Shell to run Azure CLI commands, Bash scripts and Python checks. One Azure Storage account held both containers. A Log Analytics workspace collected activity from the Blob service.

| Component | Configuration and purpose | Lab evidence |
|---|---|---|
| Identity | Microsoft Entra ID sign-in with the Storage Blob Data Contributor role at account scope. Shared Key access was disabled. | [SEC-001](../evidence/02-access-control/SEC-001_Shared_Key_Denial_and_Entra_ID_Access.webp) shows the rejected key request and successful container listing with login authentication. |
| Storage | Standard locally redundant storage, hot tier. HTTPS required, minimum TLS 1.2, anonymous blob access disabled. | [INF-001](../evidence/01-infrastructure/INF-001_Storage_Account_Security_Configuration.webp) shows the transport and public access settings. |
| Operational data | `financial-records` held the working CSVs. Blob versioning and seven-day soft delete for blobs and containers were enabled. | [INF-003](../evidence/01-infrastructure/INF-003_Blob_Container_Deployment.webp), [SEC-006A](../evidence/05-incident-simulation/SEC-006A_Pre_Incident_Protection_Validation.webp) and [SEC-006](../evidence/05-incident-simulation/SEC-006_Blob_Corruption_Version_History.webp) show the containers, settings and version history. |
| Recovery copy | `protected-archive` held the same 20 CSVs plus `worm-test.txt`. A one-day, unlocked write-once, read-many (WORM) policy protected recent writes. | [DAT-001](../evidence/03-data-protection/DAT-001_SHA256_Baseline_Integrity_Verification.webp) shows 20 matching files in each container. [SEC-004](../evidence/04-immutability/SEC-004_WORM_Overwrite_Prevention_and_Integrity.webp) and [SEC-005](../evidence/04-immutability/SEC-005_WORM_Forensic_Investigation.webp) document the tamper test. |
| Monitoring | Blob read, write and delete diagnostics flowed to `StorageBlobLogs`. I ran Kusto Query Language (KQL) queries manually. | [INF-002](../evidence/08-monitoring/INF-002_Diagnostic_Logging_Configuration.webp) shows diagnostic settings. [SEC-019](../evidence/08-monitoring/SEC-019_Incident_Recovery_Timeline.webp) shows the resulting incident timeline. |

## How the archive behaved

I used a disposable test blob to check whether the retention policy blocked changes while preserving read access. All four operations used OAuth on 22 December 2026.

| Time (UTC) | Operation | Observed response |
|---|---|---|
| 12:10:23 | Create test blob | HTTP 201, success |
| 12:10:36 | Attempt deletion | HTTP 409, BlobImmutableDueToPolicy |
| 12:10:49 | Attempt overwrite | HTTP 409, BlobImmutableDueToPolicy |
| 12:11:00 | Read test blob | HTTP 206, success |

The downloaded test file had the same SHA-256 digest as the original. The two rejected requests demonstrate enforcement while the policy was active. The policy remained unlocked, and I removed it during cleanup.

## What the tests establish

The first drill exercised version recovery. The second exercised archive recovery even though previous versions were still listed. Both checks used the original local manifest or file as an independent reference. Neither drill exercised soft-delete recovery.

The archive and working data shared one account and region. The tests leave account deletion, privileged policy changes and regional outages untested. For a production design, I would separate backup administration from operational access, keep a recovery copy in a separate account and test recovery when the primary account is unavailable.

## Cost and cleanup

The pre-cleanup inventory listed the storage account and Log Analytics workspace ([SEC-022](../evidence/10-resource-cleanup/SEC-022_Pre_Cleanup_Resource_Inventory.webp)). After removing the unlocked retention policy, I deleted the lab resource group and confirmed that `az group exists` returned `false`. On 23 December, Azure Cost Analysis showed **less than US$0.01** for the resource group at the time of review ([SEC-025](../evidence/09-cost-management/SEC-025_Post_Deployment_Cost_Analysis.webp)). Final billing was outside the scope of the lab.

## Reading the evidence

Open the [evidence index](../evidence/README.md) to browse the redacted screenshots by control and incident.
