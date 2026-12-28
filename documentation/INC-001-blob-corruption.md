[Technical overview](README.md) · [Next drill](INC-002-mass-deletion.md)

# INC-001 | Recovery after a simulated overwrite

**22 December 2026 · South Africa North · Closed after verification**

I deliberately overwrote `financial-records/meridian-01.csv` with a 43-byte test file. Azure retained the original 1,589-byte version. I recovered that version, uploaded it as the current blob and verified the result against the original local CSV.

## Timeline

| Time (UTC) | Event |
|---|---|
| 12:02:29.030 | Azure recorded the original version. |
| 12:39:43 | I recorded the start of the drill. |
| 12:39:58.250 | The 43-byte overwrite became current. |
| 12:44:23 | I started the recovery procedure. |
| 12:44:28.608 | The restored 1,589-byte version became current. |

About **4 minutes 30 seconds** elapsed between the overwrite and restoration. The restore step took approximately **5 seconds** at the recorded clock precision. The subsequent download and comparison were outside that measurement.

## Recovery decision

The version listing showed two candidates. The current version contained the simulated corruption. I selected the earlier version using its recorded ID, `2026-12-22T12:02:29.0302431Z`, and checked it against the local baseline before uploading it. The protected archive remained available for the second drill.

## Verification

1. Download the selected historical version as `recovered-version.csv`.
2. Compare its SHA-256 digest with the original `data/meridian-01.csv`.
3. Upload the verified copy to the original blob name and confirm a new current version exists.
4. Download the current blob without specifying a version ID as `post-recovery.csv`.
5. Compare all three digests and run a byte-for-byte comparison of the baseline and the fresh download.

All three files produced the same SHA-256 digest.

```text
163e86f315900681ad4f7c13677fbb2c1386cf3fc81894e658e48ff21ae9b910
```

The byte comparison also passed. This establishes that the current file matched the baseline. File size alone could have missed an overwrite of equal length.

## Evidence and follow-up

| Evidence ID | What to inspect |
|---|---|
| [SEC-006A](../evidence/05-incident-simulation/SEC-006A_Pre_Incident_Protection_Validation.webp) | Original version ID, size and protection settings |
| [SEC-006](../evidence/05-incident-simulation/SEC-006_Blob_Corruption_Version_History.webp) | The original version and the 43-byte current version |
| [SEC-007](../evidence/07-disaster-recovery/SEC-007_Blob_Recovery_SHA256_Integrity_Verification.webp) | Three versions, three matching digests and the successful byte comparison |

For a repeat drill, record the exact finish time of the final comparison so the full time to verified recovery can be measured.
