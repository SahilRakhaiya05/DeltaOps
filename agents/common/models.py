"""Shared data models for DeltaOps."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ImpactedAutomation:
    automation_id: str
    name: str
    owner: str
    impact_reason: str
    risk_level: str
    recommended_patch_files: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "automation_id": self.automation_id,
            "name": self.name,
            "owner": self.owner,
            "impact_reason": self.impact_reason,
            "risk_level": self.risk_level,
            "recommended_patch_files": self.recommended_patch_files,
        }


@dataclass
class ImpactResult:
    case_domain: str
    policy_keywords_matched: list[str]
    impacted_automations: list[ImpactedAutomation]
    risk_score: int
    risk_level: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_domain": self.case_domain,
            "policy_keywords_matched": self.policy_keywords_matched,
            "impacted_automations": [a.to_dict() for a in self.impacted_automations],
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
        }


@dataclass
class ValidationScenarioResult:
    name: str
    passed: bool
    expected: dict[str, Any]
    actual: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "passed": self.passed,
            "expected": self.expected,
            "actual": self.actual,
        }


@dataclass
class ValidationReport:
    status: str
    total: int
    passed: int
    failed: int
    report_path: str
    scenarios: list[ValidationScenarioResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "report_path": self.report_path,
            "scenarios": [s.to_dict() for s in self.scenarios],
        }