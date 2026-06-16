"""Start DeltaOps API + dashboard with Windows-friendly port handling."""
from __future__ import annotations

import json
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PORT = 8000
MAX_PORT = 8010


def port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def deltaops_health(port: int) -> dict | None:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as resp:
            data = json.loads(resp.read().decode())
            if data.get("service") == "DeltaOps":
                return data
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return None
    return None


def pick_port() -> int:
    existing = deltaops_health(DEFAULT_PORT)
    if existing:
        print(f"DeltaOps already running at http://localhost:{DEFAULT_PORT}")
        print(f"  status: {existing.get('status')}  version: {existing.get('version')}")
        print("Open the dashboard in your browser — no need to start again.")
        raise SystemExit(0)

    if not port_open(DEFAULT_PORT):
        return DEFAULT_PORT

    for port in range(DEFAULT_PORT + 1, MAX_PORT + 1):
        if not port_open(port):
            print(f"Port {DEFAULT_PORT} is busy — using {port} instead.")
            return port

    print(f"ERROR: No free port between {DEFAULT_PORT} and {MAX_PORT - 1}.")
    print("Close other servers or run:  python scripts/start_server.py --port 8011")
    raise SystemExit(1)


def main() -> None:
    port = DEFAULT_PORT
    if "--port" in sys.argv:
        idx = sys.argv.index("--port")
        port = int(sys.argv[idx + 1])
    else:
        port = pick_port()

    url = f"http://localhost:{port}"
    print(f"Starting DeltaOps at {url}")
    print("Press Ctrl+C to stop.")
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "api.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    ]
    raise SystemExit(subprocess.call(cmd, cwd=str(ROOT)))


if __name__ == "__main__":
    main()