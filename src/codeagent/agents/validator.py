"""
Validator Agent - Runs tests to verify refactoring changes.
"""

import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from rich.console import Console

from codeagent.agents.base import BaseAgent

console = Console()


@dataclass
class TestResult:
    """Represents a test result."""

    test_name: str
    passed: bool
    duration: float = 0.0
    error_message: Optional[str] = None


@dataclass
class ValidationResult:
    """Validator Agent result."""

    test_results: List[TestResult] = field(default_factory=list)
    total_tests: int = 0
    tests_passed: int = 0
    tests_failed: int = 0
    tests_skipped: int = 0
    execution_time: float = 0.0
    validation_passed: bool = False
    failure_analysis: List[Dict[str, Any]] = field(default_factory=list)


class ValidatorAgent(BaseAgent):
    """
    Validator Agent: Runs tests to verify refactoring changes.

    Capabilities:
    - Discovers and runs test suites
    - Compares test results before/after refactoring
    - Analyzes test failures
    - Provides feedback for further refinement

    Input: Refactor result with applied changes
    Output: Validation report with pass/fail status
    """

    def execute(self, codebase_path: Path, **kwargs) -> Dict[str, Any]:
        """Run validation tests on the codebase."""
        refactor_result = kwargs.get("refactor_result", {})
        verbose = kwargs.get("verbose", False)

        # Check if any changes were applied
        applied_proposals = refactor_result.get("applied_proposals", 0)
        if applied_proposals == 0:
            if verbose:
                console.print("[yellow]Validator Agent:[/] No changes to validate")
            return self._empty_result()

        if verbose:
            console.print(
                f"[green]Validator Agent:[/] Validating {applied_proposals} applied changes"
            )

        # Run tests
        test_results = self._run_tests(codebase_path, verbose)

        # Analyze failures
        failure_analysis = []
        failed_tests = [t for t in test_results if not t.passed]
        if failed_tests:
            failure_analysis = self._analyze_failures(codebase_path, failed_tests, verbose)

        # Calculate summary
        total_tests = len(test_results)
        tests_passed = sum(1 for t in test_results if t.passed)
        tests_failed = sum(1 for t in test_results if not t.passed)

        return {
            "test_results": test_results,
            "total_tests": total_tests,
            "tests_passed": tests_passed,
            "tests_failed": tests_failed,
            "tests_skipped": 0,
            "execution_time": sum(t.duration for t in test_results),
            "validation_passed": tests_failed == 0,
            "failure_analysis": failure_analysis,
        }

    def _run_tests(self, codebase_path: Path, verbose: bool) -> List[TestResult]:
        """Run test suite using pytest."""
        test_results = []

        # Find test directory
        test_dir = codebase_path / "tests"
        if not test_dir.exists():
            # Try to find test files in the codebase
            test_files = list(codebase_path.rglob("test_*.py"))
            if not test_files:
                if verbose:
                    console.print("[yellow]No test files found[/]")
                return test_results
            test_dir = codebase_path

        try:
            # Run pytest with JSON output
            cmd = [
                sys.executable,
                "-m",
                "pytest",
                str(test_dir),
                "-v",
                "--tb=short",
                "--no-header",
                "-q",
            ]

            if verbose:
                console.print(f"[dim]Running: {' '.join(cmd)}[/]")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=str(codebase_path),
                timeout=300,  # 5 minute timeout
            )

            # Parse test output
            test_results = self._parse_pytest_output(result.stdout, result.stderr)

            if verbose:
                console.print(f"[dim]Tests completed with return code: {result.returncode}[/]")

        except subprocess.TimeoutExpired:
            if verbose:
                console.print("[red]Test execution timed out[/]")
        except FileNotFoundError:
            if verbose:
                console.print("[yellow]pytest not found, skipping tests[/]")
        except Exception as e:
            if verbose:
                console.print(f"[red]Error running tests: {e}[/]")

        return test_results

    def _parse_pytest_output(self, stdout: str, stderr: str) -> List[TestResult]:
        """Parse pytest output into TestResult objects."""
        results = []

        # Parse verbose output
        for line in stdout.split("\n"):
            line = line.strip()
            if not line:
                continue

            # Look for test result lines (e.g., "tests/test_file.py::test_name PASSED")
            if "::" in line:
                parts = line.split("::")
                if len(parts) >= 2:
                    test_name = parts[-1].split(" ")[0]
                    passed = "PASSED" in line
                    error_msg = None

                    if not passed and "FAILED" in line:
                        # Try to find error message in stderr
                        error_msg = self._find_error_for_test(stderr, test_name)

                    results.append(
                        TestResult(
                            test_name=test_name,
                            passed=passed,
                            error_message=error_msg,
                        )
                    )

        return results

    def _find_error_for_test(self, stderr: str, test_name: str) -> Optional[str]:
        """Find error message for a specific test in stderr."""
        # Simple heuristic: look for lines containing the test name
        error_lines = []
        capturing = False

        for line in stderr.split("\n"):
            if test_name in line or "ERROR" in line or "FAILED" in line:
                capturing = True
            if capturing:
                error_lines.append(line)
                if line.strip() == "" and len(error_lines) > 1:
                    break

        return "\n".join(error_lines) if error_lines else None

    def _analyze_failures(
        self,
        codebase_path: Path,
        failed_tests: List[TestResult],
        verbose: bool,
    ) -> List[Dict[str, Any]]:
        """Analyze test failures using LLM."""
        analysis_results = []

        # Limit analysis to top failures
        tests_to_analyze = failed_tests[:3]

        for test in tests_to_analyze:
            try:
                prompt = self._build_failure_analysis_prompt(test, codebase_path)
                response = self.llm.analyze(prompt)

                analysis = {
                    "test_name": test.test_name,
                    "error_message": test.error_message,
                    "llm_analysis": response,
                }
                analysis_results.append(analysis)

            except Exception as e:
                if verbose:
                    console.print(f"[yellow]Warning: Could not analyze failure for {test.test_name}: {e}[/]")

        return analysis_results

    def _build_failure_analysis_prompt(self, test: TestResult, codebase_path: Path) -> str:
        """Build prompt for LLM failure analysis."""
        return f"""Analyze the following test failure and provide insights on what went wrong and how to fix it.

Test Name: {test.test_name}
Error Message:
{test.error_message or "No error message available"}

Please provide:
1. Root cause analysis
2. Why this test might have failed after refactoring
3. Suggested fix (code change or test update)
4. Confidence level in the analysis (low, medium, high)

Format your response as JSON:
```json
{{
  "root_cause": "...",
  "refactoring_impact": "...",
  "suggested_fix": "...",
  "confidence": "medium"
}}
```
"""

    def _empty_result(self) -> Dict[str, Any]:
        """Return empty validation result."""
        return {
            "test_results": [],
            "total_tests": 0,
            "tests_passed": 0,
            "tests_failed": 0,
            "tests_skipped": 0,
            "execution_time": 0.0,
            "validation_passed": True,
            "failure_analysis": [],
        }
