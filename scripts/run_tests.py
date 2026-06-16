"""Cross-platform test runner — clean exit code on Windows (no stderr false-failures)."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    env = os.environ.copy()
    env["PYTHONWARNINGS"] = "ignore"
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "0"
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:pytest_asyncio"],
        cwd=str(ROOT),
        env=env,
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())