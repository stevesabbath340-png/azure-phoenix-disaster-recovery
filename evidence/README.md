# Project PHOENIX | Lab evidence

The Azure drills used synthetic records on 22 December 2026. The cost review followed on 23 December. Screenshots are cropped for readability and privacy. Solid blocks conceal identifiers.

## Follow the mass deletion drill

1. [SEC-016](06-threat-detection/SEC-016_Mass_Deletion_KQL_Detection.webp) shows the detection result from a manually run query.
2. [SEC-019](08-monitoring/SEC-019_Incident_Recovery_Timeline.webp) shows when the deletions, restoration writes and verification reads occurred.
3. [SEC-017](07-disaster-recovery/SEC-017_Disaster_Recovery_Report.webp) shows the recovery report. The script ran for 20 seconds. About 12 minutes and 5 seconds elapsed from the first deletion to the final report.

## Screenshot index

| Folder | Evidence | What to look for |
|---|---|---|
| 01-infrastructure | [INF-001](01-infrastructure/INF-001_Storage_Account_Security_Configuration.webp) | HTTPS, TLS 1.2, public blob access disabled and recovery settings. |
| 01-infrastructure | [INF-003](01-infrastructure/INF-003_Blob_Container_Deployment.webp) | Operational and archive containers created using login authentication. |
| 02-access-control | [SEC-001](02-access-control/SEC-001_Shared_Key_Denial_and_Entra_ID_Access.webp) | Shared Key request rejected and Entra ID listing succeeded. |
| 03-data-protection | [DAT-001](03-data-protection/DAT-001_SHA256_Baseline_Integrity_Verification.webp) | 20 files in each container matched the baseline checksums. |
| 03-data-protection | [SEC-010](03-data-protection/SEC-010_Protected_Archive_SHA256_Verification.webp) | All 20 archived CSVs passed the SHA-256 check. |
| 04-immutability | [SEC-004](04-immutability/SEC-004_WORM_Overwrite_Prevention_and_Integrity.webp) | Overwrite blocked and the downloaded test file matched the original hash. |
| 04-immutability | [SEC-005](04-immutability/SEC-005_WORM_Forensic_Investigation.webp) | OAuth logs show deletion and overwrite blocked with HTTP 409. |
| 05-incident-simulation | [SEC-006A](05-incident-simulation/SEC-006A_Pre_Incident_Protection_Validation.webp) | Original blob version, container counts and seven-day soft delete. |
| 05-incident-simulation | [SEC-006](05-incident-simulation/SEC-006_Blob_Corruption_Version_History.webp) | The current CSV shrank from 1,589 to 43 bytes after a simulated overwrite. |
| 05-incident-simulation | [SEC-013](05-incident-simulation/SEC-013_Historical_Blob_Versions_Preserved.webp) | 22 historical versions across 20 filenames, including three for the first CSV. |
| 06-threat-detection | [SEC-014](06-threat-detection/SEC-014_Mass_Deletion_Forensic_Timeline.webp) | Sample of successful DeleteBlob operations in UTC order. |
| 06-threat-detection | [SEC-015](06-threat-detection/SEC-015_Incident_Actor_Attribution.webp) | 20 requests grouped under one OAuth identity. The object ID is masked. |
| 06-threat-detection | [SEC-016](06-threat-detection/SEC-016_Mass_Deletion_KQL_Detection.webp) | Manual KQL query classified 20 deletions as high severity. |
| 07-disaster-recovery | [SEC-007](07-disaster-recovery/SEC-007_Blob_Recovery_SHA256_Integrity_Verification.webp) | The original, recovered version and fresh download matched byte for byte. |
| 07-disaster-recovery | [SEC-017A](07-disaster-recovery/SEC-017A_Recovery_Source_Validation.webp) | Recovery started and all 20 expected source documents were present. |
| 07-disaster-recovery | [SEC-017B](07-disaster-recovery/SEC-017B_Post_Recovery_Integrity_Verification.webp) | Archive checks passed and independent validation began. See SEC-017 for the final result. |
| 07-disaster-recovery | [SEC-017](07-disaster-recovery/SEC-017_Disaster_Recovery_Report.webp) | 20 files restored, 1,000 records checked and SHA-256 validation passed in a 20-second script run. |
| 07-disaster-recovery | [SEC-018](07-disaster-recovery/SEC-018_Post_Recovery_Storage_Validation.webp) | 20 operational blobs and 21 archive blobs after recovery. |
| 08-monitoring | [INF-002](08-monitoring/INF-002_Diagnostic_Logging_Configuration.webp) | Read, write and delete diagnostics enabled for Blob Storage. |
| 08-monitoring | [SEC-019](08-monitoring/SEC-019_Incident_Recovery_Timeline.webp) | 20 deletions, 20 writes and 20 validation reads. SEC-017 records checksum results. |
| 08-monitoring | [SEC-020](08-monitoring/SEC-020_Incident_Recovery_Visualization.webp) | Storage operations grouped into 30-second intervals. |
| 09-cost-management | [SEC-025](09-cost-management/SEC-025_Post_Deployment_Cost_Analysis.webp) | Azure reported less than US$0.01 for the resource group at review time. |
| 10-resource-cleanup | [SEC-022](10-resource-cleanup/SEC-022_Pre_Cleanup_Resource_Inventory.webp) | Pre-cleanup inventory of storage and logging resources in South Africa North. This view documents the scope of cleanup only. |
