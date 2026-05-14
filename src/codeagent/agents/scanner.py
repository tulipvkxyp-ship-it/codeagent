"""
Scanner Agent - Analyzes codebase for technical debt and code smells.
"""

import ast
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from rich.console import Console

from codeagent.agents.base import BaseAgent
from codeagent.analyzers.complexity import ComplexityAnalyzer
from codeagent.analyzers.smells import SmellDetector
from codeagent.analyzers.duplication import DuplicationDetector

console = Console()


@dataclass
class CodeIssue:
    """Represents a code issue found by the scanner."""

    file_path: str
    line_number: int
    issue_type: str
    severity: str  # low, medium, high, critical
    description: str
    suggestion: Optional[str] = None
    code_snippet: Optional[str] = None


@dataclass
class ScannerResult:
    """Scanner Agent result."""

    issues: List[CodeIssue] = field(default_factory=list)
    total_issues: int = 0
    files_scanned: int = 0
    complexity_summary: Dict[str, Any] = field(default_factory=dict)
    smell_summary: Dict[str, Any] = field(default_factory=dict)
    duplication_summary: Dict[str, Any] = field(default_factory=dict)


class ScannerAgent(BaseAgent):
    """
    Scanner Agent: Analyzes codebase for technical debt and code smells.

    Capabilities:
    - AST-based code analysis
    - Cyclomatic complexity calculation
    - Code smell detection
    - Duplication detection
    - Coupling analysis

    Output: List of issues with severity scores
    """

    def __init__(self, config, llm_provider):
        super().__init__(config, llm_provider)
        self.complexity_analyzer = ComplexityAnalyzer(config.analysis)
        self.smell_detector = SmellDetector(config.analysis)
        self.duplication_detector = DuplicationDetector(config.analysis)

    def execute(self, codebase_path: Path, **kwargs) -> Dict[str, Any]:
        """Scan the codebase for issues."""
        verbose = kwargs.get("verbose", False)
        python_files = self._collect_python_files(codebase_path)

        if verbose:
            console.print(f"[cyan]Scanner Agent:[/] Found {len(python_files)} Python files")

        all_issues = []
        complexity_results = []
        smell_results = []
        duplication_results = []

        for py_file in python_files:
            try:
                file_content = py_file.read_text(encoding="utf-8")
                relative_path = str(py_file.relative_to(codebase_path))

                # Analyze complexity
                complexity_issues = self.complexity_analyzer.analyze(file_content, relative_path)
                complexity_results.extend(complexity_issues)

                # Detect code smells
                smell_issues = self.smell_detector.detect(file_content, relative_path)
                smell_results.extend(smell_issues)

                # Detect duplication (within file)
                duplication_issues = self.duplication_detector.detect(file_content, relative_path)
                duplication_results.extend(duplication_issues)

                all_issues.extend(complexity_issues + smell_issues + duplication_issues)

            except Exception as e:
                if verbose:
                    console.print(f"[yellow]Warning: Could not analyze {py_file}: {e}[/]")

        # Use LLM for deeper analysis if available
        llm_issues = self._llm_analysis(codebase_path, python_files, verbose)
        all_issues.extend(llm_issues)

        return {
            "issues": all_issues,
            "total_issues": len(all_issues),
            "files_scanned": len(python_files),
            "complexity_summary": self._summarize_complexity(complexity_results),
            "smell_summary": self._summarize_smells(smell_results),
            "duplication_summary": self._summarize_duplication(duplication_results),
        }

    def _llm_analysis(
        self, codebase_path: Path, python_files: List[Path], verbose: bool
    ) -> List[CodeIssue]:
        """Use LLM for deeper code analysis."""
        issues = []

        # Select top files by complexity for LLM analysis
        files_to_analyze = python_files[:5]  # Limit to avoid excessive token usage

        for py_file in files_to_analyze:
            try:
                file_content = py_file.read_text(encoding="utf-8")
                relative_path = str(py_file.relative_to(codebase_path))

                # Prepare prompt for LLM
                prompt = self._build_analysis_prompt(file_content, relative_path)

                # Get LLM response
                response = self.llm.analyze(prompt)

                # Parse LLM response into issues
                llm_issues = self._parse_llm_response(response, relative_path)
                issues.extend(llm_issues)

            except Exception as e:
                if verbose:
                    console.print(f"[yellow]Warning: LLM analysis failed for {py_file}: {e}[/]")

        return issues

    def _build_analysis_prompt(self, file_content: str, file_path: str) -> str:
        """Build prompt for LLM code analysis."""
        return f"""Analyze the following Python code for technical debt, code smells, and potential improvements.

File: {file_path}

```python
{file_content[:3000]}  # Limit content to avoid token overflow
```

Please identify:
1. Code smells and anti-patterns
2. Potential bugs or error-prone code
3. Performance issues
4. Maintainability concerns
5. Security vulnerabilities

For each issue found, provide:
- Line number (approximate)
- Issue type (code_smell, bug, performance, security, maintainability)
- Severity (low, medium, high, critical)
- Description
- Suggested fix

Format your response as JSON:
```json
{{
  "issues": [
    {{
      "line": 10,
      "type": "code_smell",
      "severity": "medium",
      "description": "...",
      "suggestion": "..."
    }}
  ]
}}
```
"""

    def _parse_llm_response(self, response: str, file_path: str) -> List[CodeIssue]:
        """Parse LLM response into CodeIssue objects."""
        import json

        issues = []
        try:
            # Extract JSON from response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)

                for issue_data in data.get("issues", []):
                    issue = CodeIssue(
                        file_path=file_path,
                        line_number=issue_data.get("line", 0),
                        issue_type=issue_data.get("type", "unknown"),
                        severity=issue_data.get("severity", "medium"),
                        description=issue_data.get("description", ""),
                        suggestion=issue_data.get("suggestion"),
                    )
                    issues.append(issue)
        except Exception:
            pass  # Silently fail if LLM response is not parseable

        return issues

    def _summarize_complexity(self, issues: List[CodeIssue]) -> Dict[str, Any]:
        """Summarize complexity analysis results."""
        return {
            "total_complexity_issues": len(issues),
            "high_complexity_files": len([i for i in issues if i.severity in ("high", "critical")]),
        }

    def _summarize_smells(self, issues: List[CodeIssue]) -> Dict[str, Any]:
        """Summarize code smell results."""
        smell_types = {}
        for issue in issues:
            smell_types[issue.issue_type] = smell_types.get(issue.issue_type, 0) + 1
        return {
            "total_smells": len(issues),
            "smell_types": smell_types,
        }

    def _summarize_duplication(self, issues: List[CodeIssue]) -> Dict[str, Any]:
        """Summarize duplication results."""
        return {
            "total_duplications": len(issues),
        }
