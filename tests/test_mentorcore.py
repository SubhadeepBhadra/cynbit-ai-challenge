"""
Comprehensive test suite for Cynbit MentorCore.
Tests AST parsing, rule enforcement, cognitive synthesis, and report generation.
"""

import unittest
import sys
import os

current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from mentorcore.models import Severity, Category
from mentorcore.ast_analyzer import ASTAnalyzer
from mentorcore.cognitive_agent import CognitiveMentorAgent
from mentorcore.presets import PRESETS


class TestMentorCore(unittest.TestCase):

    def setUp(self):
        self.analyzer = ASTAnalyzer()
        self.agent = CognitiveMentorAgent()

    def test_sqli_and_secret_detection(self):
        code = PRESETS["bitelevate_intern_payment_pr"]["code"]
        report = self.agent.review_code(code, title="Test PR", author="Test Intern")

        # Must flag critical security issues
        crit_findings = [f for f in report.findings if f.severity == Severity.CRITICAL]
        self.assertGreaterEqual(len(crit_findings), 2)

        # Check for specific OWASP / secret detection
        finding_titles = [f.title for f in report.findings]
        self.assertTrue(any("Secret" in t or "Credential" in t for t in finding_titles))
        self.assertTrue(any("SQL" in t for t in finding_titles))

        # Readiness should reflect blockage
        self.assertFalse(report.metrics.is_production_ready)
        self.assertLess(report.metrics.security_score, 50)

    def test_eval_code_injection(self):
        code = PRESETS["cynbit_studio_evaluator_pr"]["code"]
        report = self.agent.review_code(code, title="Evaluator PR", author="Priya")

        eval_findings = [f for f in report.findings if "eval" in f.title.lower()]
        self.assertGreaterEqual(len(eval_findings), 1)
        self.assertEqual(eval_findings[0].severity, Severity.CRITICAL)

        perf_findings = [f for f in report.findings if f.category == Category.PERFORMANCE]
        self.assertGreaterEqual(len(perf_findings), 1)

    def test_production_gold_standard(self):
        code = PRESETS["production_gold_standard"]["code"]
        report = self.agent.review_code(code, title="Gold Standard", author="Dhawan Nama")

        crit_findings = [f for f in report.findings if f.severity == Severity.CRITICAL]
        self.assertEqual(len(crit_findings), 0)
        self.assertTrue(report.metrics.is_production_ready)
        self.assertGreaterEqual(report.metrics.overall_readiness_score, 85)

    def test_diff_and_markdown_generation(self):
        code = PRESETS["bitelevate_intern_payment_pr"]["code"]
        report = self.agent.review_code(code, title="Test PR", author="Aarav")

        self.assertTrue(len(report.unified_diff) > 0)
        self.assertIn("--- a/", report.unified_diff)
        self.assertIn("+++ b/", report.unified_diff)

        md = report.to_markdown()
        self.assertIn("# Cynbit MentorCore Pull Request Review Report", md)
        self.assertIn("Overall Readiness Score", md)
        self.assertIn("OWASP", md)


if __name__ == "__main__":
    unittest.main()
