# Cynbit Technologies: AI/ML Challenge Deliverables

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status: Functional PoC](https://img.shields.io/badge/Status-Functional%20PoC-emerald.svg)]()
[![Platform: BitElevate & Cynbit Studio](https://img.shields.io/badge/Target-BitElevate%20%7C%20Cynbit%20Studio-cyan.svg)](https://www.cynbit.in/)

Repository containing the analysis, technical architecture, and working Proof of Concept for **[Cynbit Technologies](https://www.cynbit.in/)** (Jaipur, India).

The project addresses the senior developer review bottleneck in Cynbit's **BitElevate** 60-day remote internship and introduces automated placement readiness scoring for **Cynbit Studio**.

---

## 📌 Required Deliverables Mapping

| # | Deliverable | Description | Location in Repo |
|---|---|---|---|
| **1** | **AI Opportunity Report** | Industry analysis detailing high-value AI/ML opportunities for Cynbit, comparative scoring matrix, and ROI projections. | 📄 [AI_Opportunity_Report.md](AI_Opportunity_Report.md) |
| **2** | **AI/ML Proof of Concept** | Functional demo & code prototype: interactive web app, REST API, CLI, and Google Colab ready notebook. | 💻 [app.py](app.py) & [Cynbit_MentorCore_PoC.ipynb](Cynbit_MentorCore_PoC.ipynb) |
| **3** | **Technical Approach Report** | Technical document covering hybrid AST/LLM model choices, data pipeline, prompt engineering, and execution plan. | 📄 [Technical_Approach_Report.md](Technical_Approach_Report.md) |

---

## 🎯 The Operational Problem & The Chosen Solution

Cynbit operates both as an IT engineering agency and as a product builder (**BitElevate**, **Cynbit Studio**, **Revio**, **TenantEase**).

In **BitElevate**, Cynbit promises **daily GitHub pull request reviews by senior engineers**.
- In a cohort of 250 interns submitting ~5 PRs every week, that is 1,250 reviews per week.
- At an average of 12 minutes per review, that requires **250 engineering hours every week**—equivalent to six full-time senior developers doing nothing except reviewing student pull requests.
- Most junior submissions stumble on identical mistakes: raw SQL interpolation, hardcoded secrets, unclosed file descriptors, bare `except:` blocks, and $O(N^2)$ loops.

Pulling senior staff engineers off client architecture to repeatedly point out these anti-patterns causes severe burnout and caps cohort sizes.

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

## 🚀 How to Run the Proof of Concept

MentorCore is built using Python's standard library with zero external pip dependencies.

### 1. Interactive Web Application & REST API
Run the single-command app:
```bash
python app.py 8080
```
Open **`http://localhost:8080/`** in your browser.
- Select a preset (e.g., *BitElevate Payment PR with SQLi & Secrets*, *Expression Evaluator with `eval()` RCE*, or *Dhawan Nama's Production Gold Standard*).
- Click **Run MentorCore Review** to view scores, inline explanations, and the generated diff.
- Export findings to Markdown with one click.

### 2. Google Colab / Jupyter Notebook
Open **[`Cynbit_MentorCore_PoC.ipynb`](Cynbit_MentorCore_PoC.ipynb)** in VS Code, JupyterLab, or upload directly to Google Colab. It contains end-to-end code cells and a simulated **BitElevate Cohort Placement Readiness Leaderboard**.

### 3. Command-Line Interface (CLI)
```bash
# Set PYTHONPATH to project root
export PYTHONPATH="."   # Linux/macOS
$env:PYTHONPATH="."     # Windows PowerShell

# Run built-in demo scenarios
python -m mentorcore.cli demo-preset bitelevate_intern_payment_pr
python -m mentorcore.cli demo-preset production_gold_standard

# Review any custom Python file
python -m mentorcore.cli review path/to/script.py --format markdown
```

---

## 📊 Placement Readiness Scoring Formula

To power candidate benchmarking in **Cynbit Studio**, MentorCore calculates a composite score (0–100):

$$\text{Readiness Score} = 0.40 \cdot S_{\text{sec}} + 0.25 \cdot S_{\text{perf}} + 0.20 \cdot S_{\text{arch}} + 0.15 \cdot \text{MI}_{\text{norm}}$$

* **85 - 100:** Production Ready (Approved for Merge)
* **70 - 84:** Acceptable with Minor Revisions
* **50 - 69:** Needs Significant Refactoring
* **< 50 (or any Critical flaw):** Blocked: Critical Security/Reliability Flaws

---

## 📁 Repository Structure

```
cynbit-ai-challenge/
├── AI_Opportunity_Report.md        # Deliverable 1: Industry analysis & opportunity report
├── Technical_Approach_Report.md   # Deliverable 3: System architecture & roadmap
├── Cynbit_MentorCore_PoC.ipynb     # Deliverable 2: Google Colab / Jupyter notebook
├── app.py                          # Deliverable 2: Web demo & REST API launcher
├── mentorcore/                     # Core AST & cognitive review engine
│   ├── ast_analyzer.py
│   ├── cognitive_agent.py
│   ├── models.py
│   ├── presets.py
│   ├── web_app.py
│   └── cli.py
├── .gitignore
└── README.md
```

---

*Cynbit Technologies Private Limited • Jaipur, Rajasthan, India*
