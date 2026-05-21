"""Pytest configuration — ensures project root is on sys.path."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODED_AGENTS_SRC = ROOT / "uipath" / "coded-agents" / "src"
for path in (ROOT, CODED_AGENTS_SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))