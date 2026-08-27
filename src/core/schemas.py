from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum


class VerdictLabel(str, Enum):
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    UNVERIFIABLE = "unverifiable"


@dataclass
class AnswerInput:
    question: str
    answer: str
    context: str | None = None
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "answer": self.answer,
            "context": self.context,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> AnswerInput:
        return cls(
            question=data["question"],
            answer=data["answer"],
            context=data.get("context"),
            metadata=data.get("metadata", {}),
        )


@dataclass
class Claim:
    id: str
    text: str
    source_span: tuple[int, int]
    claim_type: str = "factual"
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "text": self.text,
            "source_span": list(self.source_span),
            "claim_type": self.claim_type,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Claim:
        return cls(
            id=data["id"],
            text=data["text"],
            source_span=tuple(data["source_span"]),
            claim_type=data.get("claim_type", "factual"),
            metadata=data.get("metadata", {}),
        )


@dataclass
class Evidence:
    id: str
    text: str
    source: str
    doc_id: str | None = None
    span: tuple[int, int] | None = None
    metadata: dict = field(default_factory=dict)
    retrieval_score: float = 1.0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "text": self.text,
            "source": self.source,
            "doc_id": self.doc_id,
            "span": list(self.span) if self.span else None,
            "metadata": self.metadata,
            "retrieval_score": self.retrieval_score,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Evidence:
        return cls(
            id=data["id"],
            text=data["text"],
            source=data["source"],
            doc_id=data.get("doc_id"),
            span=tuple(data["span"]) if data.get("span") else None,
            metadata=data.get("metadata", {}),
            retrieval_score=data.get("retrieval_score", 1.0),
        )


@dataclass
class ClaimVerdict:
    claim_id: str
    label: VerdictLabel
    confidence: float
    evidence_ids: list[str] = field(default_factory=list)
    reasoning: str = ""
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "claim_id": self.claim_id,
            "label": self.label.value,
            "confidence": self.confidence,
            "evidence_ids": self.evidence_ids,
            "reasoning": self.reasoning,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ClaimVerdict:
        return cls(
            claim_id=data["claim_id"],
            label=VerdictLabel(data["label"]),
            confidence=data["confidence"],
            evidence_ids=data.get("evidence_ids", []),
            reasoning=data.get("reasoning", ""),
            metadata=data.get("metadata", {}),
        )


@dataclass
class VerificationReport:
    answer_input: AnswerInput
    claims: list[Claim]
    evidence: list[Evidence]
    verdicts: list[ClaimVerdict]
    metrics: dict = field(default_factory=dict)
    corrected_answer: str | None = None
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat().replace("+00:00", "Z"))
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "answer_input": self.answer_input.to_dict(),
            "claims": [c.to_dict() for c in self.claims],
            "evidence": [e.to_dict() for e in self.evidence],
            "verdicts": [v.to_dict() for v in self.verdicts],
            "metrics": self.metrics,
            "corrected_answer": self.corrected_answer,
            "created_at": self.created_at,
            "metadata": self.metadata,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: dict) -> VerificationReport:
        return cls(
            answer_input=AnswerInput.from_dict(data["answer_input"]),
            claims=[Claim.from_dict(c) for c in data["claims"]],
            evidence=[Evidence.from_dict(e) for e in data["evidence"]],
            verdicts=[ClaimVerdict.from_dict(v) for v in data["verdicts"]],
            metrics=data.get("metrics", {}),
            corrected_answer=data.get("corrected_answer"),
            created_at=data.get("created_at", datetime.now(UTC).isoformat().replace("+00:00", "Z")),
            metadata=data.get("metadata", {}),
        )

    @classmethod
    def from_json(cls, json_str: str) -> VerificationReport:
        return cls.from_dict(json.loads(json_str))
