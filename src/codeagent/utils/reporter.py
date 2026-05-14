"""
Reporter - Generates analysis reports in various formats.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass, field

from codeagent.config import OutputConfig


@dataclass
class AnalysisReport:
    """Structured analysis report."""

    scanner_findings: Dict[str, Any] = field(default_factory=dict)
    refactor_proposals: Dict[str, Any] = field(default_factory=dict)
    validation_results: Dict[str, Any] = field(default_factory=dict)
    total_issues: int = 0
    total_suggestions: int = 0
    tests_passed: int = 0
    total_tests: int = 0
    execution_time: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class Reporter:
    """
    Generates analysis reports in various formats.

    Supported formats:
    - Markdown
    - JSON
    - HTML
    """

    def __init__(self, config: OutputConfig):
        self.config = config
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save(self, report: AnalysisReport) -> str:
        """Save report to file and return the path."""
        if self.config.report_format == "markdown":
            return self._save_markdown(report)
        elif self.config.report_format == "json":
            return self._save_json(report)
        elif self.config.report_format == "html":
            return self._save_html(report)
        else:
            raise ValueError(f"Unsupported report format: {self.config.report_format}")

    def _save_markdown(self, report: AnalysisReport) -> str:
        """Save report as Markdown."""
        filename = f"codeagent_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.output_dir / filename

        content = self._generate_markdown(report)
        filepath.write_text(content, encoding="utf-8")

        return str(filepath)

    def _generate_markdown(self, report: AnalysisReport) -> str:
        """Generate Markdown report content."""
        md = []
        md.append("# CodeAgent Analysis Report")
        md.append("")
        md.append(f"**Generated:** {report.timestamp}")
        md.append(f"**Execution Time:** {report.execution_time:.2f} seconds")
        md.append("")

        # Summary
        md.append("## Summary")
        md.append("")
        md.append(f"| Metric | Value |")
        md.append(f"|--------|-------|")
        md.append(f"| Total Issues Found | {report.total_issues} |")
        md.append(f"| Refactoring Suggestions | {report.total_suggestions} |")
        md.append(f"| Tests Passed | {report.tests_passed}/{report.total_tests} |")
        md.append("")

        # Scanner Findings
        md.append("## Scanner Findings")
        md.append("")
        if report.scanner_findings:
            issues = report.scanner_findings.get("issues", [])
            if issues:
                md.append(f"Found **{len(issues)}** issues:")
                md.append("")
                for issue in issues[:20]:  # Limit to top 20
                    severity = issue.severity if hasattr(issue, "severity") else issue.get("severity", "unknown")
                    description = issue.description if hasattr(issue, "description") else issue.get("description", "")
                    file_path = issue.file_path if hasattr(issue, "file_path") else issue.get("file_path", "")
                    line = issue.line_number if hasattr(issue, "line_number") else issue.get("line_number", 0)

                    severity_icon = {"low": "ℹ️", "medium": "⚠️", "high": "🔴", "critical": "💀"}.get(severity, "❓")
                    md.append(f"- {severity_icon} **{severity.upper()}** `{file_path}:{line}` - {description}")
                md.append("")
            else:
                md.append("No issues found.")
                md.append("")
        else:
            md.append("No scanner findings available.")
            md.append("")

        # Refactoring Proposals
        md.append("## Refactoring Proposals")
        md.append("")
        if report.refactor_proposals:
            proposals = report.refactor_proposals.get("proposals", [])
            if proposals:
                md.append(f"Generated **{len(proposals)}** refactoring proposals:")
                md.append("")
                for i, proposal in enumerate(proposals[:10], 1):  # Limit to top 10
                    description = proposal.description if hasattr(proposal, "description") else proposal.get("description", "")
                    file_path = proposal.file_path if hasattr(proposal, "file_path") else proposal.get("file_path", "")
                    impact = proposal.estimated_impact if hasattr(proposal, "estimated_impact") else proposal.get("impact", "unknown")

                    md.append(f"### Proposal {i}")
                    md.append(f"- **File:** `{file_path}`")
                    md.append(f"- **Description:** {description}")
                    md.append(f"- **Impact:** {impact}")
                    md.append("")
            else:
                md.append("No refactoring proposals generated.")
                md.append("")
        else:
            md.append("No refactoring proposals available.")
            md.append("")

        # Validation Results
        md.append("## Validation Results")
        md.append("")
        if report.validation_results:
            total = report.validation_results.get("total_tests", 0)
            passed = report.validation_results.get("tests_passed", 0)
            failed = report.validation_results.get("tests_failed", 0)

            md.append(f"| Metric | Value |")
            md.append(f"|--------|-------|")
            md.append(f"| Total Tests | {total} |")
            md.append(f"| Passed | {passed} |")
            md.append(f"| Failed | {failed} |")
            md.append("")

            # List failed tests
            test_results = report.validation_results.get("test_results", [])
            failed_tests = [t for t in test_results if not (t.passed if hasattr(t, "passed") else t.get("passed", True))]
            if failed_tests:
                md.append("### Failed Tests")
                md.append("")
                for test in failed_tests:
                    name = test.test_name if hasattr(test, "test_name") else test.get("test_name", "unknown")
                    error = test.error_message if hasattr(test, "error_message") else test.get("error_message", "")
                    md.append(f"- `{name}`")
                    if error:
                        md.append(f"  - Error: {error[:200]}...")
                md.append("")
        else:
            md.append("No validation results available.")
            md.append("")

        # Footer
        md.append("---")
        md.append("")
        md.append("*Generated by CodeAgent - AI-driven Code Review & Refactoring System*")

        return "\n".join(md)

    def _save_json(self, report: AnalysisReport) -> str:
        """Save report as JSON."""
        filename = f"codeagent_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename

        # Convert report to dict
        report_dict = {
            "timestamp": report.timestamp,
            "execution_time": report.execution_time,
            "summary": {
                "total_issues": report.total_issues,
                "total_suggestions": report.total_suggestions,
                "tests_passed": report.tests_passed,
                "total_tests": report.total_tests,
            },
            "scanner_findings": self._serialize_data(report.scanner_findings),
            "refactor_proposals": self._serialize_data(report.refactor_proposals),
            "validation_results": self._serialize_data(report.validation_results),
        }

        content = json.dumps(report_dict, indent=2, default=str)
        filepath.write_text(content, encoding="utf-8")

        return str(filepath)

    def _serialize_data(self, data: Any) -> Any:
        """Serialize data for JSON output."""
        if isinstance(data, dict):
            return {k: self._serialize_data(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._serialize_data(item) for item in data]
        elif hasattr(data, "__dict__"):
            return self._serialize_data(vars(data))
        else:
            return data

    def _save_html(self, report: AnalysisReport) -> str:
        """Save report as HTML."""
        filename = f"codeagent_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        filepath = self.output_dir / filename

        content = self._generate_html(report)
        filepath.write_text(content, encoding="utf-8")

        return str(filepath)

    def _generate_html(self, report: AnalysisReport) -> str:
        """Generate HTML report content."""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CodeAgent Analysis Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #007bff;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #555;
            margin-top: 30px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .metric {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .metric-value {{
            font-size: 2em;
            font-weight: bold;
        }}
        .metric-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #007bff;
            color: white;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .severity-low {{ color: #28a745; }}
        .severity-medium {{ color: #ffc107; }}
        .severity-high {{ color: #dc3545; }}
        .severity-critical {{ color: #6f42c1; }}
        .issue-item {{
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #007bff;
            background-color: #f8f9fa;
        }}
        .timestamp {{
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 CodeAgent Analysis Report</h1>
        <p class="timestamp">Generated: {report.timestamp}</p>

        <div class="summary">
            <div class="metric">
                <div class="metric-value">{report.total_issues}</div>
                <div class="metric-label">Issues Found</div>
            </div>
            <div class="metric">
                <div class="metric-value">{report.total_suggestions}</div>
                <div class="metric-label">Suggestions</div>
            </div>
            <div class="metric">
                <div class="metric-value">{report.tests_passed}/{report.total_tests}</div>
                <div class="metric-label">Tests Passed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{report.execution_time:.1f}s</div>
                <div class="metric-label">Execution Time</div>
            </div>
        </div>

        <h2>📋 Scanner Findings</h2>
        {self._generate_html_issues(report.scanner_findings)}

        <h2>🔧 Refactoring Proposals</h2>
        {self._generate_html_proposals(report.refactor_proposals)}

        <h2>✅ Validation Results</h2>
        {self._generate_html_validation(report.validation_results)}

        <hr>
        <p><em>Generated by CodeAgent - AI-driven Code Review & Refactoring System</em></p>
    </div>
</body>
</html>"""
        return html

    def _generate_html_issues(self, findings: Dict[str, Any]) -> str:
        """Generate HTML for scanner findings."""
        if not findings:
            return "<p>No scanner findings available.</p>"

        issues = findings.get("issues", [])
        if not issues:
            return "<p>No issues found.</p>"

        html = "<table><tr><th>Severity</th><th>File</th><th>Line</th><th>Description</th></tr>"
        for issue in issues[:20]:
            severity = issue.severity if hasattr(issue, "severity") else issue.get("severity", "unknown")
            file_path = issue.file_path if hasattr(issue, "file_path") else issue.get("file_path", "")
            line = issue.line_number if hasattr(issue, "line_number") else issue.get("line_number", 0)
            description = issue.description if hasattr(issue, "description") else issue.get("description", "")

            html += f"""<tr>
                <td><span class="severity-{severity}">{severity.upper()}</span></td>
                <td><code>{file_path}</code></td>
                <td>{line}</td>
                <td>{description}</td>
            </tr>"""
        html += "</table>"

        return html

    def _generate_html_proposals(self, proposals: Dict[str, Any]) -> str:
        """Generate HTML for refactoring proposals."""
        if not proposals:
            return "<p>No refactoring proposals available.</p>"

        proposal_list = proposals.get("proposals", [])
        if not proposal_list:
            return "<p>No refactoring proposals generated.</p>"

        html = ""
        for i, proposal in enumerate(proposal_list[:10], 1):
            description = proposal.description if hasattr(proposal, "description") else proposal.get("description", "")
            file_path = proposal.file_path if hasattr(proposal, "file_path") else proposal.get("file_path", "")
            impact = proposal.estimated_impact if hasattr(proposal, "estimated_impact") else proposal.get("impact", "unknown")

            html += f"""<div class="issue-item">
                <strong>Proposal {i}</strong><br>
                <strong>File:</strong> <code>{file_path}</code><br>
                <strong>Description:</strong> {description}<br>
                <strong>Impact:</strong> {impact}
            </div>"""

        return html

    def _generate_html_validation(self, validation: Dict[str, Any]) -> str:
        """Generate HTML for validation results."""
        if not validation:
            return "<p>No validation results available.</p>"

        total = validation.get("total_tests", 0)
        passed = validation.get("tests_passed", 0)
        failed = validation.get("tests_failed", 0)

        html = f"""<table>
            <tr><th>Metric</th><th>Value</th></tr>
            <tr><td>Total Tests</td><td>{total}</td></tr>
            <tr><td>Passed</td><td>{passed}</td></tr>
            <tr><td>Failed</td><td>{failed}</td></tr>
        </table>"""

        return html
