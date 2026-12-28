# PHOENIX recovery tools

I reconstructed these examples from the lab workflow for a repeatable portfolio demonstration. The original drill used batch transfers. This edition uses an explicit list of filenames and conditional writes. Its runtime will differ from the recorded 20 seconds.

## Try it locally

From the repository root on Windows with Python 3.9 or later, run:

~~~powershell
py scripts/records.py demo
~~~

On Linux use `python3 scripts/records.py demo`. This temporary exercise checks 20 synthetic CSVs, copies them, checks the restored files and deliberately changes one local copy to verify that the check fails. No Azure account is needed.

To keep a new sample dataset, use a fresh folder outside the repository:

~~~powershell
py scripts/records.py generate ../phoenix-sample
py scripts/records.py verify ../phoenix-sample/archive ../phoenix-sample/SHA256SUMS
~~~

The example schema uses synthetic IDs and integer balances in cents. Its checksums apply only to the generated files. Never substitute a newly generated manifest for the trusted pre-incident manifest.

## Optional Azure recovery

Use Bash, Python 3.9+ and an authenticated Azure CLI in an isolated lab. Check the active identity and subscription first. The source is protected-archive and the destination is financial-records in the same account. Provide an independently retained SHA256SUMS file with 20 bare filenames. The tool expects 50 data rows plus a header per file.

~~~bash
az account show --output table
bash scripts/restore.sh LAB_ACCOUNT /path/to/SHA256SUMS
~~~

The default mode downloads only the expected CSVs and verifies them locally. Reads may incur costs. The following optional command writes to Azure after checking the archive, checking for an empty destination and asking you to type the account name.

~~~bash
bash scripts/restore.sh LAB_ACCOUNT /path/to/SHA256SUMS --apply
~~~

Uploads use create-only conditions. The script downloads the restored files again and checks them against the trusted manifest. Transfers are sequential. A failure may leave a partial restoration. Inspect existing blobs before planning a retry. The script does not delete cloud data or restore metadata, tags or permissions.
