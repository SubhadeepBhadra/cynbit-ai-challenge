"""
Cynbit MentorCore - Autonomous Code Review & Pedagogical Mentorship Engine.
Designed for Cynbit Technologies Private Limited (Jaipur, India).
"""

__version__ = "1.0.0"
__author__ = "Cynbit Technologies Innovation Team"

from .models import ReviewReport, CodeFinding, CodeMetrics, MentorSummary, Severity, Category
from .ast_analyzer import ASTAnalyzer
from .cognitive_agent import CognitiveMentorAgent
from .presets import PRESETS

__all__ = [
    "ReviewReport",
    "CodeFinding",
    "CodeMetrics",
    "MentorSummary",
    "Severity",
    "Category",
    "ASTAnalyzer",
    "CognitiveMentorAgent",
    "PRESETS",
]
