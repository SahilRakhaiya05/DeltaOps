"""Audit evidence pack generator for DeltaOps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from agents.common.io_utils import read_text, write_text


def generate_audit_pack(
    policy_text: str,
    impact_result: dict[str, Any],
    test_report: dict[str, Any],
    patch_summary: str = "",
    approval_decision: str | None = None,
    deployment_status: str = "Staged (mock)",
) -> str:
    """Build markdown audit evidence pack from case artifacts."""
    automations = impact_result.get("impacted_automations", [])
    automation_lines = "\n".join(
        f"- **{a['name']}** ({a['automation_id']}): {a['impact_reason']}"
        for a in automations
    ) or "- None identified"

    risk_route = "human_review_required" if impact_result.get("risk_level") in ("High", "Critical") else "auto_stage"

    sections = [
        "# DeltaOps — Audit Evidence Pack",
        "",
        "## 1. Case Summary",
        "",
        f"- **Domain:** {impact_result.get('case_domain', 'unknown')}",
        f"- **Risk Level:** {impact_result.get('risk_level', 'unknown')} (score {impact_result.get('risk_score', 0)})",
        f"- **Impacted Automations:** {len(automations)}",
        "",
        "## 2. Source Policy",
        "",
        "```text",
        policy_text.strip(),
        "```",
        "",
        "## 3. Policy Keywords Matched",
        "",
        ", ".join(impact_result.get("policy_keywords_matched", [])) or "None",
        "",
        "## 4. Impacted Automations",
        "",
        automation_lines,
        "",
        "## 5. Patch Summary",
        "",
        patch_summary.strip() or "_Patch applied via coding agent (see outputs/codex_patch_summary.md)._",
        "",
        "## 6. Validation Result",
        "",
        f"- **Status:** {test_report.get('status', 'Unknown')}",
        f"- **Passed:** {test_report.get('passed', 0)}/{test_report.get('total', 0)}",
        f"- **Report:** {test_report.get('report_path', 'outputs/test_report.json')}",
        "",
        "## 7. Risk Decision",
        "",
        f"- **Route:** `{risk_route}`",
        f"- **Reason:** Regulated customer-facing KYC automation changed; "
        f"{'compliance approval required before staging.' if risk_route == 'human_review_required' else 'auto-staging permitted.'}",
        "",
        "## 8. Human Approval Record",
        "",
        approval_decision or "_Pending — high-risk case requires Compliance Lead approval._",
        "",
        "## 9. Deployment Status",
        "",
        deployment_status,
        "",
        "## 10. Final Recommendation",
        "",
        "Proceed to staging deployment after validation passes and required approvals are recorded. "
        "Retain this evidence pack for internal audit and change-management traceability.",
        "",
    ]
    return "\n".join(sections)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate audit evidence pack.")
    parser.add_argument(
        "--policy",
        default="sample_data/policy_change_examples/kyc_policy_update.txt",
    )
    parser.add_argument(
        "--impact",
        default="outputs/impact_result.json",
    )
    parser.add_argument(
        "--test-report",
        default="outputs/test_report.json",
    )
    parser.add_argument(
        "--patch-summary",
        default="outputs/codex_patch_summary.md",
    )
    parser.add_argument(
        "--out",
        default="outputs/audit_evidence_pack.md",
    )
    args = parser.parse_args()

    policy_text = read_text(Path(args.policy))
    impact_result = json.loads(Path(args.impact).read_text(encoding="utf-8"))
    test_report = json.loads(Path(args.test_report).read_text(encoding="utf-8"))

    patch_path = Path(args.patch_summary)
    patch_summary = patch_path.read_text(encoding="utf-8") if patch_path.exists() else ""

    content = generate_audit_pack(policy_text, impact_result, test_report, patch_summary)
    write_text(Path(args.out), content)
    print(f"Audit pack written to {args.out}")


if __name__ == "__main__":
    main()