# PHOENIX investigation queries

These standalone KQL examples reconstruct the lab investigation. Run one file at a time in a Log Analytics workspace receiving Blob service diagnostics in `StorageBlobLogs`. Replace `replacewithlabaccount` with your lab storage account name. Set the time range to cover your test. The original workspace was removed.

| Query | Question | Screenshot |
|---|---|---|
| 01 | Which writes or deletions did the WORM policy block in the past hour? Check for 409 and BlobImmutableDueToPolicy. | [SEC-005](../evidence/04-immutability/SEC-005_WORM_Forensic_Investigation.webp) |
| 02 | Which CSVs received deletion requests in the past day, including unsuccessful requests? | [SEC-014](../evidence/06-threat-detection/SEC-014_Mass_Deletion_Forensic_Timeline.webp) |
| 03 | How many accepted requests came from each identity in the past day? The output omits object IDs and counts distinct caller address strings. | [SEC-015](../evidence/06-threat-detection/SEC-015_Incident_Actor_Attribution.webp) |
| 04 | Did a requester delete 10 or more distinct blob paths within one fixed five-minute bucket in the past day? | [SEC-016](../evidence/06-threat-detection/SEC-016_Mass_Deletion_KQL_Detection.webp) |
| 05 | How many successful operations and distinct paths appeared in each phase of INC-002? | [SEC-019](../evidence/08-monitoring/SEC-019_Incident_Recovery_Timeline.webp) |
| 06 | When did operations occur in 30-second intervals? | [SEC-020](../evidence/08-monitoring/SEC-020_Incident_Recovery_Visualization.webp) |

For 05 and 06 change both UTC timestamps when repeating the drill. The labels assume a controlled recovery window. Other applications can also write and read blobs. A read alone cannot confirm checksum integrity.

Query 04 is a manual investigation query. It creates no alert. Fixed buckets can split a burst across a boundary and missing requester IDs may group unrelated events. Check individual results before assigning intent.
