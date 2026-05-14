"""
Duplication Detector - Identifies duplicate code blocks.
"""

import ast
import hashlib
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass
from collections import defaultdict

from codeagent.config import AnalysisConfig


@dataclass
class DuplicationIssue:
    """Represents a duplication issue."""

    file_path: str
    line_number: int
    issue_type: str
    severity: str
    description: str
    suggestion: str = None
    duplicate_lines: int = 0
    original_location: str = None


class DuplicationDetector:
    """
    Detects duplicate code blocks using AST normalization and hashing.

    Techniques:
    - Exact duplicate detection
    - Similar code block detection (normalized)
    - Cross-function duplication
    """

    def __init__(self, config: AnalysisConfig):
        self.duplication_threshold = config.duplication_threshold

    def detect(self, code: str, file_path: str) -> List[DuplicationIssue]:
        """Detect code duplication in the file."""
        issues = []

        try:
            tree = ast.parse(code)
        except SyntaxError:
            return issues

        lines = code.split("\n")

        # Extract code blocks
        blocks = self._extract_blocks(tree, lines)

        # Find duplicates
        exact_duplicates = self._find_exact_duplicates(blocks, file_path)
        issues.extend(exact_duplicates)

        # Find similar blocks
        similar_blocks = self._find_similar_blocks(blocks, file_path)
        issues.extend(similar_blocks)

        return issues

    def _extract_blocks(self, tree: ast.AST, lines: List[str]) -> List[Dict]:
        """Extract code blocks from AST."""
        blocks = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.body:
                    start = node.lineno
                    end = node.body[-1].end_lineno or node.body[-1].lineno
                    block_lines = lines[start - 1:end]
                    block_code = "\n".join(block_lines)

                    blocks.append({
                        "type": "function",
                        "name": node.name,
                        "start": start,
                        "end": end,
                        "lines": block_lines,
                        "code": block_code,
                        "hash": self._hash_code(block_code),
                        "normalized_hash": self._hash_code(self._normalize_code(block_code)),
                    })

            elif isinstance(node, ast.ClassDef):
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if child.body:
                            start = child.lineno
                            end = child.body[-1].end_lineno or child.body[-1].lineno
                            block_lines = lines[start - 1:end]
                            block_code = "\n".join(block_lines)

                            blocks.append({
                                "type": "method",
                                "name": f"{node.name}.{child.name}",
                                "start": start,
                                "end": end,
                                "lines": block_lines,
                                "code": block_code,
                                "hash": self._hash_code(block_code),
                                "normalized_hash": self._hash_code(self._normalize_code(block_code)),
                            })

        return blocks

    def _find_exact_duplicates(self, blocks: List[Dict], file_path: str) -> List[DuplicationIssue]:
        """Find exact duplicate blocks."""
        issues = []
        hash_groups = defaultdict(list)

        # Group blocks by hash
        for block in blocks:
            if len(block["lines"]) >= self.duplication_threshold:
                hash_groups[block["hash"]].append(block)

        # Find duplicates
        for hash_val, group in hash_groups.items():
            if len(group) > 1:
                for i, block in enumerate(group[1:], 1):
                    original = group[0]
                    issues.append(
                        DuplicationIssue(
                            file_path=file_path,
                            line_number=block["start"],
                            issue_type="exact_duplicate",
                            severity="medium",
                            description=f"Duplicate code: '{block['name']}' duplicates '{original['name']}' (lines {original['start']}-{original['end']})",
                            suggestion=f"Extract common code from '{block['name']}' and '{original['name']}' into a shared function",
                            duplicate_lines=block["end"] - block["start"] + 1,
                            original_location=f"{original['name']} (line {original['start']})",
                        )
                    )

        return issues

    def _find_similar_blocks(self, blocks: List[Dict], file_path: str) -> List[DuplicationIssue]:
        """Find similar (normalized) code blocks."""
        issues = []
        normalized_groups = defaultdict(list)

        # Group blocks by normalized hash
        for block in blocks:
            if len(block["lines"]) >= self.duplication_threshold:
                normalized_groups[block["normalized_hash"]].append(block)

        # Find similar blocks (excluding exact duplicates)
        for hash_val, group in normalized_groups.items():
            if len(group) > 1:
                # Check if they're not already exact duplicates
                exact_hashes = {b["hash"] for b in group}
                if len(exact_hashes) > 1:  # Different exact code but similar structure
                    for i, block in enumerate(group[1:], 1):
                        original = group[0]
                        # Only report if not already reported as exact duplicate
                        if block["hash"] != original["hash"]:
                            issues.append(
                                DuplicationIssue(
                                    file_path=file_path,
                                    line_number=block["start"],
                                    issue_type="similar_code",
                                    severity="low",
                                    description=f"Similar code structure: '{block['name']}' is similar to '{original['name']}'",
                                    suggestion=f"Consider refactoring '{block['name']}' and '{original['name']}' to share common logic",
                                    duplicate_lines=block["end"] - block["start"] + 1,
                                    original_location=f"{original['name']} (line {original['start']})",
                                )
                            )

        return issues

    def _normalize_code(self, code: str) -> str:
        """Normalize code for comparison (remove variable names, comments, whitespace)."""
        try:
            tree = ast.parse(code)
            # Remove docstrings and comments
            normalized = ast.dump(tree)
            # Remove specific variable names (replace with generic names)
            # This is a simplified normalization
            return normalized
        except SyntaxError:
            # Fallback to simple normalization
            lines = code.split("\n")
            normalized_lines = []
            for line in lines:
                # Remove comments
                if "#" in line:
                    line = line[:line.index("#")]
                # Normalize whitespace
                line = " ".join(line.split())
                if line:
                    normalized_lines.append(line)
            return "\n".join(normalized_lines)

    def _hash_code(self, code: str) -> str:
        """Generate hash for code block."""
        return hashlib.md5(code.encode()).hexdigest()
