You are building the UiPath Maestro Case for DeltaOps using the uipath-maestro-case skill.

Prerequisites:
```bash
npm install -g @uipath/cli
uip login
uip skills install --agent codex --local
```

Tasks:
1. Read `uipath/maestro/caseplan.json` and validate all 9 stages.
2. Read `FULL_SYSTEM_DESIGN_PRD.md` section 12 (Maestro Case Configuration).
3. Ensure API Workflow bindings point to `POST /impact`, `/validate`, `/deploy`.
4. Verify human task fields match `core/case_engine.py` human_task structure.
5. If caseplan needs fixes, update `uipath/maestro/caseplan.json` only.
6. Run `python scripts/validate_solution.py`.
7. Document changes in `outputs/codex_patch_summary.md`.

Do not invent UiPath Cloud URLs. Use placeholder `${DELTAOPS_API_URL}` for API bridge.