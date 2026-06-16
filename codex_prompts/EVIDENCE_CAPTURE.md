# Evidence Capture — Coding Agent Demo

Capture these artifacts for Devpost and judging (bonus points).

## Required captures

| # | What | Save as |
|---|---|---|
| 1 | Codex prompt visible on screen | Video frame 1:45–2:00 |
| 2 | Codex editing rules/tests | Video frame 2:00–2:30 |
| 3 | pytest passing | Video frame 2:30–2:50 |
| 4 | Terminal screenshot | `docs/codex_terminal_screenshot.png` |
| 5 | Git diff (optional) | `docs/codex_diff.patch` |

## Auto-generated evidence

```bash
python scripts/codex_workflow.py --case-id DOP-2026-001 --prompt-id patch_kyc
python scripts/verify_uipath_cli.py
```

Produces:
- `outputs/DOP-2026-001/codex_workflow.json`
- `outputs/DOP-2026-001/uipath_coding_agent_workflow.json`
- `outputs/uipath_cli_status.json`

## Honesty rule

If `uip login` is unavailable, state it in `outputs/codex_patch_summary.md`. Local pytest + file patches are still valid coding-agent evidence.