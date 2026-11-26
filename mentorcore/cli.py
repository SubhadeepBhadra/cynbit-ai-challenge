"""
CLI Interface for Cynbit MentorCore.
Supports automated CI/CD checks, preset demonstrations, and report generation.
"""

import argparse
import sys
import os
import json
from .cognitive_agent import CognitiveMentorAgent
from .presets import PRESETS


def main():
    parser = argparse.ArgumentParser(
        description="Cynbit MentorCore: Autonomous AST-Aware Code Review & Mentorship Engine"
    )
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    # Command: review
    review_parser = subparsers.add_parser("review", help="Review a source code file")
    review_parser.add_argument("file", help="Path to code file to review")
    review_parser.add_argument("--author", default="BitElevate Intern", help="Author name")
    review_parser.add_argument("--title", default="Code Review Submission", help="PR or submission title")
    review_parser.add_argument("--format", choices=["text", "markdown", "json"], default="text", help="Output format")
    review_parser.add_argument("--output", help="Optional output file path")

    # Command: demo-preset
    demo_parser = subparsers.add_parser("demo-preset", help="Run review on a built-in preset")
    demo_parser.add_argument(
        "preset",
        choices=list(PRESETS.keys()),
        default="bitelevate_intern_payment_pr",
        nargs="?",
        help="Preset key name",
    )
    demo_parser.add_argument("--format", choices=["text", "markdown", "json"], default="text", help="Output format")

    # Command: list-presets
    subparsers.add_parser("list-presets", help="List available preset scenarios")

    args = parser.parse_args()
    agent = CognitiveMentorAgent()

    if args.command == "list-presets":
        print("\nAvailable Cynbit MentorCore Demonstration Presets:")
        print("=" * 60)
        for key, val in PRESETS.items():
            print(f"- {key}: {val['title']}")
            print(f"  Description: {val['description']}\n")
        sys.exit(0)

    if args.command == "demo-preset":
        preset_data = PRESETS[args.preset]
        report = agent.review_code(
            code=preset_data["code"],
            title=preset_data["title"],
            author=preset_data["author"],
            language=preset_data["language"],
        )
        _output_report(report, args.format, None)
        sys.exit(0)

    if args.command == "review":
        if not os.path.exists(args.file):
            print(f"Error: File '{args.file}' not found.", file=sys.stderr)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            code = f.read()

        lang = "python" if args.file.endswith(".py") else "text"
        report = agent.review_code(
            code=code,
            title=args.title,
            author=args.author,
            language=lang,
        )
        _output_report(report, args.format, args.output)
        sys.exit(0 if report.metrics.is_production_ready else 2)

    parser.print_help()


def _output_report(report, fmt: str, out_path: str = None):
    if fmt == "json":
        text = json.dumps(report.to_dict(), indent=2)
    elif fmt == "markdown":
        text = report.to_markdown()
    else:
        # Formatted human terminal view
        lines = [
            "=" * 70,
            f"CYNBIT MENTORCORE CODE REVIEW REPORT | {report.submission_id}",
            "=" * 70,
            f"Author:      {report.author}",
            f"Title:       {report.title}",
            f"Timestamp:   {report.timestamp}",
            f"Readiness:   {report.metrics.overall_readiness_score}/100 -> {report.metrics.readiness_tier}",
            f"Security:    {report.metrics.security_score}/100 | Performance: {report.metrics.performance_score}/100",
            f"Complexity:  {report.metrics.cyclomatic_complexity} | Maintainability: {report.metrics.maintainability_index:.1f}",
            "-" * 70,
            f"SUMMARY: {report.summary.headline}",
            f"\n{report.summary.pedagogical_guidance}\n",
            "-" * 70,
            f"FINDINGS ({len(report.findings)} identified):",
        ]
        for i, f in enumerate(report.findings, 1):
            line_str = f" [Line {f.line_number}]" if f.line_number else ""
            lines.append(f"  {i}. [{f.severity.value}] {f.title}{line_str}")
            lines.append(f"     Why: {f.pedagogical_explanation}")
            if f.learning_concept:
                lines.append(f"     Concept: {f.learning_concept}")
        lines.append("=" * 70)
        text = "\n".join(lines)

    if out_path:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Report saved to: {out_path}")
    else:
        print(text)


if __name__ == "__main__":
    main()
