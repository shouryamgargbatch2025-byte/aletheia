from __future__ import annotations

from dataclasses import dataclass

from src.core.schemas import VerdictLabel, VerificationReport


@dataclass
class VerificationMetrics:
    total_claims: int
    supported_claims: int
    contradicted_claims: int
    unverifiable_claims: int
    supported_ratio: float
    contradicted_ratio: float
    unverifiable_ratio: float
    average_confidence: float
    hallucination_rate: float
    integrity_score: float
    claim_level_metrics: dict = None

    def __post_init__(self):
        if self.claim_level_metrics is None:
            self.claim_level_metrics = {}

    def to_dict(self) -> dict:
        return {
            "total_claims": self.total_claims,
            "supported_claims": self.supported_claims,
            "contradicted_claims": self.contradicted_claims,
            "unverifiable_claims": self.unverifiable_claims,
            "supported_ratio": self.supported_ratio,
            "contradicted_ratio": self.contradicted_ratio,
            "unverifiable_ratio": self.unverifiable_ratio,
            "average_confidence": self.average_confidence,
            "hallucination_rate": self.hallucination_rate,
            "integrity_score": self.integrity_score,
            "claim_level_metrics": self.claim_level_metrics,
        }


class MetricsCalculator:
    def __init__(self, hallucination_weight: float = 1.0, unverifiable_weight: float = 0.5):
        self.hallucination_weight = hallucination_weight
        self.unverifiable_weight = unverifiable_weight

    def calculate(self, report: VerificationReport) -> VerificationMetrics:
        verdicts = report.verdicts
        total = len(verdicts)

        if total == 0:
            return VerificationMetrics(
                total_claims=0,
                supported_claims=0,
                contradicted_claims=0,
                unverifiable_claims=0,
                supported_ratio=0.0,
                contradicted_ratio=0.0,
                unverifiable_ratio=0.0,
                average_confidence=0.0,
                hallucination_rate=0.0,
                integrity_score=1.0,
            )

        supported = sum(1 for v in verdicts if v.label == VerdictLabel.SUPPORTED)
        contradicted = sum(1 for v in verdicts if v.label == VerdictLabel.CONTRADICTED)
        unverifiable = sum(1 for v in verdicts if v.label == VerdictLabel.UNVERIFIABLE)

        avg_confidence = sum(v.confidence for v in verdicts) / total

        hallucination_rate = (contradicted * self.hallucination_weight + unverifiable * self.unverifiable_weight) / total
        integrity_score = 1.0 - hallucination_rate

        claim_level = {}
        for v in verdicts:
            claim_level[v.claim_id] = {
                "label": v.label.value,
                "confidence": v.confidence,
                "evidence_count": len(v.evidence_ids),
            }

        return VerificationMetrics(
            total_claims=total,
            supported_claims=supported,
            contradicted_claims=contradicted,
            unverifiable_claims=unverifiable,
            supported_ratio=supported / total,
            contradicted_ratio=contradicted / total,
            unverifiable_ratio=unverifiable / total,
            average_confidence=avg_confidence,
            hallucination_rate=hallucination_rate,
            integrity_score=integrity_score,
            claim_level_metrics=claim_level,
        )


def calculate_metrics(report: VerificationReport, **kwargs) -> VerificationMetrics:
    calculator = MetricsCalculator(**kwargs)
    return calculator.calculate(report)
