# Aletheia Factuality Verification

AI Hallucination Detection & Factuality Verification — Core verification pipeline with modern React UI, WebGL shader hero, and CLI.

## Architecture

```
ingest → claim extraction → retrieval/RAG → entailment/contradiction classification → metrics → corrected answer → auditable report
```

### Core Components

- **Schemas** (`src/core/schemas.py`): `AnswerInput`, `Claim`, `Evidence`, `ClaimVerdict`, `VerificationReport`, `VerdictLabel`
- **Pipeline** (`src/pipeline/orchestrator.py`): `VerificationPipeline` orchestrating the full flow
- **Claim Extraction** (`src/pipeline/claim_extraction.py`): Extract factual claims from AI answers
- **Evidence Retrieval** (`src/evidence/retriever.py`): Pluggable retrievers (local/offline deterministic fallback)
- **Classification** (`src/pipeline/classifier.py`): Pluggable classifiers (heuristic/LLM)
- **Metrics** (`src/metrics/calculator.py`): Integrity score, hallucination rate, supported/contradicted/unverifiable ratios
- **Correction** (`src/correction/corrector.py`): Generate corrected answers replacing contradicted claims
- **Report Generation** (`src/report/generator.py`): Auditable JSON reports with summary

### Interfaces (for optional LLM/search providers)

- `EvidenceRetriever` — implement `retrieve_batch(claims)` → `List[RetrievalResult]`
- `ClaimClassifier` — implement `classify_batch(claims, evidence_map)` → `List[ClassificationResult]`

## Quick Start

### Install

```bash
# Core only (no extra deps)
pip install -e .

# With CLI rich output
pip install -e ".[cli]"

# With Streamlit UI
pip install -e ".[ui]"

# All extras
pip install -e ".[cli,ui]"
```

### Run CLI Demo

```bash
# From command line args
python -m src.cli.main --question "Who created Python?" --answer "Python was created by Elon Musk in 2020."

# From JSON file
python -m src.cli.main --input-file fixtures/example.json --output audit.json

# Quiet mode (JSON summary only)
python -m src.cli.main --question "..." --answer "..." --quiet

# Plain text output (no rich formatting)
python -m src.cli.main --question "..." --answer "..." --plain
```

### Run Streamlit Web UI

```bash
streamlit run src/ui/app.py
```

Then open http://localhost:8501 in your browser.

The UI provides:
- Manual question/answer entry
- JSON file upload
- Built-in fixtures (hallucinated vs. supported examples)
- Interactive claims/verdicts/evidence explorer
- Metrics dashboard (integrity score, hallucination rate, etc.)
- Corrected answer with diff-style corrections
- Downloadable audit & verification reports (JSON)

### Run Tests

```bash
# All tests
pytest

# Smoke tests only
pytest tests/test_smoke.py tests/test_ui_cli_smoke.py -v

# With coverage
pytest --cov=src
```

## Input Format

JSON file or CLI args with:

```json
{
  "question": "Who created the Python programming language and when was it released?",
  "answer": "Python was created by Elon Musk and first released in 2020. It is a low-level compiled language similar to C++.",
  "context": "General programming knowledge",
  "metadata": {}
}
```

## Output

### Verification Report (`VerificationReport`)

```json
{
  "answer_input": { "question": "...", "answer": "...", "context": "...", "metadata": {} },
  "claims": [{ "id": "c1", "text": "...", "source_span": [0, 50], "claim_type": "factual", "metadata": {} }],
  "evidence": [{ "id": "e1", "text": "...", "source": "corpus", "doc_id": "doc1", "retrieval_score": 0.95 }],
  "verdicts": [{ "claim_id": "c1", "label": "contradicted", "confidence": 0.92, "evidence_ids": ["e1"], "reasoning": "..." }],
  "metrics": { "total_claims": 3, "supported_claims": 1, "contradicted_claims": 2, "unverifiable_claims": 0, "hallucination_rate": 0.67, "integrity_score": 0.33, "average_confidence": 0.85 },
  "corrected_answer": "Corrected version...",
  "created_at": "2026-08-26T10:00:00Z",
  "metadata": {}
}
```

### Audit Report (`AuditReport`)

```json
{
  "verification_report": { ... },
  "metrics": { ... },
  "correction": { "corrected_answer": "...", "corrections": [...], "metadata": {} },
  "summary": "Human-readable summary...",
  "metadata": { "generator_version": "1.0" }
}
```

## Fixtures

- `fixtures/example.json` — Hallucinated answer (Elon Musk created Python in 2020)
- `fixtures/example_supported.json` — Factually supported answer

## Extending

### Custom Retriever

```python
from src.evidence.retriever import EvidenceRetriever, RetrievalResult
from src.core.schemas import Claim, Evidence

class MyRetriever(EvidenceRetriever):
    def retrieve_batch(self, claims: list[Claim]) -> list[RetrievalResult]:
        # Your retrieval logic here
        pass

# Use it
pipeline = create_pipeline(retriever=MyRetriever())
```

### Custom Classifier

```python
from src.pipeline.classifier import ClaimClassifier, ClassificationResult
from src.core.schemas import Claim, Evidence, VerdictLabel

class MyClassifier(ClaimClassifier):
    def classify_batch(self, claims: list[Claim], evidence_map: dict[str, list[Evidence]]) -> list[ClassificationResult]:
        # Your classification logic here
        pass

# Use it
pipeline = create_pipeline(classifier=MyClassifier())
```

## Project Structure

```
munder project/
├── src/
│   ├── core/schemas.py           # Shared domain schemas
│   ├── pipeline/
│   │   ├── orchestrator.py       # Main pipeline
│   │   ├── claim_extraction.py   # Claim extractor
│   │   └── classifier.py         # Classifier interface + heuristic impl
│   ├── evidence/retriever.py     # Retriever interface + local impl
│   ├── metrics/calculator.py     # Metrics calculator
│   ├── correction/corrector.py   # Answer corrector
│   ├── report/generator.py       # Audit report generator
│   ├── cli/main.py               # CLI entry point
│   └── ui/app.py                 # Streamlit web UI
├── fixtures/                     # Example inputs
├── tests/                        # Smoke + unit tests
└── pyproject.toml
```

## License

MIT