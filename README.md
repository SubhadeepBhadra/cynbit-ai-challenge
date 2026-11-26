# Cynbit MentorCore: Code Review & Mentorship Automation

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status: Functional PoC](https://img.shields.io/badge/Status-Functional%20PoC-emerald.svg)]()
[![Platform: BitElevate & Cynbit Studio](https://img.shields.io/badge/Target-BitElevate%20%7C%20Cynbit%20Studio-cyan.svg)](https://www.cynbit.in/)

Autonomous code review and developer feedback engine built for **[Cynbit Technologies](https://www.cynbit.in/)** (Jaipur, India).

Designed to address the senior developer review bottleneck in Cynbit's **BitElevate** 60-day remote internship and power the candidate assessment metrics inside **Cynbit Studio**.

---

## The Operational Problem

Cynbit operates both as a software engineering agency and as the builder of products like **BitElevate**, **Cynbit Studio**, **Revio**, and **TenantEase**.

BitElevate's primary promise to students is **daily GitHub pull request reviews by senior engineers**. 
- In a cohort of 250 interns submitting ~5 PRs every week, that is 1,250 reviews per week.
- At an average of 12 minutes per review, that requires **250 engineering hours every week**—the equivalent of six full-time senior developers doing nothing except reviewing student pull requests.
- Most junior submissions stumble on identical mistakes: raw SQL interpolation, hardcoded Stripe or database secrets, unclosed file descriptors, bare `except:` blocks, and $O(N^2)$ loops.

Pulling senior staff engineers off client architecture to repeatedly point out these anti-patterns creates severe burnout and caps cohort sizes.

**Cynbit MentorCore** acts as an automated first-pass reviewer. It parses the Abstract Syntax Tree (AST), runs deterministic security checks in sub-milliseconds, computes cyclomatic complexity, and generates constructive, humanized feedback alongside clean unified diff patches.

```
Incoming Pull Request (GitHub Webhook / Studio API)
       │
       ▼
[Stage 1: Deterministic AST Parser (<10ms, $0.00)]
  • Python AST visitor computes cyclomatic complexity & Halstead maintainability
  • Lexical scanners detect SQL injection, exposed API keys, and unclosed files
       │
       ▼
[Stage 2: Pedagogical Feedback Synthesis]
  • Frames issues around core CS principles rather than terse linter complaints
  • Tailored to junior developers (explaining WHY the bug matters in production)
       │
       ▼
[Stage 3: Patch & Scoring Engine]
  • Generates copy-pasteable unified diffs
  • Computes composite 0-100 Placement Readiness Score for Cynbit Studio
```

---

## Deliverables in This Repository

1. **[AI Opportunity Report](docs/AI_Opportunity_Report.md):** Analysis of Cynbit's business units (BitElevate, Cynbit Studio, Revio, TenantEase, and Client Agency Engineering), evaluating 5 high-impact AI/ML opportunities with an objective scoring matrix and ROI breakdown.
2. **[Technical Approach Report](docs/Technical_Approach_Report.md):** System architecture, model tiering (AST fast-filter vs. LLM inference), context caching, Pydantic schemas, and a 6-month implementation roadmap.
3. **[MentorCore Engine (`mentorcore/`)](mentorcore/):** Working Python package with zero external pip dependencies. Includes AST analyzer, rule engine, cognitive synthesis agent, and real-world PR presets.
4. **[Interactive Web Application (`run_server.py`)](run_server.py):** Dark-mode browser dashboard with a live code editor, score visualizers, expandable inline annotations, and unified diff preview.
5. **[Google Colab / Jupyter Notebook](notebook/Cynbit_MentorCore_PoC.ipynb):** Self-contained executable notebook with end-to-end review tests and a simulated BitElevate cohort readiness leaderboard.
6. **[Automated Unit Tests](tests/test_mentorcore.py):** Fast regression test suite (100% passing in < 0.01s).

---

## Quickstart

MentorCore uses Python's standard library. No `pip install` required.

### 1. Run the Interactive Web Dashboard
```bash
python run_server.py 8080
```
Open your browser at **`http://localhost:8080/`**.
- Select a preset (e.g., *BitElevate Payment PR with SQLi & Secrets*, *Expression Evaluator with `eval()` RCE*, or *Dhawan Nama's Production Gold Standard*).
- Click **Run MentorCore Review** to inspect scores, inline explanations, and the generated diff.
- Export findings to Markdown with one click.

### 2. Command-Line Interface (CLI)
```bash
# Set PYTHONPATH
export PYTHONPATH="."   # Linux/macOS
$env:PYTHONPATH="."     # Windows PowerShell

# Run built-in demo scenarios
python -m mentorcore.cli demo-preset bitelevate_intern_payment_pr
python -m mentorcore.cli demo-preset production_gold_standard

# Review any local Python file and output markdown
python -m mentorcore.cli review path/to/script.py --format markdown --output review.md
```

### 3. Run Automated Tests
```bash
python tests/test_mentorcore.py
```

### 4. Interactive Notebook
Open [`notebook/Cynbit_MentorCore_PoC.ipynb`](notebook/Cynbit_MentorCore_PoC.ipynb) in VS Code, Jupyter, or upload directly to Google Colab.

---

## Scoring Model: Placement Readiness Index

MentorCore computes a composite score (0–100) intended for **Cynbit Studio** hiring benchmarks:

$$\text{Readiness Score} = 0.40 \cdot S_{\text{sec}} + 0.25 \cdot S_{\text{perf}} + 0.20 \cdot S_{\text{arch}} + 0.15 \cdot \text{MI}_{\text{norm}}$$

* **85 - 100:** Production Ready (Approved for Merge)
* **70 - 84:** Acceptable with Minor Revisions
* **50 - 69:** Needs Significant Refactoring
* **< 50 (or any Critical flaw):** Blocked: Critical Security/Reliability Flaws

---

## Project Structure

```
cynbit-ai-challenge/
├── docs/
│   ├── AI_Opportunity_Report.md        # Industry analysis & strategic opportunities
│   └── Technical_Approach_Report.md   # Architectural blueprint & execution plan
├── mentorcore/
│   ├── __init__.py                     # Package entry point
│   ├── ast_analyzer.py                 # AST parsing, complexity & vulnerability scanner
│   ├── cognitive_agent.py              # Pedagogical feedback & diff patch generator
│   ├── models.py                       # Dataclasses & evaluation schemas
│   ├── presets.py                      # Real-world PR demonstration scenarios
│   ├── web_app.py                      # Interactive HTTP web dashboard & REST API
│   └── cli.py                          # CLI runner for CI/CD checks
├── notebook/
│   ├── Cynbit_MentorCore_PoC.ipynb     # Executable Google Colab / Jupyter notebook
│   └── build_notebook.py               # Notebook generator script
├── tests/
│   └── test_mentorcore.py              # Automated test suite
├── run_server.py                       # Single-command web server launcher
├── .gitignore                          # Clean git ignore configuration
└── README.md                           # Documentation and usage guide
```

---

*Cynbit Technologies Private Limited • Jaipur, Rajasthan, India*
