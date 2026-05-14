"""
Code Parser - Utilities for parsing and analyzing Python code.
"""

import ast
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class FunctionInfo:
    """Information about a function."""

    name: str
    line_number: int
    end_line: int
    args: List[str]
    decorators: List[str]
    is_async: bool
    docstring: Optional[str]
    complexity: int = 0


@dataclass
class ClassInfo:
    """Information about a class."""

    name: str
    line_number: int
    end_line: int
    methods: List[FunctionInfo]
    bases: List[str]
    decorators: List[str]
    docstring: Optional[str]


@dataclass
class ImportInfo:
    """Information about an import."""

    module: str
    names: List[str]
    line_number: int
    is_from_import: bool


@dataclass
class FileInfo:
    """Information about a Python file."""

    path: str
    functions: List[FunctionInfo]
    classes: List[ClassInfo]
    imports: List[ImportInfo]
    total_lines: int
    code_lines: int
    comment_lines: int
    blank_lines: int


class CodeParser:
    """
    Parses Python code and extracts structural information.

    Capabilities:
    - Function/method extraction
    - Class extraction
    - Import analysis
    - Code metrics calculation
    """

    def parse_file(self, file_path: Path) -> FileInfo:
        """Parse a Python file and extract information."""
        try:
            content = file_path.read_text(encoding="utf-8")
            return self.parse_code(content, str(file_path))
        except Exception as e:
            raise RuntimeError(f"Failed to parse {file_path}: {e}")

    def parse_code(self, code: str, file_path: str = "<string>") -> FileInfo:
        """Parse Python code and extract information."""
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            raise RuntimeError(f"Syntax error in {file_path}: {e}")

        lines = code.split("\n")

        # Extract information
        functions = self._extract_functions(tree)
        classes = self._extract_classes(tree)
        imports = self._extract_imports(tree)

        # Calculate metrics
        total_lines = len(lines)
        code_lines, comment_lines, blank_lines = self._count_line_types(lines)

        return FileInfo(
            path=file_path,
            functions=functions,
            classes=classes,
            imports=imports,
            total_lines=total_lines,
            code_lines=code_lines,
            comment_lines=comment_lines,
            blank_lines=blank_lines,
        )

    def _extract_functions(self, tree: ast.AST) -> List[FunctionInfo]:
        """Extract function information from AST."""
        functions = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_info = FunctionInfo(
                    name=node.name,
                    line_number=node.lineno,
                    end_line=node.end_lineno or node.lineno,
                    args=[arg.arg for arg in node.args.args],
                    decorators=[self._get_decorator_name(d) for d in node.decorator_list],
                    is_async=isinstance(node, ast.AsyncFunctionDef),
                    docstring=ast.get_docstring(node),
                )
                functions.append(func_info)

        return functions

    def _extract_classes(self, tree: ast.AST) -> List[ClassInfo]:
        """Extract class information from AST."""
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Extract methods
                methods = []
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        method_info = FunctionInfo(
                            name=child.name,
                            line_number=child.lineno,
                            end_line=child.end_lineno or child.lineno,
                            args=[arg.arg for arg in child.args.args],
                            decorators=[self._get_decorator_name(d) for d in child.decorator_list],
                            is_async=isinstance(child, ast.AsyncFunctionDef),
                            docstring=ast.get_docstring(child),
                        )
                        methods.append(method_info)

                # Extract base classes
                bases = []
                for base in node.bases:
                    if isinstance(base, ast.Name):
                        bases.append(base.id)
                    elif isinstance(base, ast.Attribute):
                        bases.append(self._get_attribute_name(base))

                class_info = ClassInfo(
                    name=node.name,
                    line_number=node.lineno,
                    end_line=node.end_lineno or node.lineno,
                    methods=methods,
                    bases=bases,
                    decorators=[self._get_decorator_name(d) for d in node.decorator_list],
                    docstring=ast.get_docstring(node),
                )
                classes.append(class_info)

        return classes

    def _extract_imports(self, tree: ast.AST) -> List[ImportInfo]:
        """Extract import information from AST."""
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    import_info = ImportInfo(
                        module=alias.name,
                        names=[alias.asname or alias.name],
                        line_number=node.lineno,
                        is_from_import=False,
                    )
                    imports.append(import_info)
            elif isinstance(node, ast.ImportFrom):
                names = [alias.name for alias in node.names]
                import_info = ImportInfo(
                    module=node.module or "",
                    names=names,
                    line_number=node.lineno,
                    is_from_import=True,
                )
                imports.append(import_info)

        return imports

    def _get_decorator_name(self, decorator: ast.AST) -> str:
        """Get decorator name from AST node."""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Attribute):
            return self._get_attribute_name(decorator)
        elif isinstance(decorator, ast.Call):
            if isinstance(decorator.func, ast.Name):
                return decorator.func.id
            elif isinstance(decorator.func, ast.Attribute):
                return self._get_attribute_name(decorator.func)
        return "unknown"

    def _get_attribute_name(self, node: ast.Attribute) -> str:
        """Get full attribute name (e.g., 'module.ClassName')."""
        parts = []
        current = node
        while isinstance(current, ast.Attribute):
            parts.append(current.attr)
            current = current.value
        if isinstance(current, ast.Name):
            parts.append(current.id)
        return ".".join(reversed(parts))

    def _count_line_types(self, lines: List[str]) -> tuple:
        """Count code, comment, and blank lines."""
        code_lines = 0
        comment_lines = 0
        blank_lines = 0

        for line in lines:
            stripped = line.strip()
            if not stripped:
                blank_lines += 1
            elif stripped.startswith("#"):
                comment_lines += 1
            else:
                code_lines += 1

        return code_lines, comment_lines, blank_lines

    def get_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity of code."""
        try:
            tree = ast.parse(code)
            complexity = 1  # Base complexity

            for node in ast.walk(tree):
                if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                    complexity += 1
                elif isinstance(node, ast.ExceptHandler):
                    complexity += 1
                elif isinstance(node, ast.BoolOp):
                    complexity += len(node.values) - 1

            return complexity
        except SyntaxError:
            return 0
