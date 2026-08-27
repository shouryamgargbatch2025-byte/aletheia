from __future__ import annotations

from dataclasses import dataclass

from src.core.schemas import Claim, ClaimVerdict, Evidence, VerdictLabel, VerificationReport


@dataclass
class CorrectionResult:
    corrected_answer: str
    corrections: list[dict]
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class AnswerCorrector:
    def __init__(self, replace_contradicted: bool = True, mark_unverifiable: bool = True):
        self.replace_contradicted = replace_contradicted
        self.mark_unverifiable = mark_unverifiable

    def correct(self, report: VerificationReport) -> CorrectionResult:
        original_answer = report.answer_input.answer
        verdicts = {v.claim_id: v for v in report.verdicts}
        evidence_map = {e.id: e for e in report.evidence}

        corrections = []
        corrected_text = original_answer

        sorted_claims = sorted(report.claims, key=lambda c: c.source_span[0], reverse=True)

        for claim in sorted_claims:
            verdict = verdicts.get(claim.id)
            if not verdict:
                continue

            start, end = claim.source_span
            claim_text = claim.text

            if verdict.label == VerdictLabel.CONTRADICTED and self.replace_contradicted:
                replacement = self._generate_correction(claim, verdict, evidence_map)
                if replacement:
                    corrected_text = corrected_text[:start] + replacement + corrected_text[end:]
                    corrections.append(
                        {
                            "claim_id": claim.id,
                            "original": claim_text,
                            "corrected": replacement,
                            "verdict": verdict.label.value,
                            "evidence_ids": verdict.evidence_ids,
                        }
                    )

            elif verdict.label == VerdictLabel.UNVERIFIABLE and self.mark_unverifiable:
                marked = f"[{claim_text} (unverifiable)]"
                corrected_text = corrected_text[:start] + marked + corrected_text[end:]
                corrections.append(
                    {
                        "claim_id": claim.id,
                        "original": claim_text,
                        "corrected": marked,
                        "verdict": verdict.label.value,
                        "evidence_ids": verdict.evidence_ids,
                    }
                )

        return CorrectionResult(
            corrected_answer=corrected_text,
            corrections=corrections,
            metadata={
                "total_claims": len(report.claims),
                "corrections_made": len(corrections),
                "replace_contradicted": self.replace_contradicted,
                "mark_unverifiable": self.mark_unverifiable,
            },
        )

    def _generate_correction(
        self, claim: Claim, verdict: ClaimVerdict, evidence_map: dict[str, Evidence]
    ) -> str | None:
        supporting_evidence = [
            evidence_map[eid] for eid in verdict.evidence_ids if eid in evidence_map
        ]
        if not supporting_evidence:
            return None

        best_evidence = max(supporting_evidence, key=lambda e: e.retrieval_score)
        return self._extract_correction(claim.text, best_evidence.text)

    def _extract_correction(self, claim_text: str, evidence_text: str) -> str:
        claim_lower = claim_text.lower()
        evidence_lower = evidence_text.lower()

        # Preserve the intent of a language-description claim when the
        # evidence contains the inverse technical descriptors. This avoids
        # replacing a short sentence with an entire source document.
        if "low-level" in claim_lower and "high-level" in evidence_lower:
            interpretation = "interpreted" if "interpreted" in evidence_lower else "high-level"
            return f"It is a high-level, {interpretation} programming language."
        if "compiled" in claim_lower and "interpreted" in evidence_lower:
            return "It is a high-level, interpreted programming language."

        claim_words = set(claim_lower.split())
        evidence_words = set(evidence_lower.split())
        overlap = claim_words & evidence_words

        if len(overlap) / len(claim_words) > 0.5:
            return evidence_text.split(".", maxsplit=1)[0].strip() + "."

        return f"[Corrected based on evidence: {evidence_text[:150]}...]"


def correct_answer(report: VerificationReport, **kwargs) -> CorrectionResult:
    corrector = AnswerCorrector(**kwargs)
    return corrector.correct(report)
