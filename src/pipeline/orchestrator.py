from __future__ import annotations

import json
from dataclasses import dataclass

from src.core.schemas import AnswerInput, ClaimVerdict, VerificationReport
from src.correction.corrector import CorrectionResult, correct_answer
from src.evidence.retriever import EvidenceRetriever, RetrievalResult, get_retriever
from src.metrics.calculator import VerificationMetrics, calculate_metrics
from src.pipeline.claim_extraction import extract_claims
from src.pipeline.classifier import ClaimClassifier, ClassificationResult, get_classifier
from src.report.generator import AuditReport, generate_audit_report


@dataclass
class PipelineResult:
    verification_report: VerificationReport
    metrics: VerificationMetrics
    correction: CorrectionResult
    audit_report: AuditReport
    retrieval_results: list[RetrievalResult]
    classification_results: list[ClassificationResult]


class VerificationPipeline:
    def __init__(
        self,
        retriever: EvidenceRetriever | None = None,
        classifier: ClaimClassifier | None = None,
        retriever_type: str = "local",
        classifier_type: str = "heuristic",
        **kwargs,
    ):
        self.retriever = retriever or get_retriever(retriever_type, **kwargs)
        self.classifier = classifier or get_classifier(classifier_type, **kwargs)

    def run(self, answer_input: AnswerInput) -> PipelineResult:
        claims = extract_claims(answer_input)

        retrieval_results = self.retriever.retrieve_batch(claims)
        evidence_map = {
            claim.id: result.evidence
            for claim, result in zip(claims, retrieval_results, strict=True)
        }
        all_evidence = [e for result in retrieval_results for e in result.evidence]

        classification_results = self.classifier.classify_batch(claims, evidence_map)
        verdicts = [
            ClaimVerdict(
                claim_id=claim.id,
                label=result.label,
                confidence=result.confidence,
                evidence_ids=result.evidence_ids,
                reasoning=result.reasoning,
                metadata=result.metadata,
            )
            for claim, result in zip(claims, classification_results, strict=True)
        ]

        verification_report = VerificationReport(
            answer_input=answer_input,
            claims=claims,
            evidence=all_evidence,
            verdicts=verdicts,
        )

        metrics = calculate_metrics(verification_report)
        verification_report.metrics = metrics.to_dict()

        correction = correct_answer(verification_report)
        verification_report.corrected_answer = correction.corrected_answer

        audit_report = generate_audit_report(verification_report, metrics, correction)

        return PipelineResult(
            verification_report=verification_report,
            metrics=metrics,
            correction=correction,
            audit_report=audit_report,
            retrieval_results=retrieval_results,
            classification_results=classification_results,
        )

    def run_from_dict(self, data: dict) -> PipelineResult:
        answer_input = AnswerInput.from_dict(data)
        return self.run(answer_input)

    def run_from_json(self, json_str: str) -> PipelineResult:
        return self.run_from_dict(json.loads(json_str))


def create_pipeline(**kwargs) -> VerificationPipeline:
    return VerificationPipeline(**kwargs)
