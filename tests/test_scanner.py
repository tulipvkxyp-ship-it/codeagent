"""
Tests for Scanner Agent.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch

from codeagent.config import Config, AnalysisConfig
from codeagent.llm.provider import LLMProvider
from codeagent.agents.scanner import ScannerAgent


@pytest.fixture
def config():
    """Create test configuration."""
    return Config(
        analysis=AnalysisConfig(
            complexity_threshold=10,
            duplication_threshold=5,
            max_smell_severity="medium",
        )
    )


@pytest.fixture
def mock_llm_provider():
    """Create mock LLM provider."""
    provider = Mock(spec=LLMProvider)
    provider.analyze.return_value = '{"issues": []}'
    return provider


@pytest.fixture
def scanner_agent(config, mock_llm_provider):
    """Create ScannerAgent instance."""
    return ScannerAgent(config, mock_llm_provider)


class TestScannerAgent:
    """Test cases for ScannerAgent."""

    def test_scanner_initialization(self, scanner_agent):
        """Test scanner agent initialization."""
        assert scanner_agent.name == "ScannerAgent"
        assert scanner_agent.config is not None
        assert scanner_agent.llm is not None

    def test_collect_python_files(self, scanner_agent, tmp_path):
        """Test collecting Python files from directory."""
        # Create test files
        (tmp_path / "test1.py").write_text("print('hello')")
        (tmp_path / "test2.py").write_text("print('world')")
        (tmp_path / "not_python.txt").write_text("not python")

        # Create subdirectory
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "test3.py").write_text("print('subdir')")

        files = scanner_agent._collect_python_files(tmp_path)
        assert len(files) == 3
        assert all(f.suffix == ".py" for f in files)

    def test_scanner_execution(self, scanner_agent, tmp_path):
        """Test scanner agent execution."""
        # Create a test Python file
        test_code = '''
def complex_function(x, y, z):
    if x > 0:
        if y > 0:
            if z > 0:
                return x + y + z
            else:
                return x + y
        else:
            return x
    else:
        return 0

class GodClass:
    def method1(self): pass
    def method2(self): pass
    def method3(self): pass
    def method4(self): pass
    def method5(self): pass
    def method6(self): pass
    def method7(self): pass
    def method8(self): pass
    def method9(self): pass
    def method10(self): pass
'''
        (tmp_path / "test.py").write_text(test_code)

        result = scanner_agent.run(tmp_path, verbose=False)

        assert "issues" in result
        assert "total_issues" in result
        assert "files_scanned" in result
        assert result["files_scanned"] == 1

    def test_scanner_with_empty_file(self, scanner_agent, tmp_path):
        """Test scanner with empty Python file."""
        (tmp_path / "empty.py").write_text("")

        result = scanner_agent.run(tmp_path, verbose=False)
        assert result["files_scanned"] == 1

    def test_scanner_with_syntax_error(self, scanner_agent, tmp_path):
        """Test scanner with file containing syntax errors."""
        (tmp_path / "bad_syntax.py").write_text("def invalid syntax here")

        result = scanner_agent.run(tmp_path, verbose=False)
        assert result["files_scanned"] == 1
