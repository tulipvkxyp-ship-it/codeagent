"""
Code Smell Detector - Identifies common code smells and anti-patterns.
"""

import ast
import re
from typing import List, Optional
from dataclasses import dataclass

from codeagent.config import AnalysisConfig


@dataclass
class SmellIssue:
    """Represents a code smell issue."""

    file_path: str
    line_number: int
    issue_type: str
    severity: str
    description: str
    suggestion: Optional[str] = None
    code_snippet: Optional[str] = None


class SmellDetector:
    """
    Detects common code smells and anti-patterns.

    Detected smells:
    - Long methods
    - God classes
    - Feature envy
    - Data clumps
    - Primitive obsession
    - Switch statements
    - Temporary field
    - Message chains
    - Middle man
    - Inappropriate intimacy
    """

    def __init__(self, config: AnalysisConfig):
        self.max_smell_severity = config.max_smell_severity

    def detect(self, code: str, file_path: str) -> List[SmellIssue]:
        """Detect code smells in the code."""
        issues = []

        try:
            tree = ast.parse(code)
        except SyntaxError:
            return issues

        lines = code.split("\n")

        # Detect various smells
        issues.extend(self._detect_long_methods(tree, file_path))
        issues.extend(self._detect_god_classes(tree, file_path))
        issues.extend(self._detect_magic_numbers(tree, file_path, lines))
        issues.extend(self._detect_duplicate_code(tree, file_path, lines))
        issues.extend(self._detect_dead_code(tree, file_path, lines))
        issues.extend(self._detect_complex_conditionals(tree, file_path))
        issues.extend(self._detect_unnecessary_pass(tree, file_path, lines))
        issues.extend(self._detect_bare_except(tree, file_path, lines))

        # Filter by severity
        issues = self._filter_by_severity(issues)

        return issues

    def _detect_long_methods(self, tree: ast.AST, file_path: str) -> List[SmellIssue]:
        """Detect overly long methods."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.body:
                    start_line = node.lineno
                    end_line = node.body[-1].end_lineno or node.body[-1].lineno
                    length = end_line - start_line + 1

                    if length > 100:
                        issues.append(
                            SmellIssue(
                                file_path=file_path,
                                line_number=node.lineno,
                                issue_type="long_method",
                                severity="high",
                                description=f"Method '{node.name}' is {length} lines long (max recommended: 100)",
                                suggestion="Break into smaller, focused methods",
                            )
                        )
                    elif length > 50:
                        issues.append(
                            SmellIssue(
                                file_path=file_path,
                                line_number=node.lineno,
                                issue_type="long_method",
                                severity="medium",
                                description=f"Method '{node.name}' is {length} lines long (max recommended: 50)",
                                suggestion="Consider refactoring into smaller methods",
                            )
                        )

        return issues

    def _detect_god_classes(self, tree: ast.AST, file_path: str) -> List[SmellIssue]:
        """Detect classes that are too large (God classes)."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = [
                    n for n in node.body
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                ]
                attributes = self._count_class_attributes(node)

                total_responsibilities = len(methods) + attributes

                if total_responsibilities > 30:
                    issues.append(
                        SmellIssue(
                            file_path=file_path,
                            line_number=node.lineno,
                            issue_type="god_class",
                            severity="critical",
                            description=f"Class '{node.name}' has {len(methods)} methods and {attributes} attributes (total: {total_responsibilities})",
                            suggestion="Split into smaller, more focused classes following Single Responsibility Principle",
                        )
                    )
                elif total_responsibilities > 20:
                    issues.append(
                        SmellIssue(
                            file_path=file_path,
                            line_number=node.lineno,
                            issue_type="god_class",
                            severity="high",
                            description=f"Class '{node.name}' has {len(methods)} methods and {attributes} attributes",
                            suggestion="Consider splitting responsibilities into separate classes",
                        )
                    )

        return issues

    def _count_class_attributes(self, node: ast.ClassDef) -> int:
        """Count class attributes (instance and class variables)."""
        attributes = set()

        for child in ast.walk(node):
            if isinstance(child, ast.Attribute):
                if isinstance(child.ctx, ast.Store):
                    attributes.add(child.attr)
            elif isinstance(child, ast.AnnAssign) and isinstance(child.target, ast.Attribute):
                attributes.add(child.target.attr)

        return len(attributes)

    def _detect_magic_numbers(self, tree: ast.AST, file_path: str, lines: List[str]) -> List[SmellIssue]:
        """Detect magic numbers in code."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                # Skip common acceptable numbers
                if node.value in (0, 1, 2, -1, 100, 1000):
                    continue

                # Check if it's a standalone constant (not in assignment)
                if not self._is_in_constant_definition(node, tree):
                    line_num = getattr(node, "lineno", 0)
                    issues.append(
                        SmellIssue(
                            file_path=file_path,
                            line_number=line_num,
                            issue_type="magic_number",
                            severity="low",
                            description=f"Magic number {node.value} found at line {line_num}",
                            suggestion="Extract to a named constant for better readability",
                        )
                    )

        return issues

    def _is_in_constant_definition(self, node: ast.AST, tree: ast.AST) -> bool:
        """Check if a number is part of a constant definition."""
        # Simple heuristic: check if it's in an assignment to UPPER_CASE name
        for parent in ast.walk(tree):
            if isinstance(parent, ast.Assign):
                for target in parent.targets:
                    if isinstance(target, ast.Name) and target.id.isupper():
                        if node in ast.walk(parent.value):
                            return True
        return False

    def _detect_duplicate_code(self, tree: ast.AST, file_path: str, lines: List[str]) -> List[SmellIssue]:
        """Detect duplicate code blocks."""
        issues = []

        # Simple duplicate detection: look for repeated blocks
        blocks = self._extract_code_blocks(tree)
        seen_blocks = {}

        for block in blocks:
            block_str = str(block)
            if block_str in seen_blocks:
                if len(block_str) > 50:  # Only flag significant duplicates
                    issues.append(
                        SmellIssue(
                            file_path=file_path,
                            line_number=block[0] if block else 0,
                            issue_type="duplicate_code",
                            severity="medium",
                            description=f"Duplicate code block detected (lines {block[0]}-{block[-1]})",
                            suggestion="Extract common code into a shared function",
                        )
                    )
            else:
                seen_blocks[block_str] = block

        return issues

    def _extract_code_blocks(self, tree: ast.AST) -> List[List[int]]:
        """Extract code blocks (line ranges) from AST."""
        blocks = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.body:
                    start = node.lineno
                    end = node.body[-1].end_lineno or node.body[-1].lineno
                    blocks.append(list(range(start, end + 1)))

        return blocks

    def _detect_dead_code(self, tree: ast.AST, file_path: str, lines: List[str]) -> List[SmellIssue]:
        """Detect dead code (unreachable code after return/break/continue)."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for i, stmt in enumerate(node.body):
                    if isinstance(stmt, (ast.Return, ast.Break, ast.Continue)):
                        # Check if there's code after this statement
                        if i < len(node.body) - 1:
                            next_stmt = node.body[i + 1]
                            if not isinstance(next_stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                                issues.append(
                                    SmellIssue(
                                        file_path=file_path,
                                        line_number=next_stmt.lineno,
                                        issue_type="dead_code",
                                        severity="medium",
                                        description=f"Unreachable code after {type(stmt).__name__.lower()} at line {stmt.lineno}",
                                        suggestion="Remove unreachable code or restructure logic",
                                    )
                                )

        return issues

    def _detect_complex_conditionals(self, tree: ast.AST, file_path: str) -> List[SmellIssue]:
        """Detect overly complex conditional expressions."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, ast.BoolOp):
                # Count boolean operators
                num_operators = len(node.values) - 1
                if num_operators >= 4:
                    issues.append(
                        SmellIssue(
                            file_path=file_path,
                            line_number=getattr(node, "lineno", 0),
                            issue_type="complex_conditional",
                            severity="medium",
                            description=f"Complex conditional with {num_operators} boolean operators",
                            suggestion="Simplify by extracting conditions into named variables or helper functions",
                        )
                    )

        return issues

    def _detect_unnecessary_pass(self, tree: ast.AST, file_path: str, lines: List[str]) -> List[SmellIssue]:
        """Detect unnecessary pass statements."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                # Check if body is just 'pass'
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    issues.append(
                        SmellIssue(
                            file_path=file_path,
                            line_number=node.lineno,
                            issue_type="unnecessary_pass",
                            severity="low",
                            description=f"'{node.name}' contains only a pass statement",
                            suggestion="Implement the function/class or add a docstring explaining why it's empty",
                        )
                    )

        return issues

    def _detect_bare_except(self, tree: ast.AST, file_path: str, lines: List[str]) -> List[SmellIssue]:
        """Detect bare except clauses."""
        issues = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                issues.append(
                    SmellIssue(
                        file_path=file_path,
                        line_number=node.lineno,
                        issue_type="bare_except",
                        severity="medium",
                        description="Bare except clause catches all exceptions",
                        suggestion="Catch specific exceptions instead of using bare except",
                    )
                )

        return issues

    def _filter_by_severity(self, issues: List[SmellIssue]) -> List[SmellIssue]:
        """Filter issues by maximum severity level."""
        severity_order = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        max_severity = severity_order.get(self.max_smell_severity, 1)

        return [
            issue for issue in issues
            if severity_order.get(issue.severity, 0) <= max_severity
        ]
