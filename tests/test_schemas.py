from src.core.schemas import (
    AnswerInput,
    Claim,
    ClaimVerdict,
    Evidence,
    VerdictLabel,
    VerificationReport,
)


def test_answer_input_roundtrip():
    original = AnswerInput(
        question="What is Python?",
        answer="Python is a programming language created by Guido van Rossum in 1991.",
        context="Programming languages",
        metadata={"source": "test"}
    )
    data = original.to_dict()
    restored = AnswerInput.from_dict(data)
    assert restored.question == original.question
    assert restored.answer == original.answer
    assert restored.context == original.context
    assert restored.metadata == original.metadata


def test_claim_roundtrip():
    original = Claim(
        id="claim_1",
        text="Python was created in 1991",
        source_span=(0, 30),
        claim_type="factual",
        metadata={"extractor": "heuristic"}
    )
    data = original.to_dict()
    restored = Claim.from_dict(data)
    assert restored.id == original.id
    assert restored.text == original.text
    assert restored.source_span == original.source_span
    assert restored.claim_type == original.claim_type


def test_evidence_roundtrip():
    original = Evidence(
        id="ev_1",
        text="Python was created by Guido van Rossum in 1991",
        source="wikipedia",
        doc_id="doc_1",
        span=(0, 45),
        retrieval_score=0.85,
        metadata={"title": "Python"}
    )
    data = original.to_dict()
    restored = Evidence.from_dict(data)
    assert restored.id == original.id
    assert restored.text == original.text
    assert restored.source == original.source
    assert restored.doc_id == original.doc_id
    assert restored.span == original.span
    assert restored.retrieval_score == original.retrieval_score


def test_verdict_roundtrip():
    original = ClaimVerdict(
        claim_id="claim_1",
        label=VerdictLabel.SUPPORTED,
        confidence=0.9,
        evidence_ids=["ev_1"],
        reasoning="Strong evidence match",
        metadata={}
    )
    data = original.to_dict()
    restored = ClaimVerdict.from_dict(data)
    assert restored.claim_id == original.claim_id
    assert restored.label == original.label
    assert restored.confidence == original.confidence
    assert restored.evidence_ids == original.evidence_ids


def test_verification_report_roundtrip():
    answer_input = AnswerInput(question="Q", answer="A")
    claim = Claim(id="c1", text="Claim", source_span=(0, 5))
    evidence = Evidence(id="e1", text="Evidence", source="test")
    verdict = ClaimVerdict(claim_id="c1", label=VerdictLabel.SUPPORTED, confidence=0.8, evidence_ids=["e1"])

    original = VerificationReport(
        answer_input=answer_input,
        claims=[claim],
        evidence=[evidence],
        verdicts=[verdict],
        metrics={"integrity_score": 0.8},
        corrected_answer="Corrected A",
    )

    json_str = original.to_json()
    restored = VerificationReport.from_json(json_str)

    assert restored.answer_input.question == original.answer_input.question
    assert len(restored.claims) == 1
    assert len(restored.evidence) == 1
    assert len(restored.verdicts) == 1
    assert restored.metrics == original.metrics
    assert restored.corrected_answer == original.corrected_answer


def test_verdict_labels():
    assert VerdictLabel.SUPPORTED.value == "supported"
    assert VerdictLabel.CONTRADICTED.value == "contradicted"
    assert VerdictLabel.UNVERIFIABLE.value == "unverifiable"
