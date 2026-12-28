"""Offline PHOENIX fixtures and checksum verification. Python 3.9+."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import shutil
import tempfile

NAMES = [f"meridian-{i:02}.csv" for i in range(1, 21)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(root):
    root.mkdir()
    data = root / "archive"
    data.mkdir()
    with (root / "SHA256SUMS").open("w", encoding="ascii", newline="") as manifest:
        for index, name in enumerate(NAMES):
            with (data / name).open("w", encoding="utf-8", newline="") as out:
                writer = csv.writer(out, lineterminator="\n")
                writer.writerow(["client_id", "balance_zar_cents"])
                for row in range(50):
                    number = index * 50 + row + 1
                    writer.writerow([f"TEST-{number:04}", number * 7919 % 1000000])
            manifest.write(f"{digest(data / name)}  {name}\n")


def verify(folder, manifest):
    expected = {}
    for line in manifest.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](meridian-[0-9]{2}\.csv)", line)
        if not match or match[2] in expected:
            raise ValueError("Invalid or duplicate manifest entry")
        expected[match[2]] = match[1]
    if set(expected) != set(NAMES) or {p.name for p in folder.iterdir()} != set(NAMES):
        raise ValueError("Expected exactly meridian-01.csv through meridian-20.csv")
    for name in NAMES:
        path = folder / name
        if path.is_symlink() or not path.is_file() or digest(path) != expected[name]:
            raise ValueError(f"Integrity check failed for {name}")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            if sum(1 for _ in csv.DictReader(stream)) != 50:
                raise ValueError(f"Expected 50 data rows in {name}")
    print("PASS | 20 SHA-256 matches | 1,000 data rows")


def demo():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "fixture"
        generate(root)
        archive, manifest = root / "archive", root / "SHA256SUMS"
        print("Offline simulation | archive")
        verify(archive, manifest)
        restored = shutil.copytree(archive, root / "restored")
        print("Restored copy")
        verify(restored, manifest)
        (restored / NAMES[0]).write_bytes(b"simulated corruption")
        try:
            verify(restored, manifest)
        except ValueError as error:
            print("PASS | rejected altered copy |", error)
        else:
            raise RuntimeError("Corruption was missed")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    commands.add_parser("demo")
    commands.add_parser("generate").add_argument("folder", type=Path)
    check = commands.add_parser("verify")
    check.add_argument("folder", type=Path)
    check.add_argument("manifest", type=Path)
    args = cli.parse_args()
    if args.action == "demo":
        demo()
    elif args.action == "generate":
        generate(args.folder)
    else:
        verify(args.folder, args.manifest)
