"""UiPath coded agent entrypoint — impact mapping."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _repo_root() -> Path:
    env = Path(__file__).resolve().parents[4]
    if (env / "agents" / "impact_agent").exists():
        return env
    return Path.cwd()


def run(raw_text: str, domain: str | None = None) -> dict:
    root = _repo_root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    from agents.common.io_utils import read_csv
    from agents.impact_agent.main import map_impact

    processes = read_csv(root / "sample_data/process_inventory.csv")
    automations = read_csv(root / "sample_data/automation_catalog.csv")
    result = map_impact(raw_text, processes, automations)
    payload = result.to_dict()
    if domain:
        payload["domain_override"] = domain
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="DeltaOps impact coded agent")
    parser.add_argument("--policy", required=True, help="Policy change text or file path")
    parser.add_argument("--domain", default=None)
    parser.add_argument("--out", default=None, help="Optional JSON output path")
    args = parser.parse_args()

    policy_path = Path(args.policy)
    raw_text = policy_path.read_text(encoding="utf-8") if policy_path.exists() else args.policy
    result = run(raw_text, args.domain)

    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())