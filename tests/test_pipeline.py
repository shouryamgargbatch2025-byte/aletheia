from src.core.schemas import AnswerInput, VerdictLabel
from src.correction.corrector import correct_answer
from src.evidence.retriever import LocalCorpusRetriever, get_retriever
from src.metrics.calculator import calculate_metrics
from src.pipeline.claim_extraction import ClaimExtractor, extract_claims
from src.pipeline.classifier import HeuristicClassifier, get_classifier
from src.pipeline.orchestrator import create_pipeline


def test_claim_extraction():
    answer_input = AnswerInput(
        question="When was Python created?",
        answer="Python was created by Guido van Rossum in 1991. It is a high-level language."
    )
    claims = extract_claims(answer_input)
    assert len(claims) >= 1
    assert all(isinstance(c.source_span, tuple) for c in claims)
    assert all(len(c.text) > 0 for c in claims)


def test_claim_extractor_min_length():
    extractor = ClaimExtractor(min_claim_length=20)
    answer_input = AnswerInput(question="Q", answer="Short. This is a longer sentence with numbers 123.")
    claims = extractor.extract(answer_input)
    assert all(len(c.text) >= 20 for c in claims)


def test_local_retriever():
    retriever = LocalCorpusRetriever()
    from src.core.schemas import Claim
    claim = Claim(id="c1", text="Python created by Guido van Rossum", source_span=(0, 35))
    result = retriever.retrieve(claim, top_k=3)
    assert len(result.evidence) > 0
    assert all(e.retrieval_score >= 0 for e in result.evidence)
    assert result.query == claim.text


def test_retriever_batch():
    retriever = LocalCorpusRetriever()
    from src.core.schemas import Claim
    claims = [
        Claim(id="c1", text="Python created by Guido", source_span=(0, 20)),
        Claim(id="c2", text="Machine learning coined in 1959", source_span=(0, 30)),
    ]
    results = retriever.retrieve_batch(claims, top_k=2)
    assert len(results) == 2
    assert all(len(r.evidence) > 0 for r in results)


def test_heuristic_classifier_supported():
    classifier = HeuristicClassifier(confidence_threshold=0.5)
    from src.core.schemas import Claim, Evidence
    claim = Claim(id="c1", text="Python was created by Guido van Rossum", source_span=(0, 35))
    evidence = [
        Evidence(id="e1", text="Python is a language created by Guido van Rossum in 1991", source="wiki", retrieval_score=0.9),
    ]
    result = classifier.classify(claim, evidence)
    assert result.label == VerdictLabel.SUPPORTED
    assert result.confidence > 0.5


def test_heuristic_classifier_unverifiable():
    classifier = HeuristicClassifier(confidence_threshold=0.6)
    from src.core.schemas import Claim
    claim = Claim(id="c1", text="Python was created by Alan Turing in 1950", source_span=(0, 40))
    evidence = []
    result = classifier.classify(claim, evidence)
    assert result.label == VerdictLabel.UNVERIFIABLE


def test_metrics_calculation():
    from src.core.schemas import AnswerInput, Claim, ClaimVerdict, Evidence, VerificationReport
    answer_input = AnswerInput(question="Q", answer="A")
    claims = [
        Claim(id="c1", text="Claim 1", source_span=(0, 5)),
        Claim(id="c2", text="Claim 2", source_span=(6, 11)),
        Claim(id="c3", text="Claim 3", source_span=(12, 17)),
    ]
    evidence = [Evidence(id="e1", text="Ev", source="s")]
    verdicts = [
        ClaimVerdict(claim_id="c1", label=VerdictLabel.SUPPORTED, confidence=0.9, evidence_ids=["e1"]),
        ClaimVerdict(claim_id="c2", label=VerdictLabel.CONTRADICTED, confidence=0.8, evidence_ids=["e1"]),
        ClaimVerdict(claim_id="c3", label=VerdictLabel.UNVERIFIABLE, confidence=0.3, evidence_ids=[]),
    ]
    report = VerificationReport(
        answer_input=answer_input,
        claims=claims,
        evidence=evidence,
        verdicts=verdicts,
    )
    metrics = calculate_metrics(report)
    assert metrics.total_claims == 3
    assert metrics.supported_claims == 1
    assert metrics.contradicted_claims == 1
    assert metrics.unverifiable_claims == 1
    assert metrics.supported_ratio == 1/3
    assert metrics.hallucination_rate > 0


def test_correction():
    from src.core.schemas import AnswerInput, Claim, ClaimVerdict, Evidence, VerificationReport
    answer_input = AnswerInput(question="Q", answer="Python was created by Alan Turing in 1950.")
    claim = Claim(id="c1", text="Python was created by Alan Turing in 1950", source_span=(0, 42))
    evidence = [Evidence(id="e1", text="Python was created by Guido van Rossum in 1991", source="wiki", retrieval_score=0.9)]
    verdict = ClaimVerdict(claim_id="c1", label=VerdictLabel.CONTRADICTED, confidence=0.85, evidence_ids=["e1"])
    report = VerificationReport(
        answer_input=answer_input,
        claims=[claim],
        evidence=evidence,
        verdicts=[verdict],
    )
    result = correct_answer(report)
    assert result.corrected_answer != answer_input.answer
    assert len(result.corrections) == 1
    assert "Alan Turing" not in result.corrected_answer or "unverifiable" in result.corrected_answer.lower() or "guido" in result.corrected_answer.lower()


def test_full_pipeline():
    pipeline = create_pipeline(retriever_type="local", classifier_type="heuristic")
    answer_input = AnswerInput(
        question="When was Python created?",
        answer="Python was created by Guido van Rossum in 1991. It is a high-level interpreted language."
    )
    result = pipeline.run(answer_input)
    assert result.verification_report is not None
    assert result.metrics is not None
    assert result.correction is not None
    assert result.audit_report is not None
    assert len(result.verification_report.claims) > 0
    assert len(result.verification_report.verdicts) > 0


def test_get_retriever():
    retriever = get_retriever("local")
    assert isinstance(retriever, LocalCorpusRetriever)


def test_get_classifier():
    classifier = get_classifier("heuristic")
    assert isinstance(classifier, HeuristicClassifier)
