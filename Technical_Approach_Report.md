# Technical Approach Report: Architecture, AI/ML Pipeline & Execution Strategy

**System Name:** Cynbit MentorCore Engine  
**Target Deployments:** BitElevate (Internship Engine), Cynbit Studio (Skill Assessment), & Cynbit Core CI/CD  
**Document Classification:** Technical Architecture & System Specification  
**Author:** AI Engineering & Innovation Initiative  

---

## 1. Architectural Blueprint & System Overview

Cynbit MentorCore uses a **hybrid multi-stage cognitive architecture**. Rather than treating code review as an unstructured prompt sent to a monolithic LLM, MentorCore splits code analysis into two synchronized layers:
1. **Deterministic Static & AST Analysis Layer (Sub-millisecond, Zero-Token):** Parses lexical tokens and syntax trees, computes cyclomatic complexity, Halstead volume, maintainability indices, and scans for hardcoded secrets and unparameterized SQL via deterministic AST visitors and regex grammars.
2. **Cognitive Pedagogical Reasoning Layer (LLM Agentic Pipeline):** Synthesizes AST findings, analyzes multi-file architectural intent, formats pedagogical explanations tailored to the developer's experience tier, and generates unified diff patches.

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                INGESTION LAYER                                         │
│   • GitHub Webhook (pull_request.opened / synchronize)                                 │
│   • Cynbit Studio Browser Code Editor API (POST /api/review)                           │
│   • CLI / Pre-commit Tooling (CI/CD Pipeline)                                          │
└──────────────────────────────────────────┬─────────────────────────────────────────────┘
                                           │
                                           ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        STAGE 1: DETERMINISTIC AST ANALYZER                             │
│   • Syntax Parsing (ast.parse)            • Cyclomatic Complexity Calculation          │
│   • Halstead Maintainability Index        • Insecure Builtin Detection (eval, exec)    │
│   • Lexical Credential & Token Scanner    • Unclosed File / Resource Leak Detection    │
└──────────────────────────────────────────┬─────────────────────────────────────────────┘
                                           │
                       Signals, Line Annotations & Complexity
                                           │
                                           ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                    STAGE 2: COGNITIVE PEDAGOGICAL AGENT (LLM)                          │
│   • Model: Gemini 1.5 Flash (Tier 1 Triage) / Gemini 1.5 Pro (Deep Architecture)      │
│   • Prompt Pipeline: System Persona (Senior Staff Mentor) + Few-Shot OWASP Guides      │
│   • AST Context Injection (Pruning irrelevant tokens, focusing on hot regions)         │
│   • Structured Output: Pydantic JSON Schema Validation                                 │
└──────────────────────────────────────────┬─────────────────────────────────────────────┘
                                           │
                                           ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                       STAGE 3: SYNTHESIS & REPORT ENGINE                               │
│   • Difflib Unified Patch Generator       • Multi-Factor Placement Readiness Scoring   │
│   • Automated Curated Learning Path       • GitHub PR Comment Bot / Webhook Callback   │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Model Selection & Cost-Performance Optimization

In code review, low latency and strict adherence to structured outputs are paramount. A naive approach of sending full repositories to top-tier frontier models (e.g. GPT-4o or Claude 3.5 Sonnet) incurs prohibitive costs and excessive latency (~15-30s per PR).

We adopt a **tiered routing strategy**:

| Model Tier | Model Chosen | Role in Pipeline | Latency | Cost per 1k PRs | Rationale |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Tier 0** | Native Python AST (`ast`, `re`) | Pre-filtering, complexity scoring, secret detection, syntax validation | < 10ms | **₹0.00** | Zero latency, eliminates 60% of unnecessary LLM calls if code fails basic syntax compilation. |
| **Tier 1** | **Gemini 1.5 Flash / Claude 3.5 Haiku** | General PR triage, inline line-by-line annotations, standard bug explanations | ~500ms - 1.2s | **~₹120** ($1.40) | Sub-second speed, 1M token context window, native JSON mode, cost-effective for daily intern PRs. |
| **Tier 2 (Escalation)** | **Gemini 1.5 Pro / Claude 3.5 Sonnet** | Complex multi-file architectural refactoring, subtle concurrency race conditions | ~3s - 6s | **~₹850** ($10.20) | Triggered only when cyclomatic complexity > 12 or high-severity vulnerabilities require deep semantic verification. |

### Context Window & Prompt Caching Strategy
For repositories with multi-file changes, MentorCore leverages **Context Caching**. Static system prompts (Cynbit engineering standards, OWASP guidelines, and repo architecture overview) are cached at the provider level, reducing input token billing by up to **75%** on subsequent PR reviews.

---

## 3. Data Pipeline & GitHub Integration Workflow

```
[Developer pushes commit] 
       │
       ▼
[GitHub sends Webhook Payload] ──> [FastAPI / Lambda Receiver]
                                           │
                                           ▼
                                [Fetch Git Diff & Base Tree]
                                           │
                                           ▼
                              [AST Pre-analysis & Complexity]
                                           │
                                ┌──────────┴──────────┐
                                │                     │
                         [Syntax Error?]      [Valid Syntax]
                                │                     │
                                ▼                     ▼
                       [Instant Fast-Fail]    [Cognitive LLM Pass]
                                │                     │
                                └──────────┬──────────┘
                                           │
                                           ▼
                                [Format Inline PR Comments]
                                           │
                                           ▼
                              [Post to GitHub via API]
```

1. **Webhook Ingestion:** The GitHub App listens for `pull_request.opened` and `pull_request.synchronize` events.
2. **Payload Extraction:** Extracts author metadata, base branch, head branch, and changed files diff.
3. **AST Token Pruning:** For large files, unchanged blocks are collapsed into structural signatures (`def method_name(...): ...`), leaving changed lines and immediate parent scope intact to minimize token footprint.
4. **Structured JSON Validation:** LLM responses are enforced using JSON Schema / Pydantic models. If an output violates schema, the fallback deterministic formatter completes the response.
5. **PR Annotation Injection:** The engine uses GitHub's `POST /repos/{owner}/{repo}/pulls/{pull_number}/comments` endpoint to attach comments directly to the relevant line in the GitHub pull request diff.

---

## 4. Prompt Engineering & Pedagogical Alignment

Junior developers are demoralized by terse, punitive linter messages. A critical design feature of MentorCore is its **Pedagogical Alignment Prompting**:

### System Prompt Specification
```
You are a Senior Staff Software Engineer and dedicated mentor at Cynbit Technologies (Jaipur, India).
You are reviewing a pull request submitted by a junior developer / BitElevate intern.

Your mission is twofold:
1. Protect production systems from security vulnerabilities, race conditions, and performance degradation.
2. Educate the developer with empathy, precision, and clarity.

Guidelines for Review:
- Never just say "this is wrong". Explain the underlying computer science principle (e.g. why string concatenation in a loop is O(N^2) memory reallocation).
- Connect findings to practical production consequences (e.g. "If an unclosed file handler runs on our production AWS node, operating system file descriptors will exhaust, causing service outages").
- Always provide an actionable, copy-pasteable unified diff illustrating the clean architecture approach.
- Maintain a constructive, empowering tone: praise good modular intent, then explain the necessary hardening steps.
```

---

## 5. Quantitative Metric: Cynbit Placement Readiness Index

To power **Cynbit Studio**, MentorCore calculates a composite score:

$$\text{Readiness Score} = 0.40 \cdot S_{\text{sec}} + 0.25 \cdot S_{\text{perf}} + 0.20 \cdot S_{\text{arch}} + 0.15 \cdot \text{MI}_{\text{norm}}$$

Where:
* $S_{\text{sec}}$ = Security Score (deductions for OWASP flaws, hardcoded secrets, injection risks).
* $S_{\text{perf}}$ = Performance Score (deductions for quadratic loops, redundant I/O, excessive cyclomatic branching).
* $S_{\text{arch}}$ = Architectural Score (modularity, adherence to Single Responsibility Principle, separation of concerns).
* $\text{MI}_{\text{norm}}$ = Normalized Maintainability Index based on Halstead volume and lines of code.

### Tier Classification
* **85 - 100:** *Production Ready* (Approved for Merge).
* **70 - 84:** *Acceptable with Minor Revisions*.
* **50 - 69:** *Needs Significant Refactoring*.
* **< 50 (or any Critical flaw):** *Blocked: Critical Security/Reliability Flaws*.

---

## 6. Execution Plan & Phased Roadmap

```
Month 1: Prototype & Benchmarking (Completed in PoC)
  ├── AST analyzer & deterministic rule engine
  ├── Cognitive review agent & diff synthesizer
  └── Standalone Web Dashboard & CLI

Month 2: BitElevate GitHub App Pilot (Alpha)
  ├── Deploy GitHub App bot to BitElevate private clone repos
  ├── Pilot across Batch #5 (50 interns)
  └── Human-in-the-loop review: senior engineers rate AI reviews (thumbs up/down)

Month 3: Cynbit Studio Integration (Beta)
  ├── Embed MentorCore into Cynbit Studio's online code assessment sandbox
  ├── Real-time candidate evaluation & automated placement readiness dashboard
  └── Fine-tune prompt weights based on senior engineer feedback

Months 4-5: Multi-Language & CI/CD Agency Rollout
  ├── Expand AST visitors from Python to TypeScript/JavaScript, Go, and Java
  ├── Integrate as pre-commit hook across Cynbit client software projects
  └── Enterprise telemetry (latency tracking, false positive monitoring)

Month 6: Commercial B2B Product Launch
  ├── Package Cynbit Studio + MentorCore as B2B SaaS for university placement cells
  └── Introduce automated mock technical interview voice agent integration
```

---

## 7. Security, Privacy & Zero-Retention Compliance

Because MentorCore handles client and student source code, strict data governance is mandatory:
1. **Zero Data Retention (ZDR):** All LLM inference contracts must specify that prompts and completions are never retained for model training.
2. **Pre-Inference Secret Scrubbing:** If a hardcoded secret (AWS key, Stripe key, JWT) is identified in Stage 1, it is replaced with `[REDACTED_SECRET]` before the code snippet is sent to the LLM, preventing accidental exposure of sensitive keys over external APIs.
3. **Sandboxed Execution:** Code execution for dynamic verification runs inside ephemeral Docker/gVisor containers with network egress completely disabled.
