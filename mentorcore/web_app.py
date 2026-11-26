"""
Standalone Web Application & REST API Server for Cynbit MentorCore.
Pure Python standard library implementation with modern interactive UI.
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import sys
from typing import Dict, Any

from .cognitive_agent import CognitiveMentorAgent
from .presets import PRESETS

agent = CognitiveMentorAgent()

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Cynbit MentorCore | Autonomous PR Reviewer & Code Mentor</title>
  <style>
    :root {
      --bg-primary: #0a0e17;
      --bg-secondary: #121826;
      --bg-card: #182234;
      --border-color: #26344d;
      --accent-blue: #3b82f6;
      --accent-cyan: #06b6d4;
      --accent-emerald: #10b981;
      --accent-rose: #f43f5e;
      --accent-amber: #f59e0b;
      --text-main: #f1f5f9;
      --text-muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background-color: var(--bg-primary);
      color: var(--text-main);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.5;
      padding: 0;
      margin: 0;
    }
    header {
      background: linear-gradient(135deg, #101728 0%, #17243d 100%);
      border-bottom: 1px solid var(--border-color);
      padding: 18px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .logo-container {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .brand-badge {
      background: linear-gradient(135deg, #3b82f6, #06b6d4);
      color: #fff;
      font-weight: 700;
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 0.95rem;
      letter-spacing: 0.5px;
    }
    .brand-title {
      font-size: 1.25rem;
      font-weight: 700;
      color: #fff;
    }
    .brand-subtitle {
      font-size: 0.8rem;
      color: var(--text-muted);
    }
    .header-links a {
      color: var(--accent-cyan);
      text-decoration: none;
      font-size: 0.88rem;
      margin-left: 20px;
      transition: color 0.2s;
    }
    .header-links a:hover {
      color: #fff;
    }
    .main-container {
      max-width: 1440px;
      margin: 0 auto;
      padding: 24px 32px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
    }
    @media (max-width: 1024px) {
      .main-container { grid-template-columns: 1fr; }
    }
    .panel {
      background-color: var(--bg-secondary);
      border: 1px solid var(--border-color);
      border-radius: 12px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .panel-title {
      font-size: 1.1rem;
      font-weight: 600;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border-color);
    }
    .form-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    label {
      font-size: 0.82rem;
      font-weight: 500;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    select, input, textarea {
      background-color: var(--bg-card);
      border: 1px solid var(--border-color);
      color: var(--text-main);
      padding: 10px 14px;
      border-radius: 8px;
      font-size: 0.9rem;
      outline: none;
      transition: border-color 0.2s;
    }
    select:focus, input:focus, textarea:focus {
      border-color: var(--accent-blue);
    }
    textarea {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.88rem;
      min-height: 400px;
      resize: vertical;
      line-height: 1.45;
    }
    .btn-row {
      display: flex;
      gap: 12px;
    }
    button {
      cursor: pointer;
      font-weight: 600;
      border: none;
      border-radius: 8px;
      padding: 10px 20px;
      font-size: 0.9rem;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: all 0.2s;
    }
    .btn-primary {
      background: linear-gradient(135deg, #2563eb, #1d4ed8);
      color: #fff;
      flex: 1;
    }
    .btn-primary:hover {
      background: linear-gradient(135deg, #3b82f6, #2563eb);
      transform: translateY(-1px);
    }
    .btn-secondary {
      background-color: var(--bg-card);
      color: var(--text-main);
      border: 1px solid var(--border-color);
    }
    .btn-secondary:hover {
      background-color: #243048;
    }
    /* Results View */
    .metric-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }
    .metric-card {
      background-color: var(--bg-card);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 14px;
      text-align: center;
    }
    .metric-val {
      font-size: 1.6rem;
      font-weight: 700;
      color: var(--text-main);
      margin-top: 4px;
    }
    .metric-label {
      font-size: 0.75rem;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .score-banner {
      background: linear-gradient(135deg, #1e293b, #0f172a);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .status-badge {
      display: inline-block;
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 0.8rem;
      font-weight: 600;
    }
    .badge-approved { background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid #059669; }
    .badge-blocked { background: rgba(244, 63, 94, 0.15); color: #fb7185; border: 1px solid #e11d48; }
    .badge-revisions { background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid #d97706; }
    
    .mentor-box {
      background-color: rgba(59, 130, 246, 0.08);
      border-left: 4px solid var(--accent-blue);
      border-radius: 0 8px 8px 0;
      padding: 16px;
    }
    .mentor-headline {
      font-weight: 600;
      color: #93c5fd;
      margin-bottom: 6px;
    }
    .mentor-text {
      font-size: 0.88rem;
      color: #cbd5e1;
      line-height: 1.6;
    }
    .finding-card {
      background-color: var(--bg-card);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 12px;
    }
    .finding-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }
    .finding-title {
      font-weight: 600;
      font-size: 0.95rem;
    }
    .tag {
      font-size: 0.7rem;
      padding: 2px 8px;
      border-radius: 4px;
      font-weight: 600;
      text-transform: uppercase;
    }
    .tag-CRITICAL { background: #991b1b; color: #fee2e2; }
    .tag-MAJOR { background: #92400e; color: #fef3c7; }
    .tag-MINOR { background: #1e3a8a; color: #dbeafe; }
    .finding-desc {
      font-size: 0.85rem;
      color: var(--text-muted);
      margin-bottom: 8px;
    }
    .finding-pedagogy {
      background-color: #0d1424;
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 0.83rem;
      color: #e2e8f0;
      margin-bottom: 8px;
      border-left: 3px solid var(--accent-cyan);
    }
    .diff-box {
      background-color: #070b12;
      border: 1px solid #1f293d;
      border-radius: 6px;
      padding: 10px;
      font-family: monospace;
      font-size: 0.82rem;
      overflow-x: auto;
      white-space: pre;
    }
    .diff-del { color: #f87171; }
    .diff-add { color: #4ade80; }
    .tabs {
      display: flex;
      gap: 8px;
      border-bottom: 1px solid var(--border-color);
      padding-bottom: 8px;
    }
    .tab {
      background: none;
      border: none;
      color: var(--text-muted);
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 0.85rem;
      cursor: pointer;
    }
    .tab.active {
      background-color: var(--bg-card);
      color: #fff;
    }
    .tab-content { display: none; }
    .tab-content.active { display: block; }
    #emptyState {
      text-align: center;
      padding: 80px 20px;
      color: var(--text-muted);
    }
  </style>
</head>
<body>

  <header>
    <div class="logo-container">
      <div class="brand-badge">CYNBIT AI</div>
      <div>
        <div class="brand-title">MentorCore</div>
        <div class="brand-subtitle">Autonomous PR Reviewer & Pedagogical Code Mentor for BitElevate & Cynbit Studio</div>
      </div>
    </div>
    <div class="header-links">
      <a href="https://www.cynbit.in/" target="_blank">Cynbit Technologies</a>
      <a href="/api/presets" target="_blank">Presets JSON API</a>
      <a href="#about" onclick="alert('Cynbit MentorCore v1.0\\nBuilt for automated daily PR reviews & junior developer acceleration.')">Architecture Info</a>
    </div>
  </header>

  <div class="main-container">
    <!-- LEFT PANEL: Code Submission & Controls -->
    <div class="panel">
      <div class="panel-title">
        <span>Pull Request Submission</span>
        <span style="font-size: 0.8rem; color: var(--text-muted);">Real-time AST & Cognitive Pipeline</span>
      </div>

      <div class="form-group">
        <label for="presetSelect">Select Demonstration Scenario</label>
        <select id="presetSelect" onchange="loadSelectedPreset()">
          <option value="bitelevate_intern_payment_pr">BitElevate Intern PR: Payment & Database Handling (Security & Anti-patterns)</option>
          <option value="cynbit_studio_evaluator_pr">Cynbit Studio PR: Dynamic Expression Evaluator (RCE & Performance)</option>
          <option value="tenantease_lease_batch_pr">TenantEase PR: Property Batch Lease Calculator (Arrow Anti-Pattern)</option>
          <option value="production_gold_standard">Cynbit Production Standard: Hardened Webhook Processor (Gold Standard)</option>
        </select>
      </div>

      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
        <div class="form-group">
          <label for="prAuthor">Author / Intern</label>
          <input type="text" id="prAuthor" value="Aarav Sharma (BitElevate Batch #4)">
        </div>
        <div class="form-group">
          <label for="prLanguage">Language</label>
          <select id="prLanguage">
            <option value="python">Python 3 (AST Native)</option>
            <option value="javascript">JavaScript / TypeScript</option>
          </select>
        </div>
      </div>

      <div class="form-group">
        <label for="prTitle">Pull Request Title</label>
        <input type="text" id="prTitle" value="PR #142: Add Stripe webhook handler & user account query">
      </div>

      <div class="form-group">
        <label for="codeEditor">Source Code</label>
        <textarea id="codeEditor" spellcheck="false"></textarea>
      </div>

      <div class="btn-row">
        <button class="btn-primary" onclick="submitReview()">
          <svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
          Run MentorCore Review
        </button>
        <button class="btn-secondary" onclick="resetForm()">Reset</button>
      </div>
    </div>

    <!-- RIGHT PANEL: Intelligent Feedback & Diagnostics -->
    <div class="panel" id="resultPanel">
      <div class="panel-title">
        <span>Mentorship Diagnostics & Review</span>
        <div class="btn-row">
          <button class="btn-secondary" style="padding: 4px 12px; font-size: 0.78rem;" onclick="exportMarkdown()">Download Markdown</button>
        </div>
      </div>

      <div id="emptyState">
        <svg width="48" height="48" fill="none" stroke="currentColor" viewBox="0 0 24 24" style="margin: 0 auto 12px; display: block; opacity: 0.4;"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
        <p>Select a preset scenario on the left or paste your pull request code, then click <strong>Run MentorCore Review</strong>.</p>
      </div>

      <div id="reportContainer" style="display: none; display: flex; flex-direction: column; gap: 16px;">
        <!-- Executive Banner -->
        <div class="score-banner">
          <div>
            <div style="font-size: 0.8rem; color: var(--text-muted);">OVERALL READINESS</div>
            <div style="font-size: 2.2rem; font-weight: 800; color: #fff;" id="scoreOverall">--</div>
          </div>
          <div>
            <span class="status-badge" id="readinessBadge">Status</span>
          </div>
        </div>

        <!-- Metric Grid -->
        <div class="metric-grid">
          <div class="metric-card">
            <div class="metric-label">Security Score</div>
            <div class="metric-val" id="scoreSecurity">--</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Performance</div>
            <div class="metric-val" id="scorePerformance">--</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Architecture</div>
            <div class="metric-val" id="scoreArch">--</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Complexity</div>
            <div class="metric-val" id="valComplexity">--</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Maintainability</div>
            <div class="metric-val" id="valMaintainability">--</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Total LOC</div>
            <div class="metric-val" id="valLOC">--</div>
          </div>
        </div>

        <!-- Mentor Guidance Box -->
        <div class="mentor-box">
          <div class="mentor-headline" id="mentorHeadline">Mentor Evaluation</div>
          <div class="mentor-text" id="mentorGuidance">Loading guidance...</div>
        </div>

        <!-- Tabs for Findings / Unified Diff -->
        <div class="tabs">
          <button class="tab active" onclick="switchTab('tabFindings')">Review Findings (<span id="findingsCount">0</span>)</button>
          <button class="tab" onclick="switchTab('tabDiff')">Recommended Patch (Diff)</button>
          <button class="tab" onclick="switchTab('tabRoadmap')">Curated Learning Path</button>
        </div>

        <div id="tabFindings" class="tab-content active">
          <div id="findingsList"></div>
        </div>

        <div id="tabDiff" class="tab-content">
          <pre class="diff-box" id="diffBox"></pre>
        </div>

        <div id="tabRoadmap" class="tab-content">
          <div style="background-color: var(--bg-card); padding: 16px; border-radius: 8px;">
            <h4 style="margin-bottom: 8px; color: var(--accent-cyan);">Tailored BitElevate Growth Curriculum:</h4>
            <ul id="roadmapList" style="padding-left: 20px; color: #cbd5e1; font-size: 0.9rem; line-height: 1.8;"></ul>
          </div>
        </div>

      </div>
    </div>
  </div>

  <script>
    let currentReport = null;
    let presetsData = {};

    async function init() {
      const res = await fetch('/api/presets');
      presetsData = await res.json();
      loadSelectedPreset();
    }

    function loadSelectedPreset() {
      const select = document.getElementById('presetSelect');
      const val = select.value;
      if (presetsData[val]) {
        const p = presetsData[val];
        document.getElementById('prAuthor').value = p.author;
        document.getElementById('prTitle').value = p.title;
        document.getElementById('prLanguage').value = p.language;
        document.getElementById('codeEditor').value = p.code;
      }
    }

    async function submitReview() {
      const code = document.getElementById('codeEditor').value;
      const author = document.getElementById('prAuthor').value;
      const title = document.getElementById('prTitle').value;
      const language = document.getElementById('prLanguage').value;

      document.getElementById('emptyState').style.display = 'none';
      document.getElementById('reportContainer').style.display = 'flex';

      const payload = { code, author, title, language };
      const res = await fetch('/api/review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      currentReport = await res.json();
      renderReport(currentReport);
    }

    function renderReport(r) {
      document.getElementById('scoreOverall').textContent = r.metrics.overall_readiness_score + '/100';
      document.getElementById('scoreSecurity').textContent = r.metrics.security_score + '/100';
      document.getElementById('scorePerformance').textContent = r.metrics.performance_score + '/100';
      document.getElementById('scoreArch').textContent = r.metrics.architecture_score + '/100';
      document.getElementById('valComplexity').textContent = r.metrics.cyclomatic_complexity;
      document.getElementById('valMaintainability').textContent = r.metrics.maintainability_index;
      document.getElementById('valLOC').textContent = r.metrics.code_lines;

      const badge = document.getElementById('readinessBadge');
      badge.textContent = r.metrics.readiness_tier;
      badge.className = 'status-badge ' + (
        r.metrics.overall_readiness_score >= 85 && r.metrics.is_production_ready ? 'badge-approved' :
        r.metrics.overall_readiness_score < 70 || !r.metrics.is_production_ready ? 'badge-blocked' : 'badge-revisions'
      );

      document.getElementById('mentorHeadline').textContent = r.summary.headline;
      document.getElementById('mentorGuidance').textContent = r.summary.pedagogical_guidance;
      document.getElementById('findingsCount').textContent = r.findings.length;

      // Findings list
      const findingsList = document.getElementById('findingsList');
      findingsList.innerHTML = '';
      if (r.findings.length === 0) {
        findingsList.innerHTML = '<div style="color: #34d399; padding: 20px; text-align: center;">No critical security vulnerabilities or architectural anti-patterns found! Code is clean.</div>';
      } else {
        r.findings.forEach(f => {
          const div = document.createElement('div');
          div.className = 'finding-card';
          const lineStr = f.line_number ? ` (Line ${f.line_number})` : '';
          div.innerHTML = `
            <div class="finding-header">
              <span class="finding-title">${f.title}${lineStr}</span>
              <span class="tag tag-${f.severity}">${f.severity}</span>
            </div>
            <div class="finding-desc">${f.description}</div>
            <div class="finding-pedagogy">
              <strong>Senior Mentor Note:</strong> ${f.pedagogical_explanation}
              ${f.learning_concept ? `<div style="margin-top: 4px; font-size: 0.78rem; color: #38bdf8;"><strong>Key Concept:</strong> ${f.learning_concept}</div>` : ''}
            </div>
            ${f.original_snippet && f.replacement_snippet ? `
              <div class="diff-box">
                <div class="diff-del">- ${escapeHtml(f.original_snippet)}</div>
                <div class="diff-add">+ ${escapeHtml(f.replacement_snippet)}</div>
              </div>
            ` : ''}
          `;
          findingsList.appendChild(div);
        });
      }

      // Diff
      document.getElementById('diffBox').textContent = r.unified_diff || 'No diff required.';

      // Roadmap
      const roadmapList = document.getElementById('roadmapList');
      roadmapList.innerHTML = '';
      (r.summary.recommended_reading || []).forEach(item => {
        const li = document.createElement('li');
        li.textContent = item;
        roadmapList.appendChild(li);
      });
    }

    function switchTab(tabId) {
      document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
      document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
      document.getElementById(tabId).classList.add('active');
      event.target.classList.add('active');
    }

    function escapeHtml(str) {
      return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }

    function exportMarkdown() {
      if (!currentReport) return;
      fetch('/api/export/markdown', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(currentReport)
      }).then(res => res.text()).then(md => {
        const blob = new Blob([md], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Cynbit_Review_${currentReport.submission_id}.md`;
        a.click();
      });
    }

    function resetForm() {
      document.getElementById('codeEditor').value = '';
      document.getElementById('reportContainer').style.display = 'none';
      document.getElementById('emptyState').style.display = 'block';
    }

    window.onload = init;
  </script>
</body>
</html>
"""


class MentorCoreHTTPHandler(http.server.BaseHTTPRequestHandler):
    """Handles HTTP requests for MentorCore UI and REST APIs."""

    def do_GET(self):
        url_parsed = urllib.parse.urlparse(self.path)
        path = url_parsed.path

        if path in ("/", "/index.html"):
            self._send_response_data(200, "text/html; charset=utf-8", HTML_PAGE.encode("utf-8"))
        elif path == "/api/health":
            data = {"status": "healthy", "service": "Cynbit MentorCore", "version": "1.0.0"}
            self._send_json(200, data)
        elif path == "/api/presets":
            self._send_json(200, PRESETS)
        else:
            self._send_response_data(404, "text/plain", b"Not Found")

    def do_POST(self):
        url_parsed = urllib.parse.urlparse(self.path)
        path = url_parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)

        try:
            body = json.loads(post_data.decode("utf-8")) if post_data else {}
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON payload"})
            return

        if path == "/api/review":
            code = body.get("code", "")
            title = body.get("title", "Pull Request Review")
            author = body.get("author", "BitElevate Intern")
            language = body.get("language", "python")

            report = agent.review_code(code, title=title, author=author, language=language)
            self._send_json(200, report.to_dict())

        elif path == "/api/export/markdown":
            # If payload is report dict, reconstruct or return markdown
            code = body.get("original_code", "")
            title = body.get("title", "Pull Request Review")
            author = body.get("author", "BitElevate Intern")
            language = body.get("language", "python")

            report = agent.review_code(code, title=title, author=author, language=language)
            md_text = report.to_markdown()
            self._send_response_data(200, "text/markdown; charset=utf-8", md_text.encode("utf-8"))

        else:
            self._send_response_data(404, "text/plain", b"Endpoint Not Found")

    def _send_json(self, status: int, data: Dict[str, Any]):
        json_bytes = json.dumps(data, indent=2).encode("utf-8")
        self._send_response_data(status, "application/json; charset=utf-8", json_bytes)

    def _send_response_data(self, status: int, content_type: str, data: bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        # Clean logging
        sys.stderr.write(f"[{datetime_now()}] {args[0]} {args[1]} {args[2]}\n")


def datetime_now():
    import datetime
    return datetime.datetime.now().strftime("%H:%M:%S")


def run_web_server(port: int = 8080, host: str = "127.0.0.1"):
    server_address = (host, port)
    with socketserver.TCPServer(server_address, MentorCoreHTTPHandler) as httpd:
        print(f"============================================================")
        print(f" CYNBIT MENTORCORE INTERACTIVE APPLICATION RUNNING")
        print(f" Local URL: http://{host}:{port}/")
        print(f" REST API:  http://{host}:{port}/api/health")
        print(f" Presets:   http://{host}:{port}/api/presets")
        print(f"============================================================")
        print("Press Ctrl+C to stop server.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down MentorCore server.")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_web_server(port=port)
