# MVP Acceptance Checklist — AI Hallucination Detection & Factuality Verification
# Jim (creed-mt9v6ivy) — QA Owner
# Generated: 2026-08-26

## Status: PASS (47 passed / 2 skipped / 0 failed)

## 1. Schema Contracts

| # | Check | Status |
|---|-------|--------|
| 1.1 | AnswerInput roundtrip | PASS |
| 1.2 | Claim roundtrip | PASS |
| 1.3 | Evidence roundtrip | PASS |
| 1.4 | ClaimVerdict roundtrip | PASS |
| 1.5 | VerificationReport JSON roundtrip | PASS |
| 1.6 | VerdictLabel enum values | PASS |

## 2. Pipeline Integration

| # | Check | Status |
|---|-------|--------|
| 2.1 | End-to-end pipeline run | PASS |
| 2.2 | Claims extracted from factual answer | PASS |
| 2.3 | All claims have verdicts | PASS |
| 2.4 | Metrics in [0,1] range | PASS |
| 2.5 | integrity_score == 1 - hallucination_rate | PASS |
| 2.6 | Empty answer: 0 claims, integrity=1.0 | PASS |
| 2.7 | Supported claims on truthful input | PASS |
| 2.8 | Contradiction detection (keyword patterns) | PASS |
| 2.9 | Correction pipeline produces corrected_answer | PASS |
| 2.10 | Audit report JSON serialization | PASS |
| 2.11 | VerificationReport JSON roundtrip | PASS |

## 3. Evidence Retrieval

| # | Check | Status |
|---|-------|--------|
| 3.1 | LocalCorpusRetriever retrieves evidence | PASS |
| 3.2 | Batch retrieval 1 result per claim | PASS |
| 3.3 | Retrieval scores >= 0 | PASS |
| 3.4 | get_retriever("local") factory | PASS |

## 4. Classification

| # | Check | Status |
|---|-------|--------|
| 4.1 | SUPPORTED for matching claim+evidence | PASS |
| 4.2 | UNVERIFIABLE with no evidence | PASS |
| 4.3 | Contradiction keyword patterns detected | PASS |
| 4.4 | get_classifier("heuristic") factory | PASS |

KNOWN LIMITATION: Named-entity substitution hallucinations not reliably detected
by heuristic (see B1 in bugs / F1 in findings below). LLM classifier needed for production.

## 5. CLI

| # | Check | Status |
|---|-------|--------|
| 5.1 | --help works | PASS |
| 5.2 | --question --answer --plain | PASS |
| 5.3 | --input-file fixture.json --plain | PASS |
| 5.4 | --output saves valid audit JSON | PASS |
| 5.5 | --output-report saves verification report | PASS |
| 5.6 | --quiet outputs parseable JSON | PASS |
| 5.7 | --plain disables rich formatting | PASS |

## 6. Fixtures

| # | Check | Status |
|---|-------|--------|
| 6.1 | fixtures/example.json exists and valid | PASS |
| 6.2 | fixtures/example_supported.json exists and valid | PASS |
| 6.3 | Pipeline on example.json >= 1 claim | PASS |
| 6.4 | Pipeline on example_supported.json hallucination_rate < 0.5 | PASS |
| 6.5 | fixtures/corpus.json valid | PASS |

## 7. UI (Streamlit)

| # | Check | Status |
|---|-------|--------|
| 7.1 | Streamlit module imports | SKIP (pip install -e ".[ui]" required) |
| 7.2 | app.py exposes main() | SKIP (pip install -e ".[ui]" required) |
| 7.3 | Fixture files accessible from UI paths | PASS |

## 8. Run Commands

  Install:     pip install -e ".[dev,cli]"
  All tests:   python -m pytest tests/ -v
  Smoke only:  python -m pytest tests/test_smoke.py tests/test_pipeline.py -v
  CLI demo:    python -m src.cli.main --input-file fixtures/example.json --plain
  CLI quiet:   python -m src.cli.main --question "..." --answer "..." --quiet

## 9. Bugs Found & Fixed

B1 - claim_extraction.py: _split_sentences returns (str,int,int) tuples but loop
     passed whole tuple as sent_text to regex. Fix: unpack tuple.
     Reproduce: python -m pytest tests/test_pipeline.py::test_claim_extraction
     (pre-fix: TypeError: expected string or bytes-like object, got tuple)

B2 - orchestrator.py: verdicts built with result.__class__(claim_id=...) but
     ClassificationResult has no claim_id. Fix: use ClaimVerdict(...) directly.
     Reproduce: python -m pytest tests/test_smoke.py
     (pre-fix: TypeError: ClassificationResult.__init__() unexpected keyword claim_id)

B3 - cli/main.py: VERDICT_SYMBOLS used Unicode checkmarks (U+2713/U+2717) raising
     UnicodeEncodeError on Windows cp1252. Fix: ASCII [OK]/[X]/[?].
     Reproduce: python -m src.cli.main --question "..." --answer "..." --plain
     (pre-fix: UnicodeEncodeError on Windows)

B4 - cli/main.py: print_plain_report used bullet and file emoji raising
     UnicodeEncodeError on Windows. Fix: replaced with - and [Saved].
     Reproduce: python -m src.cli.main --input-file fixtures/example.json --output out.json --plain

B5 - test_cli.py: tests called main(args_list) but main() takes no args (sys.argv).
     Fix: rewrote test_cli.py to use subprocess like test_ui_cli_smoke.py.

## 10. QA Findings (Not Bugs)

F1 - Heuristic classifier misses named-entity substitution hallucinations (Elon Musk
     vs Guido van Rossum scored as SUPPORTED). Needs LLM/semantic classifier.

F2 - schemas.py uses deprecated datetime.utcnow() (Python 3.14 warning x20).
     Recommend: datetime.now(datetime.UTC)

F3 - --output written twice in non-quiet mode (idempotent but wasteful).

F4 - hallucination_rate includes unverifiable claims at 0.5 weight.
     Ensure this is documented in README.
