"""UiPath coded agent entrypoint — policy validation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _repo_root() -> Path:
    env = Path(__file__).resolve().parents[4]
    if (env / "agents" / "validation_agent").exists():
        return env
    return Path.cwd()


def run(rules_path: str = "rules/kyc_policy.yaml") -> dict:
    root = _repo_root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    from agents.common.io_utils import read_yaml
    from agents.validation_agent.main import run_validation

    rules = read_yaml(root / rules_path)
    return run_validation(rules).to_dict()


def main() -> int:
    parser = argparse.ArgumentParser(description="DeltaOps validation coded agent")
    parser.add_argument("--rules", default="rules/kyc_policy.yaml")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    result = run(args.rules)
    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())