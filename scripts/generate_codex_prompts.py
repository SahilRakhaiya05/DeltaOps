"""Generate per-domain Codex patch prompts from domain registry."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.domain_registry import DOMAIN_CONFIG  # noqa: E402

DOMAINS_DIR = ROOT / "codex_prompts" / "domains"
MANIFEST = ROOT / "codex_prompts" / "prompts.json"

TEMPLATE = """You are the Coding Patch Agent for **DeltaOps** (UiPath AgentHack 2026 — Maestro Case).

**Domain:** {display_name} (`{domain_id}`)
**Policy sample:** `{demo_policy}`

## Policy change context

Read the demo policy file and apply its requirements to the automation rules.

## Your tasks

1. Read `AGENTS.md` and `codex_prompts/CODEX_MASTER.md`.
2. Inspect `{rules_file}` and `{test_hint}`.
3. Update `{rules_file}` to match the policy change.
4. Update `agents/validation_agent/validators.py` only if the domain evaluator needs changes.
5. Add or update tests under `tests/` for this domain.
6. Run: `python -m pytest -q tests/test_universal_domains.py tests/test_kyc_policy.py -k "{domain_id}"` (or full suite).
7. Write `outputs/codex_patch_summary.md` with files changed, test command, and result.
8. If `uip` CLI is available: `uip skills list` and `python scripts/validate_solution.py`. Otherwise document the skip honestly.

## Allowed directories

- `rules/`
- `tests/`
- `agents/validation_agent/`
- `agents/impact_agent/` (only if impact keywords change)
- `outputs/`

## UiPath skills (install first)

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent codex --local
```

Do not modify secrets, `.uipath/`, or production credentials.
"""


def main() -> int:
    DOMAINS_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict = {
        "version": "2.1.0",
        "project": "DeltaOps",
        "master": "codex_prompts/CODEX_MASTER.md",
        "start": "codex_prompts/START_HERE.md",
        "prompts": [],
    }

    for domain_id, cfg in DOMAIN_CONFIG.items():
        test_hint = cfg.get("test_file", "tests/test_universal_domains.py")
        content = TEMPLATE.format(
            display_name=cfg["display_name"],
            domain_id=domain_id,
            demo_policy=cfg["demo_policy"],
            rules_file=cfg["rules_file"],
            test_hint=test_hint,
        )
        path = DOMAINS_DIR / f"{domain_id}.md"
        path.write_text(content, encoding="utf-8")
        manifest["prompts"].append({
            "id": domain_id,
            "name": f"Patch {cfg['display_name']}",
            "file": str(path.relative_to(ROOT)).replace("\\", "/"),
            "domain": domain_id,
            "rules_file": cfg["rules_file"],
            "demo_policy": cfg["demo_policy"],
            "icon": cfg.get("icon", ""),
        })

    manifest["prompts"].extend([
        {"id": "patch_kyc", "name": "Patch KYC (primary demo)", "file": "codex_prompts/PATCH_KYC_POLICY.md", "domain": "banking_kyc"},
        {"id": "build_maestro", "name": "Build Maestro Case", "file": "codex_prompts/BUILD_MAESTRO_CASE.md"},
        {"id": "deploy_solution", "name": "Deploy Solution", "file": "codex_prompts/DEPLOY_SOLUTION.md"},
        {"id": "verify_submission", "name": "Verify Submission", "file": "codex_prompts/VERIFY_SUBMISSION.md"},
        {"id": "run_full_demo", "name": "Run Full Demo", "file": "codex_prompts/RUN_FULL_DEMO.md"},
        {"id": "evidence_capture", "name": "Capture Evidence", "file": "codex_prompts/EVIDENCE_CAPTURE.md"},
    ])

    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(DOMAIN_CONFIG)} domain prompts → {DOMAINS_DIR}")
    print(f"Manifest → {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())