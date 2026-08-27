from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.core.schemas import AnswerInput
from src.pipeline.orchestrator import create_pipeline

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.syntax import Syntax
    from rich.table import Table
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


console = Console() if RICH_AVAILABLE else None


VERDICT_SYMBOLS = {
    "supported": "[OK]",
    "contradicted": "[X]",
    "unverifiable": "[?]",
}

VERDICT_COLORS = {
    "supported": "green",
    "contradicted": "red",
    "unverifiable": "yellow",
}


def load_input(input_path: str | None, question: str | None, answer: str | None, context: str | None) -> AnswerInput:
    if input_path:
        with open(input_path) as f:
            data = json.load(f)
        return AnswerInput.from_dict(data)
    if question and answer:
        return AnswerInput(question=question, answer=answer, context=context or "")
    raise ValueError("Provide either --input-file or both --question and --answer")


def print_rich_report(result, args):
    report = result.verification_report
    metrics = result.metrics
    correction = result.correction

    console.print("\n")
    console.print(Panel.fit(
        "[bold cyan]VERIFICATION REPORT[/bold cyan]",
        border_style="cyan",
    ))

    console.print(f"[bold]Question:[/bold] {report.answer_input.question}")
    console.print(f"[bold]Answer:[/bold] {report.answer_input.answer}")
    console.print()

    claims_table = Table(title="Claims & Verdicts", show_header=True, header_style="bold magenta")
    claims_table.add_column("Claim", style="cyan", width=40)
    claims_table.add_column("Verdict", justify="center", width=18)
    claims_table.add_column("Confidence", justify="right", width=12)
    claims_table.add_column("Evidence", width=50)

    for claim in report.claims:
        verdict = next((v for v in report.verdicts if v.claim_id == claim.id), None)
        evidence_list = [e for e in report.evidence if e.id in (verdict.evidence_ids if verdict else [])]

        verdict_str = ""
        confidence_str = ""
        evidence_str = ""

        if verdict:
            symbol = VERDICT_SYMBOLS.get(verdict.label.value, "?")
            color = VERDICT_COLORS.get(verdict.label.value, "white")
            verdict_str = f"[{color}]{symbol} {verdict.label.value.upper()}[/{color}]"
            confidence_str = f"{verdict.confidence:.2f}"

        if evidence_list:
            evidence_str = "\n".join([f"• [{e.source}] {e.text[:60]}..." if len(e.text) > 60 else f"• [{e.source}] {e.text}" for e in evidence_list[:2]])
            if len(evidence_list) > 2:
                evidence_str += f"\n• ... and {len(evidence_list) - 2} more"

        claims_table.add_row(
            claim.text[:80] + ("..." if len(claim.text) > 80 else ""),
            verdict_str,
            confidence_str,
            evidence_str,
        )

    console.print(claims_table)
    console.print()

    metrics_table = Table(title="Metrics", show_header=True, header_style="bold magenta")
    metrics_table.add_column("Metric", style="cyan")
    metrics_table.add_column("Value", justify="right", style="green")

    metrics_table.add_row("Total Claims", str(metrics.total_claims))
    metrics_table.add_row("Supported", f"{metrics.supported_claims} ({metrics.supported_ratio:.1%})")
    metrics_table.add_row("Contradicted", f"{metrics.contradicted_claims} ({metrics.contradicted_ratio:.1%})")
    metrics_table.add_row("Unverifiable", f"{metrics.unverifiable_claims} ({metrics.unverifiable_ratio:.1%})")
    metrics_table.add_row("Avg Confidence", f"{metrics.average_confidence:.2f}")
    metrics_table.add_row("Hallucination Rate", f"{metrics.hallucination_rate:.1%}")
    metrics_table.add_row("Integrity Score", f"{metrics.integrity_score:.1%}")

    console.print(metrics_table)
    console.print()

    console.print(Panel(
        f"[bold]Corrected Answer:[/bold]\n{correction.corrected_answer}",
        title="Corrected Answer",
        border_style="green",
    ))

    if correction.corrections:
        corrections_table = Table(title="Corrections Made", show_header=True, header_style="bold magenta")
        corrections_table.add_column("Claim ID", style="cyan")
        corrections_table.add_column("Verdict", justify="center")
        corrections_table.add_column("Original → Corrected", style="white")

        for corr in correction.corrections:
            color = VERDICT_COLORS.get(corr["verdict"], "white")
            corrections_table.add_row(
                corr["claim_id"],
                f"[{color}]{corr['verdict'].upper()}[/{color}]",
                f"~~{corr['original'][:60]}~~ → {corr['corrected'][:60]}",
            )
        console.print(corrections_table)
        console.print()

    console.print(Panel(
        result.audit_report.summary,
        title="Audit Summary",
        border_style="blue",
    ))

    if args.output_report:
        report_path = Path(args.output_report)
        report_path.write_text(report.to_json())
        console.print(f"[green]📄 Verification report saved to: {report_path}[/green]")


def print_plain_report(result, args):
    report = result.verification_report
    metrics = result.metrics
    correction = result.correction

    print("\n" + "=" * 70)
    print("VERIFICATION REPORT")
    print("=" * 70)
    print(f"Question: {report.answer_input.question}")
    print(f"Answer:   {report.answer_input.answer}")
    print()

    print("-" * 70)
    print("CLAIMS & VERDICTS")
    print("-" * 70)
    for claim in report.claims:
        verdict = next((v for v in report.verdicts if v.claim_id == claim.id), None)
        evidence_list = [e for e in report.evidence if e.id in (verdict.evidence_ids if verdict else [])]
        print(f"\nClaim {claim.id}: {claim.text}")
        if verdict:
            symbol = VERDICT_SYMBOLS.get(verdict.label.value, "?")
            print(f"  {symbol} [{verdict.label.value.upper()}] (confidence: {verdict.confidence:.2f}) {verdict.reasoning}")
        for ev in evidence_list:
            print(f"    - [{ev.source}] {ev.text[:120]}{'...' if len(ev.text) > 120 else ''} (score: {ev.retrieval_score:.2f})")

    print("\n" + "-" * 70)
    print("METRICS")
    print("-" * 70)
    print(f"  Total Claims:      {metrics.total_claims}")
    print(f"  Supported:         {metrics.supported_claims} ({metrics.supported_ratio:.1%})")
    print(f"  Contradicted:      {metrics.contradicted_claims} ({metrics.contradicted_ratio:.1%})")
    print(f"  Unverifiable:      {metrics.unverifiable_claims} ({metrics.unverifiable_ratio:.1%})")
    print(f"  Avg Confidence:    {metrics.average_confidence:.2f}")
    print(f"  Hallucination Rate: {metrics.hallucination_rate:.1%}")
    print(f"  Integrity Score:   {metrics.integrity_score:.1%}")

    print("\n" + "-" * 70)
    print("CORRECTED ANSWER")
    print("-" * 70)
    print(correction.corrected_answer)
    if correction.corrections:
        print("\nCorrections made:")
        for corr in correction.corrections:
            print(f"  - {corr['claim_id']} ({corr['verdict']}): {corr['original'][:80]} -> {corr['corrected'][:80]}")

    print("\n" + "-" * 70)
    print("SUMMARY")
    print("-" * 70)
    print(result.audit_report.summary)

    if args.output_report:
        report_path = Path(args.output_report)
        report_path.write_text(report.to_json())
        print(f"[Saved] Verification report saved to: {report_path}")


def print_report(result, args):
    if RICH_AVAILABLE and not args.plain:
        print_rich_report(result, args)
    else:
        print_plain_report(result, args)


def main():
    parser = argparse.ArgumentParser(
        description="Aletheia Factuality Verification — CLI Demo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # From JSON file
  python -m src.cli.main --input-file fixtures/example.json --output audit.json

  # From command line
  python -m src.cli.main --question "Who created Python?" --answer "Python was created by Elon Musk in 2020."

  # With custom retriever/classifier
  python -m src.cli.main --question "..." --answer "..." --retriever local --classifier heuristic

  # Plain output (no rich formatting)
  python -m src.cli.main --question "..." --answer "..." --plain
        """
    )
    parser.add_argument("--input-file", "-i", help="Path to JSON file with question/answer/context")
    parser.add_argument("--question", "-q", help="Question text")
    parser.add_argument("--answer", "-a", help="AI answer text to verify")
    parser.add_argument("--context", "-c", help="Optional context")
    parser.add_argument("--retriever", default="local", choices=["local"], help="Evidence retriever type")
    parser.add_argument("--classifier", default="heuristic", choices=["heuristic", "llm"], help="Claim classifier type")
    parser.add_argument("--output", "-o", help="Path to save audit report (JSON)")
    parser.add_argument("--output-report", help="Path to save verification report (JSON)")
    parser.add_argument("--quiet", action="store_true", help="Suppress detailed output, only show summary")
    parser.add_argument("--plain", action="store_true", help="Use plain text output (no rich formatting)")

    args = parser.parse_args()

    try:
        answer_input = load_input(args.input_file, args.question, args.answer, args.context)
    except ValueError as e:
        parser.error(str(e))

    if RICH_AVAILABLE and not args.plain and not args.quiet:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Running verification pipeline...", total=None)
            pipeline = create_pipeline(retriever_type=args.retriever, classifier_type=args.classifier)
            result = pipeline.run(answer_input)
            progress.update(task, completed=True)
    else:
        pipeline = create_pipeline(retriever_type=args.retriever, classifier_type=args.classifier)
        result = pipeline.run(answer_input)

    if not args.quiet:
        print_report(result, args)
    else:
        print(json.dumps({
            "integrity_score": result.metrics.integrity_score,
            "hallucination_rate": result.metrics.hallucination_rate,
            "total_claims": result.metrics.total_claims,
            "supported": result.metrics.supported_claims,
            "contradicted": result.metrics.contradicted_claims,
            "unverifiable": result.metrics.unverifiable_claims,
            "corrected_answer": result.correction.corrected_answer,
        }, indent=2))

    if args.output:
        Path(args.output).write_text(result.audit_report.to_json())

    if args.output_report:
        Path(args.output_report).write_text(result.verification_report.to_json())

    return 0


if __name__ == "__main__":
    sys.exit(main())
