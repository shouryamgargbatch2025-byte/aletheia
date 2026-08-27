from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from src.core.schemas import AnswerInput
from src.pipeline.orchestrator import PipelineResult, create_pipeline

FIXTURES_DIR = Path("fixtures")
EXAMPLE_FILES = {
    "contradicted": FIXTURES_DIR / "example.json",
    "supported": FIXTURES_DIR / "example_supported.json",
}


def serialize_pipeline_result(result: PipelineResult) -> dict[str, Any]:
    return {
        "verification_report": result.verification_report.to_dict(),
        "metrics": result.metrics.to_dict(),
        "correction": {
            "corrected_answer": result.correction.corrected_answer,
            "corrections": result.correction.corrections,
            "metadata": result.correction.metadata,
        },
        "audit_report": result.audit_report.to_dict(),
    }


class handler(BaseHTTPRequestHandler):
    pipeline = None

    @classmethod
    def get_pipeline(cls):
        if cls.pipeline is None:
            cls.pipeline = create_pipeline(retriever_type="local", classifier_type="heuristic")
        return cls.pipeline

    def _set_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def _send_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
        payload = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self._set_cors_headers()
        self.end_headers()
        self.wfile.write(payload)

    def _send_error(self, message: str, status: int = HTTPStatus.BAD_REQUEST) -> None:
        self._send_json({"error": message}, status=status)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        path = self.path.split("?")[0].rstrip("/")

        if path in ("/api/health", "/api"):
            self._send_json({"status": "ok", "service": "aletheia-verification", "runtime": "vercel-serverless"})
            return

        if path == "/api/fixtures":
            fixtures_data = {}
            for key, file_path in EXAMPLE_FILES.items():
                if file_path.exists():
                    try:
                        fixtures_data[key] = json.loads(file_path.read_text(encoding="utf-8"))
                    except Exception:
                        pass
            self._send_json(fixtures_data)
            return

        self._send_error("Not Found", status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        path = self.path.split("?")[0].rstrip("/")

        if path == "/api/verify":
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length == 0:
                self._send_error("Request body cannot be empty")
                return

            try:
                body = self.rfile.read(content_length).decode("utf-8")
                data = json.loads(body)
                answer_input = AnswerInput.from_dict(data)
            except Exception as err:
                self._send_error(f"Invalid JSON or AnswerInput format: {err}")
                return

            if not answer_input.question.strip() or not answer_input.answer.strip():
                self._send_error("Both 'question' and 'answer' fields are required.")
                return

            try:
                pipeline = self.get_pipeline()
                result = pipeline.run(answer_input)
                serialized = serialize_pipeline_result(result)
                self._send_json(serialized)
            except Exception as err:
                self._send_error(f"Pipeline execution error: {err}", status=HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        self._send_error("Not Found", status=HTTPStatus.NOT_FOUND)
