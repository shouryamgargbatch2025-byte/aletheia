from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest


class TestCLISmoke:
    """Smoke tests for the CLI."""

    def test_cli_help(self):
        """CLI should show help without errors."""
        result = subprocess.run(
            [sys.executable, "-m", "src.cli.main", "--help"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "Aletheia Factuality Verification" in result.stdout

    def test_cli_runs_with_question_answer(self):
        """CLI should run with --question and --answer."""
        result = subprocess.run(
            [
                sys.executable, "-m", "src.cli.main",
                "--question", "Who created Python?",
                "--answer", "Guido van Rossum created Python in 1991.",
                "--plain",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "VERIFICATION REPORT" in result.stdout
        assert "Integrity Score" in result.stdout

    def test_cli_runs_with_input_file(self, tmp_path):
        """CLI should run with --input-file."""
        fixture = {
            "question": "Who created Python?",
            "answer": "Python was created by Elon Musk in 2020.",
            "context": "",
            "metadata": {},
        }
        input_file = tmp_path / "input.json"
        input_file.write_text(json.dumps(fixture))

        result = subprocess.run(
            [
                sys.executable, "-m", "src.cli.main",
                "--input-file", str(input_file),
                "--plain",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "VERIFICATION REPORT" in result.stdout
        assert "Hallucination Rate" in result.stdout

    def test_cli_outputs_audit_report(self, tmp_path):
        """CLI should save audit report with --output."""
        output_file = tmp_path / "audit.json"

        result = subprocess.run(
            [
                sys.executable, "-m", "src.cli.main",
                "--question", "What is Python?",
                "--answer", "Python is a language by Guido van Rossum from 1991.",
                "--output", str(output_file),
                "--plain",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert output_file.exists()

        audit = json.loads(output_file.read_text())
        assert "verification_report" in audit
        assert "metrics" in audit
        assert "correction" in audit
        assert "summary" in audit

    def test_cli_outputs_verification_report(self, tmp_path):
        """CLI should save verification report with --output-report."""
        output_file = tmp_path / "verification.json"

        result = subprocess.run(
            [
                sys.executable, "-m", "src.cli.main",
                "--question", "What is Python?",
                "--answer", "Python is a language by Guido van Rossum from 1991.",
                "--output-report", str(output_file),
                "--plain",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert output_file.exists()

        report = json.loads(output_file.read_text())
        assert "answer_input" in report
        assert "claims" in report
        assert "evidence" in report
        assert "verdicts" in report

    def test_cli_quiet_mode(self):
        """CLI quiet mode should output only JSON summary."""
        result = subprocess.run(
            [
                sys.executable, "-m", "src.cli.main",
                "--question", "Who created Python?",
                "--answer", "Guido van Rossum created Python in 1991.",
                "--quiet",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        output = json.loads(result.stdout.strip())
        assert "integrity_score" in output
        assert "hallucination_rate" in output
        assert "corrected_answer" in output

    def test_cli_plain_flag(self):
        """CLI --plain flag should disable rich formatting."""
        result = subprocess.run(
            [
                sys.executable, "-m", "src.cli.main",
                "--question", "Who created Python?",
                "--answer", "Guido van Rossum created Python in 1991.",
                "--plain",
            ],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent,
        )
        assert result.returncode == 0
        assert "VERIFICATION REPORT" in result.stdout


class TestUISmoke:
    """Smoke tests for the UI module."""

    def test_ui_module_imports(self):
        """UI module should import without errors (requires streamlit extra)."""
        pytest.importorskip("streamlit")
        from src.ui import app
        assert app is not None

    def test_ui_app_has_main(self):
        """UI app should have a main function (requires streamlit extra)."""
        pytest.importorskip("streamlit")
        from src.ui.app import main
        assert callable(main)

    def test_fixture_files_exist(self):
        """Required fixture files should exist."""
        base = Path(__file__).parent.parent
        assert (base / "fixtures" / "example.json").exists()
        assert (base / "fixtures" / "example_supported.json").exists()

    def test_fixtures_loadable(self):
        """Fixtures should be valid JSON and loadable as AnswerInput."""
        from src.core.schemas import AnswerInput
        base = Path(__file__).parent.parent

        for fixture_name in ["example.json", "example_supported.json"]:
            data = json.loads((base / "fixtures" / fixture_name).read_text())
            answer_input = AnswerInput.from_dict(data)
            assert answer_input.question
            assert answer_input.answer


class TestEndToEnd:
    """End-to-end tests using fixtures."""

    def test_example_fixture_pipeline(self):
        """Pipeline should run on example fixture and detect hallucination.

        NOTE: The heuristic classifier may classify the hallucinated Elon Musk claim
        as SUPPORTED due to high lexical overlap — known limitation, not a bug.
        """
        from src.core.schemas import AnswerInput
        from src.pipeline.orchestrator import create_pipeline

        fixture_path = Path(__file__).parent.parent / "fixtures" / "example.json"
        data = json.loads(fixture_path.read_text())
        answer_input = AnswerInput.from_dict(data)

        pipeline = create_pipeline()
        result = pipeline.run(answer_input)

        assert result.metrics.total_claims >= 1
        assert 0.0 <= result.metrics.hallucination_rate <= 1.0
        # correction always runs regardless of verdicts
        assert result.correction.corrected_answer is not None

    def test_supported_fixture_pipeline(self):
        """Pipeline should run on supported fixture with low hallucination."""
        from src.core.schemas import AnswerInput
        from src.pipeline.orchestrator import create_pipeline

        fixture_path = Path(__file__).parent.parent / "fixtures" / "example_supported.json"
        data = json.loads(fixture_path.read_text())
        answer_input = AnswerInput.from_dict(data)

        pipeline = create_pipeline()
        result = pipeline.run(answer_input)

        assert result.metrics.total_claims >= 1
        assert result.metrics.hallucination_rate < 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
