from __future__ import annotations

from dataclasses import dataclass

from src.core.schemas import VerificationReport
from src.correction.corrector import CorrectionResult
from src.metrics.calculator import VerificationMetrics


@dataclass
class AuditReport:
    verification_report: VerificationReport
    metrics: VerificationMetrics
    correction: CorrectionResult
    summary: str
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> dict:
        return {
            "verification_report": self.verification_report.to_dict(),
            "metrics": self.metrics.to_dict(),
            "correction": {
                "corrected_answer": self.correction.corrected_answer,
                "corrections": self.correction.corrections,
                "metadata": self.correction.metadata,
            },
            "summary": self.summary,
            "metadata": self.metadata,
        }

    def to_json(self) -> str:
        import json
        return json.dumps(self.to_dict(), indent=2)


class ReportGenerator:
    def __init__(self, include_raw_report: bool = True):
        self.include_raw_report = include_raw_report

    def generate(self, verification_report: VerificationReport, metrics: VerificationMetrics, correction: CorrectionResult) -> AuditReport:
        summary = self._generate_summary(verification_report, metrics, correction)

        return AuditReport(
            verification_report=verification_report,
            metrics=metrics,
            correction=correction,
            summary=summary,
            metadata={
                "generator_version": "1.0",
                "include_raw_report": self.include_raw_report,
            },
        )

    def _generate_summary(self, report: VerificationReport, metrics: VerificationMetrics, correction: CorrectionResult) -> str:
        lines = [
            f"Verification Summary for: {report.answer_input.question[:100]}",
            "",
            f"Claims Analyzed: {metrics.total_claims}",
            f"  Supported: {metrics.supported_claims} ({metrics.supported_ratio:.1%})",
            f"  Contradicted: {metrics.contradicted_claims} ({metrics.contradicted_ratio:.1%})",
            f"  Unverifiable: {metrics.unverifiable_claims} ({metrics.unverifiable_ratio:.1%})",
            "",
            f"Average Confidence: {metrics.average_confidence:.2f}",
            f"Hallucination Rate: {metrics.hallucination_rate:.1%}",
            f"Integrity Score: {metrics.integrity_score:.1%}",
            "",
            f"Corrections Made: {len(correction.corrections)}",
        ]

        if correction.corrections:
            lines.append("")
            lines.append("Corrections:")
            for corr in correction.corrections:
                lines.append(f"  - Claim {corr['claim_id']}: {corr['verdict']} -> {corr['corrected'][:80]}")

        return "\n".join(lines)


def generate_audit_report(verification_report: VerificationReport, metrics: VerificationMetrics, correction: CorrectionResult, **kwargs) -> AuditReport:
    generator = ReportGenerator(**kwargs)
    return generator.generate(verification_report, metrics, correction)
