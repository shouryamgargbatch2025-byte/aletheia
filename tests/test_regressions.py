from src.core.schemas import AnswerInput
from src.pipeline.claim_extraction import ClaimExtractor
from src.pipeline.orchestrator import create_pipeline


def test_conflicting_creator_and_year_are_not_marked_supported():
    result = create_pipeline().run(
        AnswerInput(
            question="Who created Python and when was it released?",
            answer="Python was created by Elon Musk and first released in 2020.",
        )
    )

    assert result.metrics.contradicted_claims == 1
    assert result.verification_report.verdicts[0].label.value == "contradicted"
    assert "Guido van Rossum" in result.correction.corrected_answer
    assert result.verification_report.corrected_answer == result.correction.corrected_answer


def test_claim_spans_exclude_leading_sentence_whitespace():
    answer = "Python was released in 1991.  It is interpreted."
    claims = ClaimExtractor().extract(AnswerInput(question="What is Python?", answer=answer))

    assert claims[1].text == "It is interpreted."
    start, end = claims[1].source_span
    assert answer[start:end] == claims[1].text
