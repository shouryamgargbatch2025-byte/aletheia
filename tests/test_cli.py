"""CLI integration tests — drive the real CLI via subprocess to match the actual API.

The CLI (src/cli/main.py) uses argparse with sys.argv and exposes:
  --input-file / -i    JSON file input
  --question / -q      question text
  --answer  / -a       answer text
  --output  / -o       save audit report JSON
  --output-report      save verification report JSON
  --quiet              JSON-only summary output
  --plain              disable rich formatting
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent


def _run_cli(*extra_args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "src.cli.main", *extra_args],
        capture_output=True,
        text=True,
        cwd=BASE_DIR,
    )


def test_cli_with_file():
    """CLI should accept --input-file and produce a valid audit JSON with --output."""
    fixture = {
        "question": "What is Python?",
        "answer": "Python is a language created by Guido van Rossum in 1991.",
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(fixture, f)
        input_path = f.name

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        output_path = f.name

    try:
        result = _run_cli("--input-file", input_path, "--output", output_path, "--plain")
        assert result.returncode == 0, f"CLI failed:\n{result.stderr}"

        output = json.loads(Path(output_path).read_text())
        assert "verification_report" in output
        assert "claims" in output["verification_report"]
        assert "verdicts" in output["verification_report"]
    finally:
        os.unlink(input_path)
        os.unlink(output_path)


def test_cli_with_args():
    """CLI should accept --question / --answer and emit plain report."""
    result = _run_cli(
        "--question", "When was Python created?",
        "--answer", "Python was created by Guido van Rossum in 1991.",
        "--plain",
    )
    assert result.returncode == 0, f"CLI failed:\n{result.stderr}"
    assert "VERIFICATION REPORT" in result.stdout
    assert "Integrity Score" in result.stdout


def test_cli_quiet_json_output():
    """--quiet mode should emit a parseable JSON summary."""
    result = _run_cli(
        "--question", "Who created Python?",
        "--answer", "Guido van Rossum created Python in 1991.",
        "--quiet",
    )
    assert result.returncode == 0, f"CLI failed:\n{result.stderr}"
    data = json.loads(result.stdout.strip())
    assert "integrity_score" in data
    assert "hallucination_rate" in data
    assert "corrected_answer" in data


def test_cli_output_report():
    """--output-report should save the verification report JSON."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        report_path = f.name

    try:
        result = _run_cli(
            "--question", "What is Python?",
            "--answer", "Python is a high-level language created by Guido van Rossum.",
            "--output-report", report_path,
            "--plain",
        )
        assert result.returncode == 0, f"CLI failed:\n{result.stderr}"
        report = json.loads(Path(report_path).read_text())
        assert "answer_input" in report
        assert "claims" in report
        assert "evidence" in report
        assert "verdicts" in report
    finally:
        os.unlink(report_path)
