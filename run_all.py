"""Reproduce all plots and tables from the original Bath archive."""
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "bath_data.zip"
EXPECTED_SHA256 = "276f4fa50947496891b4937ef1a25ac6fb0e8df81f2db6613bed2e89ba7ce823"

def main():
    if not DATA.is_file():
        raise SystemExit("Missing data/bath_data.zip. Download the original archive using the README.")
    with DATA.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != EXPECTED_SHA256:
        raise SystemExit("Archive digest differs from the verified source; inspect the download before analysis.")
    for script, *args in [
        ("audit.py", "data/bath_data.zip"),
        ("qc_cd.py",),
        ("normalize_cd.py",),
        ("estimate_midpoints.py",),
        ("analyze_dsc.py",),
        ("analyze_tga.py",),
    ]:
        print(f"\n--- {script} ---", flush=True)
        subprocess.run([sys.executable, script, *args], cwd=ROOT, check=True)
    print("\nAll analysis steps completed.")

if __name__ == "__main__":
    main()
