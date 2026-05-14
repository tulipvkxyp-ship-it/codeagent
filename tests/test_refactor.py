"""
Tests for Refactor Agent.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch

from codeagent.config import Config
from codeagent.llm.provider import LLMProvider
from codeagent.agents.refactor import RefactorAgent, RefactoringProposal


@pytest.fixture
def config():
    """Create test configuration."""
    return Config()


@pytest.fixture
def mock_llm_provider():
    """Create mock LLM provider."""
    provider = Mock(spec=LLMProvider)
    provider.refactor.return_value = '''
{
    "proposals": [
        {
            "original_code": "def old_function():\\n    pass",
            "refactored_code": "def new_function():\\n    return None",
            "description": "Rename function for clarity",
            "reason": "Better naming convention",
            "priority": 1,
            "impact": "medium"
        }
    ]
}
'''
    return provider


@pytest.fixture
def refactor_agent(config, mock_llm_provider):
    """Create RefactorAgent instance."""
    return RefactorAgent(config, mock_llm_provider)


class TestRefactorAgent:
    """Test cases for RefactorAgent."""

    def test_refactor_initialization(self, refactor_agent):
        """Test refactor agent initialization."""
        assert refactor_agent.name == "RefactorAgent"
        assert refactor_agent.config is not None
        assert refactor_agent.llm is not None

    def test_group_issues_by_file(self, refactor_agent):
        """Test grouping issues by file path."""
        issues = [
            {"file_path": "file1.py", "description": "issue1"},
            {"file_path": "file1.py", "description": "issue2"},
            {"file_path": "file2.py", "description": "issue3"},
        ]

        grouped = refactor_agent._group_issues_by_file(issues)
        assert "file1.py" in grouped
        assert "file2.py" in grouped
        assert len(grouped["file1.py"]) == 2
        assert len(grouped["file2.py"]) == 1

    def test_parse_proposals(self, refactor_agent):
        """Test parsing LLM response into proposals."""
        response = '''
{
    "proposals": [
        {
            "original_code": "def old():\\n    pass",
            "refactored_code": "def new():\\n    return None",
            "description": "Rename function",
            "reason": "Better naming",
            "priority": 1,
            "impact": "medium"
        }
    ]
}
'''
        proposals = refactor_agent._parse_proposals(response, "original code", "test.py")
        assert len(proposals) == 1
        assert isinstance(proposals[0], RefactoringProposal)
        assert proposals[0].file_path == "test.py"
        assert proposals[0].priority == 1

    def test_apply_proposal(self, refactor_agent, tmp_path):
        """Test applying a refactoring proposal."""
        # Create test file
        test_code = '''def old_function():
    pass
'''
        (tmp_path / "test.py").write_text(test_code)

        proposal = RefactoringProposal(
            file_path="test.py",
            original_code="def old_function():\n    pass",
            refactored_code="def new_function():\n    return None",
            description="Rename function",
            reason="Better naming",
            priority=1,
            estimated_impact="medium",
        )

        result = refactor_agent._apply_proposal(tmp_path, proposal, verbose=False)
        assert result is True

        # Verify the change was applied
        new_content = (tmp_path / "test.py").read_text()
        assert "new_function" in new_content

    def test_refactor_execution(self, refactor_agent, tmp_path):
        """Test refactor agent execution."""
        # Create test file
        test_code = '''def complex_function():
    if True:
        if True:
            return 1
    return 0
'''
        (tmp_path / "test.py").write_text(test_code)

        scanner_result = {
            "issues": [
                {"file_path": "test.py", "description": "deep nesting", "line_number": 1}
            ],
            "total_issues": 1,
        }

        result = refactor_agent.run(
            tmp_path,
            scanner_result=scanner_result,
            dry_run=True,
            verbose=False,
        )

        assert "proposals" in result
        assert "total_suggestions" in result
        assert "files_modified" in result
