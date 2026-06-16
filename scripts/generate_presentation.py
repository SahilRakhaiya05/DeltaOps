"""Generate AgentHack submission presentation deck."""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "DeltaOps_Presentation.pptx"

SLIDES = [
    ("DeltaOps", "Universal Enterprise Change-Remediation\nUiPath AgentHack 2026 — Track 1: Maestro Case"),
    ("The Problem", "Policies, regulations, and SOPs change faster than automations.\nManual remediation is slow, error-prone, and hard to audit."),
    ("Our Solution", "Change intake → Maestro Case → agents → Codex patch → validation → human approval → staging → audit pack"),
    ("Business Impact", "Compliance ops + Automation COE\n8 domains: KYC, credit, procurement, HR, tax, insurance, healthcare, security"),
    ("Architecture", "Maestro Case: 9 stages + CMMN rules + secondary stages\nAgent Builder + Coded Agents + API Workflows\nCodex/Cursor with uip skills"),
    ("Demo Scenario", "Banking KYC policy update\nThreshold: INR 1,000,000\nImpacted: CustomerOnboardingBot, KYC_Agent\nRisk: High → human approval"),
    ("UiPath Components", "Maestro Case | Agent Builder | API Workflows\nCoded Agents | Data Fabric | Action Center\nUiPath for Coding Agents (Codex/Cursor)"),
    ("Coding Agents (Bonus)", "14 Codex prompts | npm run codex:workflow\nPatches rules + pytest proof\nEvidence in docs/coding_agent_evidence.md"),
    ("Humans in the Loop", "Exception-only governance\nCompliance Lead approval for high risk\nApprove | Reject | Escalate"),
    ("Results", "77 tests passing | Full audit pack\nEnd-to-end case < 1 minute locally\nCloud import playbook included"),
    ("Thank You", "DeltaOps — Change → patch → proof\nGitHub: (your repo URL)"),
]


def add_slide(prs: Presentation, title: str, body: str) -> None:
    layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = title
    tf = slide.placeholders[1].text_frame
    tf.clear()
    for i, line in enumerate(body.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(20)


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    for title, body in SLIDES:
        add_slide(prs, title, body)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT))
    print(f"Presentation saved: {OUT}")


if __name__ == "__main__":
    main()