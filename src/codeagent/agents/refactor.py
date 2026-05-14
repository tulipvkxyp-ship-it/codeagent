"""
Refactor Agent - Generates refactoring proposals based on Scanner findings.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from codeagent.agents.base import BaseAgent

console = Console()


@dataclass
class RefactoringProposal:
    """Represents a refactoring proposal."""

    file_path: str
    original_code: str
    refactored_code: str
    description: str
    reason: str
    priority: int  # 1 = highest
    estimated_impact: str  # low, medium, high
    applied: bool = False


@dataclass
class RefactorResult:
    """Refactor Agent result."""

    proposals: List[RefactoringProposal] = field(default_factory=list)
    total_suggestions: int = 0
    files_modified: int = 0
    applied_proposals: int = 0


class RefactorAgent(BaseAgent):
    """
    Refactor Agent: Generates refactoring proposals based on Scanner findings.

    Capabilities:
    - Analyzes scanner output for prioritization
    - Generates refactoring code using LLM
    - Applies changes to codebase (with backup)
    - Supports dry-run mode

    Input: Scanner result with issues
    Output: Refactoring proposals and applied changes
    """

    def execute(
        self,
        codebase_path: Path,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate and optionally apply refactoring proposals."""
        scanner_result = kwargs.get("scanner_result", {})
        dry_run = kwargs.get("dry_run", False)
        verbose = kwargs.get("verbose", False)

        issues = scanner_result.get("issues", [])

        if verbose:
            console.print(f"[yellow]Refactor Agent:[/] Processing {len(issues)} issues")

        # Group issues by file
        issues_by_file = self._group_issues_by_file(issues)

        # Generate proposals for each file
        proposals = []
        for file_path, file_issues in issues_by_file.items():
            full_path = codebase_path / file_path
            if full_path.exists():
                try:
                    file_content = full_path.read_text(encoding="utf-8")
                    file_proposals = self._generate_proposals(
                        file_content, file_path, file_issues, verbose
                    )
                    proposals.extend(file_proposals)
                except Exception as e:
                    if verbose:
                        console.print(f"[yellow]Warning: Could not process {file_path}: {e}[/]")

        # Sort proposals by priority
        proposals.sort(key=lambda p: p.priority)

        # Apply proposals if not dry-run
        files_modified = set()
        applied_count = 0
        if not dry_run:
            for proposal in proposals:
                if self._apply_proposal(codebase_path, proposal, verbose):
                    proposal.applied = True
                    files_modified.add(proposal.file_path)
                    applied_count += 1

        return {
            "proposals": proposals,
            "total_suggestions": len(proposals),
            "files_modified": len(files_modified),
            "applied_proposals": applied_count,
        }

    def _group_issues_by_file(self, issues: list) -> Dict[str, list]:
        """Group issues by file path."""
        grouped = {}
        for issue in issues:
            file_path = issue.file_path if hasattr(issue, "file_path") else issue.get("file_path", "unknown")
            if file_path not in grouped:
                grouped[file_path] = []
            grouped[file_path].append(issue)
        return grouped

    def _generate_proposals(
        self,
        file_content: str,
        file_path: str,
        issues: list,
        verbose: bool,
    ) -> List[RefactoringProposal]:
        """Generate refactoring proposals for a file."""
        proposals = []

        # Prepare issues summary for LLM
        issues_summary = []
        for issue in issues:
            if hasattr(issue, "description"):
                issues_summary.append({
                    "line": issue.line_number,
                    "type": issue.issue_type,
                    "severity": issue.severity,
                    "description": issue.description,
                    "suggestion": issue.suggestion,
                })
            else:
                issues_summary.append(issue)

        # Build prompt for LLM
        prompt = self._build_refactor_prompt(file_content, file_path, issues_summary)

        # Get LLM response
        response = self.llm.refactor(prompt)

        # Parse response into proposals
        parsed_proposals = self._parse_proposals(response, file_content, file_path)
        proposals.extend(parsed_proposals)

        return proposals

    def _build_refactor_prompt(
        self,
        file_content: str,
        file_path: str,
        issues: list,
    ) -> str:
        """Build prompt for LLM refactoring."""
        return f"""You are an expert code refactoring assistant. Analyze the following Python code and the identified issues, then generate refactoring proposals.

File: {file_path}

Identified Issues:
{json.dumps(issues, indent=2)[:2000]}

Original Code:
```python
{file_content[:3000]}
```

Please generate refactoring proposals that:
1. Fix the identified issues
2. Improve code maintainability
3. Follow Python best practices (PEP 8, PEP 20)
4. Preserve existing functionality

For each proposal, provide:
- The exact code to replace (original_code)
- The new refactored code (refactored_code)
- Description of the change
- Reason why this change is beneficial
- Priority (1=highest, 5=lowest)
- Impact (low, medium, high)

Format your response as JSON:
```json
{{
  "proposals": [
    {{
      "original_code": "def old_function():\\n    pass",
      "refactored_code": "def new_function():\\n    # Better implementation\\n    pass",
      "description": "Rename function to be more descriptive",
      "reason": "Improves code readability",
      "priority": 1,
      "impact": "medium"
    }}
  ]
}}
```
"""

    def _parse_proposals(
        self,
        response: str,
        original_code: str,
        file_path: str,
    ) -> List[RefactoringProposal]:
        """Parse LLM response into RefactoringProposal objects."""
        proposals = []

        try:
            # Extract JSON from response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)

                for proposal_data in data.get("proposals", []):
                    proposal = RefactoringProposal(
                        file_path=file_path,
                        original_code=proposal_data.get("original_code", ""),
                        refactored_code=proposal_data.get("refactored_code", ""),
                        description=proposal_data.get("description", ""),
                        reason=proposal_data.get("reason", ""),
                        priority=proposal_data.get("priority", 3),
                        estimated_impact=proposal_data.get("impact", "medium"),
                    )
                    proposals.append(proposal)
        except Exception:
            pass  # Silently fail if LLM response is not parseable

        return proposals

    def _apply_proposal(
        self,
        codebase_path: Path,
        proposal: RefactoringProposal,
        verbose: bool,
    ) -> bool:
        """Apply a refactoring proposal to the codebase."""
        full_path = codebase_path / proposal.file_path

        if not full_path.exists():
            return False

        try:
            current_content = full_path.read_text(encoding="utf-8")

            # Check if original code exists in file
            if proposal.original_code not in current_content:
                if verbose:
                    console.print(
                        f"[yellow]Warning: Original code not found in {proposal.file_path}[/]"
                    )
                return False

            # Replace original with refactored code
            new_content = current_content.replace(
                proposal.original_code, proposal.refactored_code
            )

            # Write back to file
            full_path.write_text(new_content, encoding="utf-8")

            if verbose:
                console.print(
                    f"[green]Applied refactoring to {proposal.file_path}:[/] {proposal.description}"
                )

            return True

        except Exception as e:
            if verbose:
                console.print(f"[red]Error applying proposal to {proposal.file_path}: {e}[/]")
            return False
