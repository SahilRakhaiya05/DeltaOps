"""Pack DeltaOps solution using UiPath CLI."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.uipath_cli import resolve_uip
SOLUTION = ROOT / "uipath" / "solution" / "DeltaOps"
OUT = ROOT / "outputs" / "solution-pack"


def main() -> int:
    uip = resolve_uip()
    if not uip:
        print("uip not found — run: npm install -g @uipath/cli")
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [uip, "solution", "pack", ".", str(OUT), "--name", "DeltaOps", "--version", "2.0.0"],
        cwd=str(SOLUTION),
    )
    if result.returncode == 0:
        print(f"Packed: {OUT / 'DeltaOps_2.0.0.zip'}")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())