"""
Data models and schemas for Cynbit MentorCore.
Provides structured types for AST findings, metrics, and pedagogical reports.
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List, Dict, Optional, Any
import json
import datetime


class Severity(str, Enum):
    INFO = "INFO"
    MINOR = "MINOR"
    MAJOR = "MAJOR"
    CRITICAL = "CRITICAL"


class Category(str, Enum):
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"
    ARCHITECTURE = "ARCHITECTURE"
    BEST_PRACTICE = "BEST_PRACTICE"
    PEDAGOGY = "PEDAGOGY"


@dataclass
class CodeFinding:
    id: str
    title: str
    description: str
    pedagogical_explanation: str
    severity: Severity
    category: Category
    line_number: Optional[int] = None
    original_snippet: str = ""
    replacement_snippet: str = ""
    learning_concept: str = ""

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["severity"] = self.severity.value
        d["category"] = self.category.value
        return d


@dataclass
class CodeMetrics:
    total_lines: int = 0
    code_lines: int = 0
    comment_lines: int = 0
    cyclomatic_complexity: int = 1
    maintainability_index: float = 100.0
    security_score: int = 100
    performance_score: int = 100
    architecture_score: int = 100
    overall_readiness_score: int = 100
    is_production_ready: bool = True
    readiness_tier: str = "Ready for Production"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MentorSummary:
    headline: str
    key_strengths: List[str] = field(default_factory=list)
    critical_concerns: List[str] = field(default_factory=list)
    pedagogical_guidance: str = ""
    recommended_reading: List[str] = field(default_factory=list)
    senior_engineer_signoff: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ReviewReport:
    submission_id: str
    title: str
    author: str
    language: str
    timestamp: str
    metrics: CodeMetrics
    findings: List[CodeFinding]
    summary: MentorSummary
    original_code: str
    improved_code: str
    unified_diff: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "submission_id": self.submission_id,
            "title": self.title,
            "author": self.author,
            "language": self.language,
            "timestamp": self.timestamp,
            "metrics": self.metrics.to_dict(),
            "findings": [f.to_dict() for f in self.findings],
            "summary": self.summary.to_dict(),
            "original_code": self.original_code,
            "improved_code": self.improved_code,
            "unified_diff": self.unified_diff,
        }

    def to_markdown(self) -> str:
        lines = [
            f"# Cynbit MentorCore Pull Request Review Report",
            f"**Submission ID:** `{self.submission_id}` | **Author:** {self.author} | **Date:** {self.timestamp}",
            f"**PR Title:** {self.title}",
            "",
            "## 1. Executive Placement & Readiness Assessment",
            f"- **Overall Readiness Score:** `{self.metrics.overall_readiness_score}/100` ({self.metrics.readiness_tier})",
            f"- **Security Score:** `{self.metrics.security_score}/100`",
            f"- **Performance Score:** `{self.metrics.performance_score}/100`",
            f"- **Architecture & Clean Code:** `{self.metrics.architecture_score}/100`",
            f"- **Cyclomatic Complexity:** `{self.metrics.cyclomatic_complexity}` | **Maintainability Index:** `{self.metrics.maintainability_index:.1f}`",
            "",
            "### Senior Engineer Review Summary",
            f"> **{self.summary.headline}**",
            f">",
            f"> {self.summary.pedagogical_guidance}",
            "",
        ]

        if self.summary.key_strengths:
            lines.append("### Key Strengths Observed")
            for s in self.summary.key_strengths:
                lines.append(f"- [x] {s}")
            lines.append("")

        if self.findings:
            lines.append(f"## 2. Detailed Code Review Findings ({len(self.findings)} Items)")
            for i, f in enumerate(self.findings, 1):
                badge = f"[{f.severity.value}] [{f.category.value}]"
                line_info = f" (Line {f.line_number})" if f.line_number else ""
                lines.append(f"### {i}. {badge} {f.title}{line_info}")
                lines.append(f"**What was found:** {f.description}")
                lines.append(f"**Senior Mentor Explanation:** {f.pedagogical_explanation}")
                if f.learning_concept:
                    lines.append(f"**Core Concept to Master:** `{f.learning_concept}`")
                if f.original_snippet and f.replacement_snippet:
                    lines.append("```diff")
                    lines.append(f"- {f.original_snippet.strip()}")
                    lines.append(f"+ {f.replacement_snippet.strip()}")
                    lines.append("```")
                lines.append("")

        if self.unified_diff:
            lines.append("## 3. Recommended Unified Patch")
            lines.append("```diff")
            lines.append(self.unified_diff)
            lines.append("```")
            lines.append("")

        if self.summary.recommended_reading:
            lines.append("## 4. Curated Learning Roadmap for BitElevate Intern")
            for r in self.summary.recommended_reading:
                lines.append(f"- 📚 {r}")
            lines.append("")

        lines.append(f"---")
        lines.append(f"*Generated automatically by Cynbit MentorCore Engine • Cynbit Technologies Private Limited*")
        return "\n".join(lines)
