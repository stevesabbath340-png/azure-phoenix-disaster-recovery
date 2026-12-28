#!/usr/bin/env bash
# Reconstructed INC-002 procedure. Run in an isolated lab with a trusted manifest.
set -euo pipefail
account=${1:?Usage: bash restore.sh ACCOUNT SHA256SUMS [--apply]}
manifest=${2:?Missing trusted SHA256SUMS}
mode=${3:---check}
[[ $account =~ ^[a-z0-9]{3,24}$ && -f $manifest && $# -le 3 ]] || exit 2
[[ $mode == --check || $mode == --apply ]] || exit 2
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
opts=(--account-name "$account" --auth-mode login --only-show-errors)
destination=financial-records
download_set() {
    mkdir "$2"
    for name in meridian-{01..20}.csv; do
        az storage blob download "${opts[@]}" --container-name "$1" \
            --name "$name" --file "$2/$name" --output none
    done
    python3 "$here/records.py" verify "$2" "$manifest"
}
echo "Reading protected-archive in $account"
download_set protected-archive "$work/source"
if [[ $mode == --check ]]; then
    echo "Archive checks passed. No Azure writes requested."
    exit 0
fi
count=$(az storage blob list "${opts[@]}" --container-name "$destination" \
    --num-results 1 --query 'length(@)' --output tsv)
[[ $count == 0 ]] || { echo "Stopped. Destination must be empty." >&2; exit 1; }
read -r -p "Type $account to restore 20 files into $destination: " answer
[[ $answer == "$account" ]] || exit 1
for name in meridian-{01..20}.csv; do
    az storage blob upload "${opts[@]}" --container-name "$destination" \
        --name "$name" --file "$work/source/$name" --overwrite false \
        --if-none-match '*' --output none
done
download_set "$destination" "$work/verified"
echo "INC-002 | All 20 restored files matched the baseline."
