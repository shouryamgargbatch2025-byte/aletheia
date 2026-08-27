from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass

from src.core.schemas import Claim, Evidence, VerdictLabel


@dataclass
class ClassificationResult:
    label: VerdictLabel
    confidence: float
    reasoning: str
    evidence_ids: list[str]
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class ClaimClassifier(ABC):
    @abstractmethod
    def classify(self, claim: Claim, evidence: list[Evidence]) -> ClassificationResult:
        pass

    @abstractmethod
    def classify_batch(
        self, claims: list[Claim], evidence_map: dict[str, list[Evidence]]
    ) -> list[ClassificationResult]:
        pass


class HeuristicClassifier(ClaimClassifier):
    """A deliberately conservative, offline classifier.

    It cannot establish truth beyond the supplied corpus.  It does, however,
    avoid treating generic lexical overlap as support when concrete details
    (names, dates, quantities, or opposing descriptors) disagree.
    """

    TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
    ENTITY_PATTERN = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b")
    NUMBER_PATTERN = re.compile(r"\b\d+(?:[.,]\d+)*\b")
    STOP_WORDS = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "the",
        "to",
        "was",
        "were",
        "with",
    }
    OPPOSITES = (
        ("high-level", "low-level"),
        ("interpreted", "compiled"),
        ("before", "after"),
        ("earlier", "later"),
        ("increase", "decrease"),
        ("increased", "decreased"),
    )
    CONTRADICTION_PATTERNS = [
        (r"\b(not|no|never|false|incorrect|wrong)\b", r"\b(true|correct|right|yes)\b"),
        (r"\b(before|earlier|preceded)\b", r"\b(after|later|followed)\b"),
        (r"\b(less|fewer|smaller|lower)\b", r"\b(more|greater|larger|higher)\b"),
        (
            r"\b(decrease|decreased|declined|fell|dropped)\b",
            r"\b(increase|increased|rose|grew|grown)\b",
        ),
    ]

    SUPPORT_PATTERNS = [
        (r"\b(is|are|was|were|has|have|had)\b", r"\b(is|are|was|were|has|have|had)\b"),
        (
            r"\b(created|invented|developed|founded|established)\b",
            r"\b(created|invented|developed|founded|established)\b",
        ),
    ]

    def __init__(self, confidence_threshold: float = 0.6):
        self.confidence_threshold = confidence_threshold

    def classify(self, claim: Claim, evidence: list[Evidence]) -> ClassificationResult:
        if not evidence:
            return ClassificationResult(
                label=VerdictLabel.UNVERIFIABLE,
                confidence=0.5,
                reasoning="No evidence retrieved for claim",
                evidence_ids=[],
                metadata={"evidence_count": 0},
            )

        claim_text = claim.text
        best_label = VerdictLabel.UNVERIFIABLE
        best_confidence = 0.0
        best_reasoning = ""
        best_evidence_ids = []

        for ev in evidence:
            label, confidence, reasoning = self._compare_claim_evidence(claim_text, ev.text)

            if confidence > best_confidence:
                best_confidence = confidence
                best_label = label
                best_reasoning = reasoning
                best_evidence_ids = [ev.id]

        if best_confidence < self.confidence_threshold:
            best_label = VerdictLabel.UNVERIFIABLE
            best_confidence = max(best_confidence, 0.4)
            best_reasoning = f"Low confidence ({best_confidence:.2f}) - insufficient evidence match"

        return ClassificationResult(
            label=best_label,
            confidence=best_confidence,
            reasoning=best_reasoning,
            evidence_ids=best_evidence_ids,
            metadata={"evidence_count": len(evidence), "threshold": self.confidence_threshold},
        )

    def _compare_claim_evidence(self, claim: str, evidence: str) -> tuple[VerdictLabel, float, str]:
        claim_lower = claim.lower()
        evidence_lower = evidence.lower()
        claim_words = self._content_words(claim)
        evidence_words = self._content_words(evidence)

        if not claim_words or not evidence_words:
            return VerdictLabel.UNVERIFIABLE, 0.0, "Empty claim or evidence"

        overlap = claim_words & evidence_words
        overlap_ratio = len(overlap) / len(claim_words)

        factual_conflict = self._find_factual_conflict(claim, evidence)
        if factual_conflict:
            return VerdictLabel.CONTRADICTED, 0.9, factual_conflict

        contradiction_score = self._check_contradiction(claim_lower, evidence_lower)
        if contradiction_score > 0.5:
            return (
                VerdictLabel.CONTRADICTED,
                contradiction_score,
                f"Contradiction detected (score: {contradiction_score:.2f})",
            )

        # Generic shared words are not evidence. Require substantial overlap of
        # meaningful words, or a matching named entity plus a shared relation.
        support_score = self._check_support(claim, evidence)
        if support_score > 0.5 or overlap_ratio >= 0.65:
            confidence = max(support_score, min(0.9, 0.45 + overlap_ratio))
            return (
                VerdictLabel.SUPPORTED,
                confidence,
                f"Supporting evidence found (content overlap: {overlap_ratio:.2f})",
            )

        return (
            VerdictLabel.UNVERIFIABLE,
            0.4,
            f"Insufficient evidence match (content overlap: {overlap_ratio:.2f})",
        )

    def _content_words(self, text: str) -> set[str]:
        return {
            token
            for token in self.TOKEN_PATTERN.findall(text.lower())
            if token not in self.STOP_WORDS and len(token) > 1
        }

    def _find_factual_conflict(self, claim: str, evidence: str) -> str | None:
        claim_lower, evidence_lower = claim.lower(), evidence.lower()

        for left, right in self.OPPOSITES:
            if (left in claim_lower and right in evidence_lower) or (
                right in claim_lower and left in evidence_lower
            ):
                return f"Conflicting descriptors: '{left}' and '{right}'"

        claim_numbers = set(self.NUMBER_PATTERN.findall(claim))
        evidence_numbers = set(self.NUMBER_PATTERN.findall(evidence))
        has_shared_subject = bool(self._entities(claim) & self._entities(evidence))
        if (
            claim_numbers
            and evidence_numbers
            and not (claim_numbers & evidence_numbers)
            and has_shared_subject
        ):
            return f"Conflicting numeric details: claim {sorted(claim_numbers)}, evidence {sorted(evidence_numbers)}"

        claim_entities = self._entities(claim)
        evidence_entities = self._entities(evidence)
        shared_entities = claim_entities & evidence_entities
        claim_specific = claim_entities - shared_entities
        evidence_specific = evidence_entities - shared_entities
        relation_words = {"created", "invented", "founded", "developed", "released", "born"}
        if (
            shared_entities
            and claim_specific
            and evidence_specific
            and relation_words & self._content_words(claim) & self._content_words(evidence)
        ):
            return "Conflicting named entities for the same relationship"
        return None

    def _entities(self, text: str) -> set[str]:
        return {entity.lower() for entity in self.ENTITY_PATTERN.findall(text)}

    def _check_contradiction(self, claim: str, evidence: str) -> float:
        for neg_pattern, pos_pattern in self.CONTRADICTION_PATTERNS:
            if re.search(neg_pattern, claim) and re.search(pos_pattern, evidence):
                return 0.7
            if re.search(pos_pattern, claim) and re.search(neg_pattern, evidence):
                return 0.7
        return 0.0

    def _check_support(self, claim: str, evidence: str) -> float:
        for pattern1, pattern2 in self.SUPPORT_PATTERNS:
            if re.search(pattern1, claim) and re.search(pattern2, evidence):
                claim_entities = self._entities(claim)
                evidence_entities = self._entities(evidence)
                if claim_entities & evidence_entities:
                    return 0.8
        return 0.0

    def classify_batch(
        self, claims: list[Claim], evidence_map: dict[str, list[Evidence]]
    ) -> list[ClassificationResult]:
        return [self.classify(claim, evidence_map.get(claim.id, [])) for claim in claims]


class LLMClassifier(ClaimClassifier):
    def __init__(self, model_name: str = "mock", api_key: str | None = None):
        self.model_name = model_name
        self.api_key = api_key
        self._fallback = HeuristicClassifier()

    def classify(self, claim: Claim, evidence: list[Evidence]) -> ClassificationResult:
        if self.api_key:
            return self._call_llm(claim, evidence)
        return self._fallback.classify(claim, evidence)

    def _call_llm(self, claim: Claim, evidence: list[Evidence]) -> ClassificationResult:
        return self._fallback.classify(claim, evidence)

    def classify_batch(
        self, claims: list[Claim], evidence_map: dict[str, list[Evidence]]
    ) -> list[ClassificationResult]:
        return [self.classify(claim, evidence_map.get(claim.id, [])) for claim in claims]


def get_classifier(classifier_type: str = "heuristic", **kwargs) -> ClaimClassifier:
    if classifier_type == "heuristic":
        return HeuristicClassifier(kwargs.get("confidence_threshold", 0.6))
    if classifier_type == "llm":
        return LLMClassifier(kwargs.get("model_name", "mock"), kwargs.get("api_key"))
    raise ValueError(f"Unknown classifier type: {classifier_type}")
