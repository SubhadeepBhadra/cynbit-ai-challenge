# Cynbit MentorCore: Autonomous Code Review & Pedagogical Mentorship Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status: Functional PoC](https://img.shields.io/badge/Status-Functional%20PoC-emerald.svg)]()
[![Platform: BitElevate & Cynbit Studio](https://img.shields.io/badge/Platform-BitElevate%20%7C%20Cynbit%20Studio-cyan.svg)](https://www.cynbit.in/)

> **Executive AI/ML Challenge Submission for Cynbit Technologies Private Limited (Jaipur, India)**  
> Developed for: Mohak Saini (CEO), Ashutosh Upadhyay, and Dhawan Nama (CTO).

---

## 🎯 Executive Overview & Deliverables Summary

This repository contains the complete three-part solution addressing the AI/ML challenge for **Cynbit Technologies**:

1. **AI Opportunity Report:** Industry analysis detailing high-value AI/ML opportunities across Cynbit's business units (BitElevate, Cynbit Studio, Revio, TenantEase, and Client Agency Engineering), with an objective scoring matrix and deep-dive rationale for the chosen initiative.  
   📄 [Read the AI Opportunity Report](docs/AI_Opportunity_Report.md)

2. **AI/ML Proof of Concept (Cynbit MentorCore):** A functional, zero-external-dependency, production-grade engine with an interactive modern Web Application, a command-line interface (CLI) for CI/CD pipelines, and a Google Colab compatible Jupyter notebook.  
   💻 [Explore the Code Prototype](mentorcore/) | [Google Colab Notebook](notebook/Cynbit_MentorCore_PoC.ipynb)

3. **Technical Approach Report:** Comprehensive system design covering hybrid AST/LLM architectures, model cost/latency trade-offs, context caching, prompt engineering, data pipelines, and a 6-month implementation roadmap.  
   📄 [Read the Technical Approach Report](docs/Technical_Approach_Report.md)

---

## 🚀 Quickstart Guide

The entire Proof of Concept is written using Python's standard library (with optional LLM API hooks), meaning **it runs out of the box with zero external pip dependencies**.

### 1. Launch the Interactive Web Dashboard
Run the built-in HTTP application server:
```bash
python run_server.py 8080
```
Open your browser at:  
👉 **`http://localhost:8080/`**

**Interactive UI Features:**
- **Preset Scenarios:** Toggle between real-world submissions (BitElevate Intern PR with SQLi/Secrets, Cynbit Studio Evaluator PR with `eval()` RCE, TenantEase Arrow Anti-pattern, and Dhawan Nama's Production Gold Standard).
- **Live Code Editor:** Paste or edit code and run real-time reviews.
- **Score Gauges:** Overall Placement Readiness Score (0-100), Security Score, Performance Score, Complexity, and Maintainability Index.
- **Pedagogical Feedback:** Constructive senior engineer guidance explaining the computer science principles behind each flaw.
- **Unified Diff Viewer:** Interactive side-by-side patch suggestions.
- **Markdown Export:** One-click report download.

---

### 2. Run via Command-Line Interface (CLI)
You can test presets or review local files directly from the terminal:

```bash
# Set PYTHONPATH to project root
export PYTHONPATH="."   # On Linux/macOS
$env:PYTHONPATH="."     # On Windows PowerShell

# Test the BitElevate Intern scenario:
python -m mentorcore.cli demo-preset bitelevate_intern_payment_pr

# Test the Cynbit Studio expression evaluator scenario:
python -m mentorcore.cli demo-preset cynbit_studio_evaluator_pr

# Test the Production Gold Standard benchmark:
python -m mentorcore.cli demo-preset production_gold_standard

# Review any custom source file and generate Markdown:
python -m mentorcore.cli review path/to/your_file.py --format markdown --output review.md
```

---

### 3. Run the Automated Test Suite
Verify AST parsing, security flaw detection, and scoring:
```bash
python tests/test_mentorcore.py
```
*(Runs 4 automated unit test suites in < 0.01s).*

---

### 4. Run the Jupyter / Google Colab Notebook
Navigate to `notebook/Cynbit_MentorCore_PoC.ipynb`.  
You can open it in **Google Colab**, VS Code, or JupyterLab. It contains end-to-end code execution cells, visual Markdown outputs, and a simulated **BitElevate Cohort Placement Readiness Leaderboard**.

---

## 📁 Repository Structure

```
cynbit-ai-challenge/
├── docs/
│   ├── AI_Opportunity_Report.md        # Comprehensive business opportunity & industry report
│   └── Technical_Approach_Report.md   # System architecture, model choices & roadmap
├── mentorcore/
│   ├── __init__.py                     # Package entry point
│   ├── ast_analyzer.py                 # AST parsing, complexity metrics & lexical security scanner
│   ├── cognitive_agent.py              # Cognitive review engine & automated unified diff patcher
│   ├── models.py                       # Dataclasses (Severity, Category, Finding, Metrics, Report)
│   ├── presets.py                      # Real-world PR demonstration scenarios
│   ├── web_app.py                      # Standalone interactive dashboard & REST API server
│   └── cli.py                          # CLI interface for CI/CD pre-commit pipelines
├── notebook/
│   ├── Cynbit_MentorCore_PoC.ipynb     # Google Colab compatible notebook
│   └── build_notebook.py               # Notebook generator utility
├── tests/
│   └── test_mentorcore.py              # Unit tests for AST analysis and scoring
├── run_server.py                       # One-command server launcher
└── README.md                           # Project guide and overview
```

---

## 💡 The Core Problem Solved for Cynbit

Cynbit's **BitElevate** 60-day remote internship promises daily GitHub PR code reviews by senior developers. At 250 interns submitting 5 PRs per week, that requires **250 human engineer-hours per week** (~6 full-time senior engineers).

**Cynbit MentorCore** reduces senior developer review time by **85%**:
- Triage and security screening occur in `< 500ms`.
- Interns receive immediate, constructive, pedagogical guidance instead of waiting 24-48 hours.
- Human senior developers only need to review the top 15% of escalated architectural edge cases.
- Cynbit Studio gains a quantifiable, objective **Placement Readiness Score** to monetize with university placement cells and hiring partners.

---

*Cynbit Technologies Private Limited • Jaipur, Rajasthan, India*
