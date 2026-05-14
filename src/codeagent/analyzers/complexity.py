"""
Complexity Analyzer - Calculates code complexity metrics.
"""

import ast
from typing import List, Optional
from dataclasses import dataclass

from codeagent.config import AnalysisConfig


@dataclass
class ComplexityIssue:
    """Represents a complexity issue."""

    file_path: str
    line_number: int
    issue_type: str
    severity: str
    description: str
    suggestion: Optional[str] = None


class ComplexityAnalyzer:
    """
    Analyzes code complexity using AST parsing.

    Metrics:
    - Cyclomatic complexity
    - Cognitive complexity
    - Nesting depth
    - Function length
    """

    def __init__(self, config: AnalysisConfig):
        self.complexity_threshold = config.complexity_threshold

    def analyze(self, code: str, file_path: str) -> List[ComplexityIssue]:
        """Analyze code complexity."""
        issues = []

        try:
            tree = ast.parse(code)
        except SyntaxError:
            return issues

        # Analyze each function/class
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function_issues = self._analyze_function(node, file_path)
                issues.extend(function_issues)
            elif isinstance(node, ast.ClassDef):
                class_issues = self._analyze_class(node, file_path)
                issues.extend(class_issues)

        return issues

    def _analyze_function(self, node: ast.FunctionDef, file_path: str) -> List[ComplexityIssue]:
        """Analyze a single function."""
        issues = []

        # Calculate cyclomatic complexity
        complexity = self._calculate_cyclomatic_complexity(node)
        if complexity > self.complexity_threshold:
            severity = self._get_severity(complexity)
            issues.append(
                ComplexityIssue(
                    file_path=file_path,
                    line_number=node.lineno,
                    issue_type="high_complexity",
                    severity=severity,
                    description=f"Function '{node.name}' has cyclomatic complexity of {complexity} (threshold: {self.complexity_threshold})",
                    suggestion="Consider breaking this function into smaller, more focused functions",
                )
            )

        # Check nesting depth
        max_depth = self._calculate_max_nesting(node)
        if max_depth > 4:
            issues.append(
                ComplexityIssue(
                    file_path=file_path,
                    line_number=node.lineno,
                    issue_type="deep_nesting",
                    severity="medium" if max_depth <= 6 else "high",
                    description=f"Function '{node.name}' has nesting depth of {max_depth}",
                    suggestion="Reduce nesting by using early returns or extracting nested logic",
                )
            )

        # Check function length
        function_length = self._calculate_function_length(node)
        if function_length > 50:
            issues.append(
                ComplexityIssue(
                    file_path=file_path,
                    line_number=node.lineno,
                    issue_type="long_function",
                    severity="medium" if function_length <= 100 else "high",
                    description=f"Function '{node.name}' is {function_length} lines long",
                    suggestion="Consider splitting into smaller functions",
                )
            )

        # Check number of parameters
        num_params = len(node.args.args)
        if num_params > 5:
            issues.append(
                ComplexityIssue(
                    file_path=file_path,
                    line_number=node.lineno,
                    issue_type="too_many_params",
                    severity="medium",
                    description=f"Function '{node.name}' has {num_params} parameters",
                    suggestion="Consider using a configuration object or reducing parameters",
                )
            )

        return issues

    def _analyze_class(self, node: ast.ClassDef, file_path: str) -> List[ComplexityIssue]:
        """Analyze a single class."""
        issues = []

        # Count methods
        methods = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if len(methods) > 20:
            issues.append(
                ComplexityIssue(
                    file_path=file_path,
                    line_number=node.lineno,
                    issue_type="large_class",
                    severity="medium",
                    description=f"Class '{node.name}' has {len(methods)} methods",
                    suggestion="Consider splitting into smaller, more focused classes",
                )
            )

        return issues

    def _calculate_cyclomatic_complexity(self, node: ast.AST) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity

        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                # Each 'and' or 'or' adds a decision point
                complexity += len(child.values) - 1
            elif isinstance(child, ast.Assert):
                complexity += 1
            elif isinstance(child, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                complexity += 1

        return complexity

    def _calculate_max_nesting(self, node: ast.AST, depth: int = 0) -> int:
        """Calculate maximum nesting depth."""
        max_depth = depth

        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.With, ast.Try)):
                child_depth = self._calculate_max_nesting(child, depth + 1)
                max_depth = max(max_depth, child_depth)
            else:
                child_depth = self._calculate_max_nesting(child, depth)
                max_depth = max(max_depth, child_depth)

        return max_depth

    def _calculate_function_length(self, node: ast.FunctionDef) -> int:
        """Calculate function length in lines."""
        if not node.body:
            return 0

        start_line = node.lineno
        end_line = node.body[-1].end_lineno or node.body[-1].lineno

        return end_line - start_line + 1

    def _get_severity(self, complexity: int) -> str:
        """Get severity based on complexity value."""
        if complexity > self.complexity_threshold * 2:
            return "critical"
        elif complexity > self.complexity_threshold * 1.5:
            return "high"
        elif complexity > self.complexity_threshold:
            return "medium"
        else:
            return "low"
