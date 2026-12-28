[Technical overview](README.md) · [Previous drill](INC-001-blob-corruption.md)

# INC-002 | Recovery after simulated mass deletion

**22 December 2026 · South Africa North · High severity in the lab query · Closed after verification**

The drill removed all 20 current CSVs from `financial-records`. I restored them from `protected-archive`, downloaded the restored copies and verified all 20 against the original SHA-256 manifest. The recovered files contained all 1,000 synthetic records.

## Scope and impact

Before the drill, I confirmed that the inventory contained 20 expected filenames and version IDs and that the archive copies matched the baseline. The deletion script required manual confirmation and targeted only the inventoried current blobs. It checked each blob’s ETag to guard against deleting a file that had changed since inventory.

| Measure | Before | After deletion | After recovery |
|---|---:|---:|---:|
| Current operational CSVs | 20 | 0 | 20 |
| Archive blobs, including the test file | 21 | 21 | 21 |

The post-deletion listing showed 22 historical versions across 20 filenames. Three belonged to the file used in INC-001. I chose the archive to test the second recovery path.

## Incident timeline

All times are UTC. Azure logs provide the operation timestamps. Cloud Shell provides the drill and script timestamps.

| Time | Event | Source |
|---|---|---|
| 13:10:47 | Drill start marker | Cloud Shell |
| 13:12:04.152–13:12:38.928 | 20 successful deletion requests | DeleteBlob |
| 13:23:49 | Recovery script started | Cloud Shell |
| 13:23:58.384–13:24:01.715 | 20 restoration writes | PutBlob |
| 13:24:03.889–13:24:07.291 | 20 reads for validation | GetBlob |
| 13:24:09 | Script reported successful validation | Cloud Shell |

**20 seconds** elapsed from script start to the final report. **About 12 minutes 5 seconds** elapsed from the first deletion to verified recovery. Most of that interval passed before the recovery script started. The timestamps do not establish when an analyst first noticed the incident.

## Detection and investigation

I queried successful `DeleteBlob` requests with HTTP status 202 for the operational container. I removed query strings from the blob URIs before counting distinct documents. The query grouped events by requester object ID, authentication type and five-minute time bucket. It flagged at least 10 distinct deletions in one bucket as high severity.

One OAuth identity generated 20 deletion requests over 34.776 seconds. The query displayed 34 whole seconds. This duration describes the deletion activity. I ran the query manually and did not measure automated alert latency.

A burst spanning two fixed buckets could fall below the threshold in each. A follow-up test should evaluate overlapping windows and check whether routine batch jobs trigger false positives.

## Restoration and acceptance checks

1. Confirm the operational container has no current CSVs and the expected inventory and checksum manifest are available.
2. Download the archived CSVs into a fresh directory, excluding the disposable test blob.
3. Check the exact filename set and verify every file against the original manifest. Stop on any mismatch.
4. Upload the verified files to the operational container with overwriting disabled.
5. Download the restored CSVs into a separate directory. Repeat the checksum checks and count data rows without headers.

| Check | Observed result |
|---|---|
| Expected filenames restored | 20 of 20 |
| SHA-256 matches after re-download | 20 of 20 |
| Synthetic client records | 1,000 of 1,000 |
| Loss relative to the lab baseline | 0% |

The storage logs confirm the writes and subsequent reads. The local checksum comparisons establish content integrity. The result applies to the recorded baseline and does not establish a recovery point for data changed after that baseline.

## Evidence guide

| Evidence ID | What to inspect |
|---|---|
| [SEC-010](../evidence/03-data-protection/SEC-010_Protected_Archive_SHA256_Verification.webp), [SEC-013](../evidence/05-incident-simulation/SEC-013_Historical_Blob_Versions_Preserved.webp) | Archive checksums and historical versions |
| [SEC-014](../evidence/06-threat-detection/SEC-014_Mass_Deletion_Forensic_Timeline.webp), [SEC-015](../evidence/06-threat-detection/SEC-015_Incident_Actor_Attribution.webp), [SEC-016](../evidence/06-threat-detection/SEC-016_Mass_Deletion_KQL_Detection.webp) | Individual deletion events, requester grouping and severity result |
| [SEC-017A](../evidence/07-disaster-recovery/SEC-017A_Recovery_Source_Validation.webp), [SEC-017B](../evidence/07-disaster-recovery/SEC-017B_Post_Recovery_Integrity_Verification.webp), [SEC-017](../evidence/07-disaster-recovery/SEC-017_Disaster_Recovery_Report.webp) | Source validation, restored-file checks and final recovery report |
| [SEC-018](../evidence/07-disaster-recovery/SEC-018_Post_Recovery_Storage_Validation.webp) | Operational and archive blob counts after recovery |
| [SEC-019](../evidence/08-monitoring/SEC-019_Incident_Recovery_Timeline.webp), [SEC-020](../evidence/08-monitoring/SEC-020_Incident_Recovery_Visualization.webp) | UTC operation counts and the incident timeline chart |

For the next drill, record alert delivery, acknowledgement and restore approval separately. Those timestamps would show where the team could shorten the interval before recovery begins.
