"""
Multi-Agent Orchestrator for coordinating the three agents.
"""

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from codeagent.config import Config
from codeagent.agents.scanner import ScannerAgent
from codeagent.agents.refactor import RefactorAgent
from codeagent.agents.validator import ValidatorAgent
from codeagent.llm.provider import LLMProvider
from codeagent.utils.reporter import Reporter, AnalysisReport

console = Console()


@dataclass
class AnalysisResult:
    """Result of the full analysis pipeline."""

    report_path: Optional[str] = None
    total_issues: int = 0
    total_suggestions: int = 0
    total_tests: int = 0
    tests_passed: int = 0
    files_modified: int = 0
    execution_time: float = 0.0
    scanner_result: Optional[dict] = None
    refactor_result: Optional[dict] = None
    validator_result: Optional[dict] = None


class Orchestrator:
    """
    Multi-Agent Orchestrator that coordinates Scanner, Refactor, and Validator agents.

    Workflow:
    1. Scanner Agent scans codebase for technical debt
    2. Refactor Agent generates refactoring proposals
    3. Validator Agent runs tests to verify changes
    4. Results are compiled into a report
    """

    def __init__(self, config: Config):
        self.config = config
        self.llm_provider = LLMProvider(config.llm)
        self.reporter = Reporter(config.output)

        # Initialize agents
        self.scanner = ScannerAgent(config, self.llm_provider)
        self.refactor = RefactorAgent(config, self.llm_provider)
        self.validator = ValidatorAgent(config, self.llm_provider)

    def run(self, codebase_path: Path, verbose: bool = False) -> AnalysisResult:
        """
        Run the full analysis pipeline: Scan → Refactor → Validate.

        Args:
            codebase_path: Path to the codebase to analyze
            verbose: Whether to show detailed output

        Returns:
            AnalysisResult with all findings
        """
        start_time = time.time()
        result = AnalysisResult()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:

            # Phase 1: Scanner Agent
            scan_task = progress.add_task("[cyan]Scanner Agent: Analyzing codebase...", total=100)
            scanner_result = self.scanner.run(codebase_path, verbose=verbose)
            result.scanner_result = scanner_result
            result.total_issues = scanner_result.get("total_issues", 0)
            progress.update(scan_task, completed=100)

            # Phase 2: Refactor Agent
            refactor_task = progress.add_task("[yellow]Refactor Agent: Generating proposals...", total=100)
            refactor_result = self.refactor.run(
                codebase_path,
                scanner_result=scanner_result,
                verbose=verbose,
            )
            result.refactor_result = refactor_result
            result.total_suggestions = refactor_result.get("total_suggestions", 0)
            result.files_modified = refactor_result.get("files_modified", 0)
            progress.update(refactor_task, completed=100)

            # Phase 3: Validator Agent
            validate_task = progress.add_task("[green]Validator Agent: Running tests...", total=100)
            validator_result = self.validator.run(
                codebase_path,
                refactor_result=refactor_result,
                verbose=verbose,
            )
            result.validator_result = validator_result
            result.total_tests = validator_result.get("total_tests", 0)
            result.tests_passed = validator_result.get("tests_passed", 0)
            progress.update(validate_task, completed=100)

        # Generate report
        result.execution_time = time.time() - start_time
        report = self._compile_report(result)
        result.report_path = self.reporter.save(report)

        return result

    def scan_only(self, codebase_path: Path, verbose: bool = False) -> AnalysisResult:
        """Run only the Scanner Agent."""
        start_time = time.time()
        result = AnalysisResult()

        console.print("[cyan]Running Scanner Agent...[/]")
        scanner_result = self.scanner.run(codebase_path, verbose=verbose)
        result.scanner_result = scanner_result
        result.total_issues = scanner_result.get("total_issues", 0)
        result.execution_time = time.time() - start_time

        return result

    def refactor_only(
        self,
        codebase_path: Path,
        dry_run: bool = False,
        verbose: bool = False,
    ) -> AnalysisResult:
        """Run Scanner + Refactor without validation."""
        start_time = time.time()
        result = AnalysisResult()

        # Scan first
        console.print("[cyan]Running Scanner Agent...[/]")
        scanner_result = self.scanner.run(codebase_path, verbose=verbose)
        result.scanner_result = scanner_result
        result.total_issues = scanner_result.get("total_issues", 0)

        # Then refactor
        console.print("[yellow]Running Refactor Agent...[/]")
        refactor_result = self.refactor.run(
            codebase_path,
            scanner_result=scanner_result,
            dry_run=dry_run,
            verbose=verbose,
        )
        result.refactor_result = refactor_result
        result.total_suggestions = refactor_result.get("total_suggestions", 0)
        result.files_modified = refactor_result.get("files_modified", 0)
        result.execution_time = time.time() - start_time

        return result

    def _compile_report(self, result: AnalysisResult) -> AnalysisReport:
        """Compile all results into a structured report."""
        return AnalysisReport(
            scanner_findings=result.scanner_result or {},
            refactor_proposals=result.refactor_result or {},
            validation_results=result.validator_result or {},
            total_issues=result.total_issues,
            total_suggestions=result.total_suggestions,
            tests_passed=result.tests_passed,
            total_tests=result.total_tests,
            execution_time=result.execution_time,
        )
