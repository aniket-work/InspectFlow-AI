#!/usr/bin/env python3
"""InspectFlow-AI CLI — batch triage with Rich terminal output."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

# Allow running without install
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from inspectflow.agents.graph import run_batch_triage
from inspectflow.models.schemas import InspectionViolation

console = Console()


def load_violations(path: Path) -> list[InspectionViolation]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [InspectionViolation(**item) for item in raw]


def render_report(report) -> None:
    console.print(f"\n[bold cyan]InspectFlow-AI[/] — Triage Report")
    console.print(f"Establishment: [bold]{report.establishment}[/]")
    console.print(
        f"Processed: {report.processed} | "
        f"Critical: [red]{report.critical_count}[/] | "
        f"Major: [yellow]{report.major_count}[/] | "
        f"Minor: {report.minor_count} | "
        f"Advisory: {report.advisory_count}"
    )

    table = Table(title="Violation Triage Summary", show_header=True, header_style="bold magenta")
    table.add_column("ID", style="dim")
    table.add_column("Category")
    table.add_column("Severity")
    table.add_column("Follow-up")
    table.add_column("Confidence")

    for r in report.results:
        sev_style = {
            "critical": "red bold",
            "major": "yellow",
            "minor": "white",
            "advisory": "dim",
        }.get(r.severity.value, "white")
        table.add_row(
            r.violation_id,
            r.category.value.replace("_", " "),
            f"[{sev_style}]{r.severity.value}[/]",
            f"{r.follow_up_days}d",
            f"{r.confidence:.0%}",
        )

    console.print(table)

    stats = report.summary_stats
    console.print(
        f"\nAvg confidence: {stats.get('avg_confidence', 0):.0%} | "
        f"Avg follow-up: {stats.get('avg_follow_up_days', 0)} days"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="InspectFlow-AI batch triage")
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "sample_violations.json",
        help="Path to violations JSON",
    )
    parser.add_argument("--json-out", type=Path, help="Optional JSON export path")
    args = parser.parse_args()

    if not args.input.exists():
        console.print(f"[red]Input not found:[/] {args.input}")
        return 1

    violations = load_violations(args.input)
    report = run_batch_triage(violations)
    render_report(report)

    if args.json_out:
        args.json_out.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        console.print(f"\n[green]Wrote[/] {args.json_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
