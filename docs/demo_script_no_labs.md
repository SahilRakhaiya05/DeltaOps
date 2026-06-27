# 5-Minute Demo Script — No Labs Access (Judge-Ready)

**Track 1: Maestro Case** | Record locally | Deadline: June 29, 2026

> Say once at start: *"Full Automation Cloud import playbook is in the repo. This demo runs the same lifecycle locally via our API Workflow bridge."*

## 0:00–0:25 — Problem

"Policies change weekly. Automations don't. Compliance teams manually patch bots, write tests, chase approvals, and assemble audit packs."

## 0:25–0:55 — Dashboard + trigger

```bash
npm run start
# http://localhost:8000
```

- Click **Trigger KYC Policy Case** or run `python -m agents.case_runner.main`
- Show case `DOP-2026-001` on dashboard

## 0:55–1:30 — Agents + impact

- Open case detail: obligations (INR 1M threshold, high-risk country)
- Impacted: `CustomerOnboardingBot`, `KYC_Agent`
- Risk score 65 → High

## 1:30–2:35 — Codex patch (BONUS)

- Open **Codex** tab — show 14 prompts
- Screen: `codex_prompts/PATCH_KYC_POLICY.md` in Codex
- Codex edits `rules/kyc_policy.yaml`
- Terminal: `npm run codex:workflow` or `python -m pytest -q`

## 2:35–3:10 — Validation + Maestro design

- Show `outputs/test_report.json`
- Open `uipath/maestro/caseplan.json` — 9 stages, CMMN rules, 3 secondary stages
- Mention Agent Builder prompts + API Workflows + coded agents

## 3:10–3:50 — Human review

- Dashboard → **Review** on high-risk case
- Approve staging → case progresses

## 3:50–4:25 — Deploy + audit

- `outputs/deployment_status.json`
- `outputs/audit_evidence_pack.md`
- Status: **Closed**

## 4:25–4:50 — Platform map

Quick slide or browser tab:
- `docs/AGENTHACK_RESOURCES_MAP.md`
- `uip skills install` + 6 UiPath skills

## 4:50–5:00 — Close

"DeltaOps — from policy change to tested patch with governed audit trail. Clone, `npm run setup`, run in 2 minutes."

## Devpost video requirements ✓

- [x] < 5 minutes
- [x] Solution running on device
- [x] Architecture + human role
- [x] Coding agent visible (1:30–2:35)