"""
Tests for Validator Agent.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from codeagent.config import Config
from codeagent.llm.provider import LLMProvider
from codeagent.agents.validator import ValidatorAgent, TestResult


@pytest.fixture
def config():
    """Create test configuration."""
    return Config()


@pytest.fixture
def mock_llm_provider():
    """Create mock LLM provider."""
    provider = Mock(spec=LLMProvider)
    provider.analyze.return_value = '''
{
    "root_cause": "Test failure due to refactoring",
    "refactoring_impact": "Function renamed",
    "suggested_fix": "Update test to use new function name",
    "confidence": "high"
}
'''
    return provider


@pytest.fixture
def validator_agent(config, mock_llm_provider):
    """Create ValidatorAgent instance."""
    return ValidatorAgent(config, mock_llm_provider)


class TestValidatorAgent:
    """Test cases for ValidatorAgent."""

    def test_validator_initialization(self, validator_agent):
        """Test validator agent initialization."""
        assert validator_agent.name == "ValidatorAgent"
        assert validator_agent.config is not None
        assert validator_agent.llm is not None

    def test_empty_result(self, validator_agent):
        """Test empty validation result."""
        result = validator_agent._empty_result()
        assert result["total_tests"] == 0
        assert result["tests_passed"] == 0
        assert result["tests_failed"] == 0
        assert result["validation_passed"] is True

    def test_parse_pytest_output(self, validator_agent):
        """Test parsing pytest output."""
        stdout = """
tests/test_example.py::test_function1 PASSED
tests/test_example.py::test_function2 FAILED
tests/test_example.py::test_function3 PASSED
"""
        stderr = ""

        results = validator_agent._parse_pytest_output(stdout, stderr)
        assert len(results) == 3
        assert results[0].test_name == "test_function1"
        assert results[0].passed is True
        assert results[1].test_name == "test_function2"
        assert results[1].passed is False
        assert results[2].test_name == "test_function3"
        assert results[2].passed is True

    def test_validator_no_changes(self, validator_agent, tmp_path):
        """Test validator with no changes to validate."""
        refactor_result = {"applied_proposals": 0}

        result = validator_agent.run(tmp_path, refactor_result=refactor_result, verbose=False)
        assert result["total_tests"] == 0
        assert result["validation_passed"] is True

    @patch("subprocess.run")
    def test_run_tests_success(self, mock_run, validator_agent, tmp_path):
        """Test running tests successfully."""
        # Mock subprocess.run
        mock_run.return_value = MagicMock(
            stdout="tests/test_example.py::test_function PASSED\n",
            stderr="",
            returncode=0,
        )

        # Create test directory
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "test_example.py").write_text("def test_function(): pass")

        results = validator_agent._run_tests(tmp_path, verbose=False)
        assert len(results) == 1
        assert results[0].passed is True

    @patch("subprocess.run")
    def test_run_tests_failure(self, mock_run, validator_agent, tmp_path):
        """Test running tests with failures."""
        # Mock subprocess.run
        mock_run.return_value = MagicMock(
            stdout="tests/test_example.py::test_function FAILED\n",
            stderr="AssertionError: test failed",
            returncode=1,
        )

        # Create test directory
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "test_example.py").write_text("def test_function(): assert False")

        results = validator_agent._run_tests(tmp_path, verbose=False)
        assert len(results) == 1
        assert results[0].passed is False

    def test_validator_execution(self, validator_agent, tmp_path):
        """Test validator agent execution."""
        refactor_result = {"applied_proposals": 1}

        # Create test directory with passing tests
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "__init__.py").write_text("")
        (tmp_path / "tests" / "test_example.py").write_text("""
def test_function():
    assert True
""")

        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(
                stdout="tests/test_example.py::test_function PASSED\n",
                stderr="",
                returncode=0,
            )

            result = validator_agent.run(
                tmp_path,
                refactor_result=refactor_result,
                verbose=False,
            )

            assert "test_results" in result
            assert "total_tests" in result
            assert "tests_passed" in result
            assert "validation_passed" in result
