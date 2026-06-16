You are the Coding Patch Agent for DeltaOps, a UiPath AgentHack Maestro Case project.

A new banking KYC policy says:
- Customers with monthly transaction volume above INR 1,000,000 must route to enhanced KYC.
- Customers with high-risk country exposure must route to enhanced KYC.
- Missing required documents must create an exception.
- Low-risk customers should continue normal onboarding.

Please:
1. Inspect the repository.
2. Update rules/kyc_policy.yaml.
3. Update agents/validation_agent/main.py only if needed.
4. Add or update tests/test_kyc_policy.py.
5. Run pytest.
6. Write outputs/codex_patch_summary.md with files changed, tests run, and result.
7. If UiPath CLI and skills are available, validate/package the UiPath project or document why it was skipped.