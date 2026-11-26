"""
AST & Static Code Analyzer for Cynbit MentorCore.
Extracts code syntax trees, complexity metrics, and semantic structural signals.
"""

import ast
import re
import math
from typing import List, Dict, Any, Tuple, Optional
from .models import CodeFinding, Severity, Category, CodeMetrics


class CodeComplexityVisitor(ast.NodeVisitor):
    """Computes cyclomatic complexity and structural depth of Python AST."""

    def __init__(self):
        self.complexity = 1
        self.max_depth = 0
        self.current_depth = 0
        self.function_lengths: Dict[str, int] = {}
        self.bare_excepts: List[int] = []
        self.dangerous_calls: List[Tuple[str, int]] = []
        self.untyped_functions: List[str] = []
        self.missing_docstrings: List[str] = []
        self.unclosed_files: List[int] = []

    def generic_visit(self, node):
        super().generic_visit(node)

    def visit_If(self, node):
        self.complexity += 1
        self.current_depth += 1
        self.max_depth = max(self.max_depth, self.current_depth)
        self.generic_visit(node)
        self.current_depth -= 1

    def visit_For(self, node):
        self.complexity += 1
        self.current_depth += 1
        self.max_depth = max(self.max_depth, self.current_depth)
        self.generic_visit(node)
        self.current_depth -= 1

    def visit_While(self, node):
        self.complexity += 1
        self.current_depth += 1
        self.max_depth = max(self.max_depth, self.current_depth)
        self.generic_visit(node)
        self.current_depth -= 1

    def visit_ExceptHandler(self, node):
        self.complexity += 1
        if node.type is None:
            self.bare_excepts.append(node.lineno)
        self.generic_visit(node)

    def visit_BoolOp(self, node):
        self.complexity += len(node.values) - 1
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        end_lineno = getattr(node, "end_lineno", node.lineno)
        length = end_lineno - node.lineno + 1
        self.function_lengths[node.name] = length

        if not ast.get_docstring(node):
            self.missing_docstrings.append(node.name)

        if node.returns is None:
            self.untyped_functions.append(node.name)

        self.current_depth += 1
        self.max_depth = max(self.max_depth, self.current_depth)
        self.generic_visit(node)
        self.current_depth -= 1

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name):
            if node.func.id in ("eval", "exec", "__import__"):
                self.dangerous_calls.append((node.func.id, node.lineno))
            elif node.func.id == "open":
                self.unclosed_files.append(node.lineno)
        self.generic_visit(node)


class ASTAnalyzer:
    """Orchestrates AST parsing and metric computation."""

    def analyze(self, code: str, language: str = "python") -> Tuple[CodeMetrics, List[CodeFinding], Dict[str, Any]]:
        raw_lines = code.splitlines()
        total_lines = len(raw_lines)
        code_lines = len([l for l in raw_lines if l.strip() and not l.strip().startswith("#")])
        comment_lines = len([l for l in raw_lines if l.strip().startswith("#")])

        findings: List[CodeFinding] = []
        meta: Dict[str, Any] = {}

        if language.lower() in ("python", "py"):
            metrics, py_findings, meta = self._analyze_python(code, raw_lines, total_lines, code_lines, comment_lines)
            findings.extend(py_findings)
        else:
            metrics, generic_findings, meta = self._analyze_generic(code, raw_lines, total_lines, code_lines, comment_lines, language)
            findings.extend(generic_findings)

        return metrics, findings, meta

    def _analyze_python(
        self, code: str, raw_lines: List[str], total_lines: int, code_lines: int, comment_lines: int
    ) -> Tuple[CodeMetrics, List[CodeFinding], Dict[str, Any]]:
        findings: List[CodeFinding] = []
        meta: Dict[str, Any] = {}

        try:
            tree = ast.parse(code)
            visitor = CodeComplexityVisitor()
            visitor.visit(tree)
            cyclomatic = visitor.complexity
            max_depth = visitor.max_depth
            meta["functions"] = visitor.function_lengths
            meta["max_depth"] = max_depth
            meta["syntax_valid"] = True

            # 1. Dangerous calls (eval/exec)
            for call_name, lineno in visitor.dangerous_calls:
                snippet = raw_lines[lineno - 1] if 0 < lineno <= len(raw_lines) else f"{call_name}(...)"
                findings.append(
                    CodeFinding(
                        id=f"SEC-DANGEROUS-{lineno}",
                        title=f"Critical Security Risk: Unsafe Dynamic Code Execution (`{call_name}`)",
                        description=f"Direct invocation of `{call_name}()` detected on line {lineno}. This allows arbitrary code execution.",
                        pedagogical_explanation=(
                            f"In production backend engineering, dynamic execution like `{call_name}()` exposes your application "
                            f"to Remote Code Execution (RCE). An attacker providing crafted inputs can execute system shell commands "
                            f"or compromise host credentials. Replace this with a deterministic parser, schema validator, or lookup dictionary."
                        ),
                        severity=Severity.CRITICAL,
                        category=Category.SECURITY,
                        line_number=lineno,
                        original_snippet=snippet,
                        replacement_snippet=f"# Refactored: use safe parsing (e.g., json.loads or ast.literal_eval)",
                        learning_concept="OWASP Top 10: Insecure Deserialization & Code Injection",
                    )
                )

            # 2. Bare excepts
            for lineno in visitor.bare_excepts:
                snippet = raw_lines[lineno - 1] if 0 < lineno <= len(raw_lines) else "except:"
                findings.append(
                    CodeFinding(
                        id=f"BP-BARE-EXCEPT-{lineno}",
                        title="Anti-Pattern: Indiscriminate Exception Catching (`bare except`)",
                        description=f"A bare `except:` block was found on line {lineno}.",
                        pedagogical_explanation=(
                            "Catching all exceptions indiscriminately masks critical bugs, including KeyboardInterrupt, MemoryError, "
                            "and typos in variable names (NameError). In production services, always catch specific exceptions "
                            "(e.g., `except ValueError as err:`) and log the stack trace with structured logging."
                        ),
                        severity=Severity.MAJOR,
                        category=Category.BEST_PRACTICE,
                        line_number=lineno,
                        original_snippet=snippet,
                        replacement_snippet="except Exception as exc:  # Explicit exception handling with telemetry",
                        learning_concept="Fail-Safe Exception Handling & Production Observability",
                    )
                )

            # 3. Long functions
            for fn_name, fn_len in visitor.function_lengths.items():
                if fn_len > 40:
                    findings.append(
                        CodeFinding(
                            id=f"ARCH-LONG-FN-{fn_name}",
                            title=f"Architectural Smell: Monolithic Function `{fn_name}` ({fn_len} lines)",
                            description=f"Function `{fn_name}` spans {fn_len} lines, violating the Single Responsibility Principle.",
                            pedagogical_explanation=(
                                f"Long routines introduce cognitive debt, hinder unit test coverage, and create brittle regression surfaces. "
                                f"At Cynbit, we enforce modular domain decomposition. Decompose `{fn_name}` into focused helper functions "
                                f"handling single tasks (e.g., input validation, business logic calculation, response formatting)."
                            ),
                            severity=Severity.MINOR,
                            category=Category.ARCHITECTURE,
                            line_number=None,
                            original_snippet=f"def {fn_name}(...):  # {fn_len} lines",
                            replacement_snippet=f"# Split into focused sub-routines adhering to SRP",
                            learning_concept="Single Responsibility Principle (SOLID) & Clean Architecture",
                        )
                    )

            # 4. Deep nesting depth
            if max_depth > 3:
                findings.append(
                    CodeFinding(
                        id=f"ARCH-NESTING-DEPTH",
                        title=f"High Cognitive Complexity: Nesting Level {max_depth}",
                        description=f"The code exhibits deeply nested control structures (depth of {max_depth}).",
                        pedagogical_explanation=(
                            "Deeply nested `if/for/while` blocks (the 'Arrow Anti-Pattern') make branch testing exponential and code hard to read. "
                            "Use Guard Clauses (early returns) and extract nested inner loops into helper methods to flatten the structure."
                        ),
                        severity=Severity.MINOR,
                        category=Category.ARCHITECTURE,
                        line_number=None,
                        original_snippet="if condition:\n    if sub_condition:\n        for item in items:",
                        replacement_snippet="# Use guard clauses:\nif not condition:\n    return\nif not sub_condition:\n    return",
                        learning_concept="Guard Clauses & Cyclomatic Complexity Reduction",
                    )
                )

        except SyntaxError as e:
            cyclomatic = 5
            meta["syntax_valid"] = False
            meta["syntax_error"] = str(e)
            findings.append(
                CodeFinding(
                    id="SYNTAX-ERR",
                    title="Syntax Error: Code Fails Compilation",
                    description=f"Python syntax error at line {e.lineno}: {e.msg}",
                    pedagogical_explanation="Code must be syntactically valid before any test suite or automated CI pipeline can run.",
                    severity=Severity.CRITICAL,
                    category=Category.BEST_PRACTICE,
                    line_number=e.lineno,
                    original_snippet=e.text or "",
                    replacement_snippet="# Fix syntax error",
                    learning_concept="Python Lexical Grammar & AST Parsing",
                )
            )

        # Lexical heuristics for secrets, SQL injection, and resource leaks
        lexical_findings = self._scan_lexical_patterns(code, raw_lines)
        findings.extend(lexical_findings)

        metrics = self._calculate_metrics(total_lines, code_lines, comment_lines, cyclomatic, findings)
        return metrics, findings, meta

    def _analyze_generic(
        self, code: str, raw_lines: List[str], total_lines: int, code_lines: int, comment_lines: int, language: str
    ) -> Tuple[CodeMetrics, List[CodeFinding], Dict[str, Any]]:
        findings = self._scan_lexical_patterns(code, raw_lines)
        cyclomatic = max(1, len(re.findall(r"\b(if|else if|for|while|case|catch|&&|\|\|)\b", code)))
        meta = {"syntax_valid": True, "language": language}
        metrics = self._calculate_metrics(total_lines, code_lines, comment_lines, cyclomatic, findings)
        return metrics, findings, meta

    def _scan_lexical_patterns(self, code: str, raw_lines: List[str]) -> List[CodeFinding]:
        findings: List[CodeFinding] = []

        # 1. Hardcoded Secrets / API Keys
        # Matches any variable name containing key, secret, token, password, credential, etc. assigned a literal string
        secret_regex = re.compile(
            r"""(?i)\b[a-zA-Z0-9_]*(key|secret|token|password|auth|jwt)[a-zA-Z0-9_]*\s*=\s*['"][a-zA-Z0-9_\-\.\/]{8,}['"]"""
        )
        for i, line in enumerate(raw_lines, 1):
            if secret_regex.search(line) and not line.strip().startswith("#"):
                findings.append(
                    CodeFinding(
                        id=f"SEC-SECRET-{i}",
                        title="Critical Security Leak: Hardcoded Credential or API Secret",
                        description=f"Potential credential or sensitive token committed directly on line {i}.",
                        pedagogical_explanation=(
                            "Never commit credentials, API keys, or private secrets into source control. Once pushed, "
                            "git history retains secrets indefinitely and automated scraping bots can compromise your infrastructure in minutes. "
                            "Always use environment variables via `os.environ.get()` or a secure secret manager (e.g. AWS Secrets Manager, Doppler, Vault)."
                        ),
                        severity=Severity.CRITICAL,
                        category=Category.SECURITY,
                        line_number=i,
                        original_snippet=line.strip(),
                        replacement_snippet="import os\nAPI_KEY = os.environ.get('CYNBIT_SERVICE_KEY')",
                        learning_concept="12-Factor App: Configuration via Environment Variables",
                    )
                )

        # 2. SQL Injection Patterns (f-strings, % formatting, or string concatenation for SQL queries)
        sql_regexes = [
            (re.compile(r"""(?i)f['"].*\b(SELECT|INSERT|UPDATE|DELETE|DROP|ALTER)\b.*\{.*\}"""), "F-String Formatted Raw SQL Query (SQLi)"),
            (re.compile(r"""(?i)['"].*\b(SELECT|INSERT|UPDATE|DELETE|DROP|ALTER)\b.*%s.*%\s*\(?"""), "Unparameterized String Formatted SQL (SQLi)"),
            (re.compile(r"""(?i)['"].*\b(SELECT|INSERT|UPDATE|DELETE|DROP|ALTER)\b.*\+\s*[a-zA-Z_]"""), "String Concatenated Raw SQL Query (SQLi)"),
            (re.compile(r"""(?i)(execute|cursor\.execute)\s*\(\s*f['"].*"""), "Direct Execution of Interpolated SQL (SQLi)"),
        ]
        for rx, desc in sql_regexes:
            for i, line in enumerate(raw_lines, 1):
                if rx.search(line) and not line.strip().startswith("#"):
                    findings.append(
                        CodeFinding(
                            id=f"SEC-SQLI-{i}",
                            title=f"High Vulnerability: {desc}",
                            description=f"Raw SQL string interpolation detected on line {i}.",
                            pedagogical_explanation=(
                                "Concatenating user-supplied variables directly into SQL queries allows attackers to bypass authentication "
                                "and extract or drop entire databases via SQL Injection (SQLi). Always use parameterized queries or an ORM "
                                "(e.g., `cursor.execute('SELECT * FROM accounts WHERE id = ?', (account_id,))`)."
                            ),
                            severity=Severity.CRITICAL,
                            category=Category.SECURITY,
                            line_number=i,
                            original_snippet=line.strip(),
                            replacement_snippet="cursor.execute('SELECT * FROM accounts WHERE id = ?', (account_id,))",
                            learning_concept="OWASP Top 10: Parameterized Queries & Injection Prevention",
                        )
                    )

        # 3. Inefficient String Concat in Loops
        for i, line in enumerate(raw_lines, 1):
            if ("+=" in line and any(sym in line for sym in ('"', "'", "str("))) and any(kw in code for kw in ("for ", "while ")):
                findings.append(
                    CodeFinding(
                        id=f"PERF-STR-CONCAT-{i}",
                        title="Performance Bottleneck: Quadratic String Concatenation in Loop",
                        description=f"String accumulation using `+=` inside an iterative block detected on line {i}.",
                        pedagogical_explanation=(
                            "Strings in Python are immutable. Repeated `+=` concatenation inside a loop forces memory reallocation "
                            "and copying on every iteration, leading to $O(N^2)$ quadratic time complexity. "
                            "Instead, append strings or chunks to a list and use `''.join(chunks)` for linear $O(N)$ allocation."
                        ),
                        severity=Severity.MAJOR,
                        category=Category.PERFORMANCE,
                        line_number=i,
                        original_snippet=line.strip(),
                        replacement_snippet="parts.append(chunk)  # After loop: result = ''.join(parts)",
                        learning_concept="Memory Allocation, String Immutability & Big-O Optimization",
                    )
                )

        # 4. Unclosed resources / File operations without context manager
        for i, line in enumerate(raw_lines, 1):
            if re.search(r"""[a-zA-Z_0-9]+\s*=\s*open\s*\(.*\)""", line) and "with " not in line:
                findings.append(
                    CodeFinding(
                        id=f"RES-LEAK-{i}",
                        title="Resource Management Bug: File Opened Without Context Manager (`with`)",
                        description=f"Raw `open()` assignment on line {i} without a `with` block.",
                        pedagogical_explanation=(
                            "If an unhandled exception or early return occurs before `.close()` is called, the file descriptor remains open. "
                            "In high-concurrency production servers, this exhausts operating system file handles and causes service downtime. "
                            "Always encapsulate I/O in a context manager: `with open(...) as f:`."
                        ),
                        severity=Severity.MAJOR,
                        category=Category.BEST_PRACTICE,
                        line_number=i,
                        original_snippet=line.strip(),
                        replacement_snippet="with open(filepath, 'r') as file_obj:\n    data = file_obj.read()",
                        learning_concept="Context Managers (PEP 343) & OS Resource Lifecycle",
                    )
                )

        return findings

    def _calculate_metrics(
        self, total_lines: int, code_lines: int, comment_lines: int, cyclomatic: int, findings: List[CodeFinding]
    ) -> CodeMetrics:
        crit_count = sum(1 for f in findings if f.severity == Severity.CRITICAL)
        maj_count = sum(1 for f in findings if f.severity == Severity.MAJOR)
        min_count = sum(1 for f in findings if f.severity == Severity.MINOR)

        sec_findings = sum(1 for f in findings if f.category == Category.SECURITY)
        perf_findings = sum(1 for f in findings if f.category == Category.PERFORMANCE)
        arch_findings = sum(1 for f in findings if f.category == Category.ARCHITECTURE)

        sec_score = max(0, 100 - (crit_count * 30 + maj_count * 15))
        perf_score = max(20, 100 - (perf_findings * 25 + max(0, cyclomatic - 5) * 5))
        arch_score = max(30, 100 - (arch_findings * 20 + min_count * 5))

        loc = max(1, code_lines)
        vol_approx = loc * 5.0
        mi = 171.0 - (5.2 * math.log(max(1.0, vol_approx))) - (0.23 * cyclomatic) - (16.2 * math.log(max(1.0, loc)))
        mi_normalized = max(10.0, min(100.0, (mi / 171.0) * 100.0))

        overall = int((sec_score * 0.40) + (perf_score * 0.25) + (arch_score * 0.20) + (mi_normalized * 0.15))
        overall = max(0, min(100, overall))

        is_ready = crit_count == 0 and maj_count <= 1 and overall >= 75

        if overall >= 85 and crit_count == 0:
            tier = "Production Ready (Approved for Merge)"
        elif overall >= 70 and crit_count == 0:
            tier = "Acceptable with Minor Revisions"
        elif crit_count > 0:
            tier = "Blocked: Critical Security/Reliability Flaws"
        else:
            tier = "Needs Significant Refactoring"

        return CodeMetrics(
            total_lines=total_lines,
            code_lines=code_lines,
            comment_lines=comment_lines,
            cyclomatic_complexity=cyclomatic,
            maintainability_index=round(mi_normalized, 1),
            security_score=sec_score,
            performance_score=perf_score,
            architecture_score=arch_score,
            overall_readiness_score=overall,
            is_production_ready=is_ready,
            readiness_tier=tier,
        )
