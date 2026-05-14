"""
Base Agent class for all CodeAgent agents.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional

from codeagent.config import Config
from codeagent.llm.provider import LLMProvider


class BaseAgent(ABC):
    """
    Abstract base class for all CodeAgent agents.

    Each agent follows a standard lifecycle:
    1. initialize() - Set up agent resources
    2. execute() - Run the agent's main logic
    3. finalize() - Clean up and return results
    """

    def __init__(self, config: Config, llm_provider: LLMProvider):
        self.config = config
        self.llm = llm_provider
        self.name = self.__class__.__name__

    def run(self, codebase_path: Path, **kwargs) -> Dict[str, Any]:
        """
        Run the agent lifecycle.

        Args:
            codebase_path: Path to the codebase
            **kwargs: Additional arguments for the agent

        Returns:
            Dictionary with agent results
        """
        self.initialize()
        result = self.execute(codebase_path, **kwargs)
        return self.finalize(result)

    def initialize(self):
        """Initialize agent resources. Override if needed."""
        pass

    @abstractmethod
    def execute(self, codebase_path: Path, **kwargs) -> Dict[str, Any]:
        """
        Execute the agent's main logic.

        Args:
            codebase_path: Path to the codebase
            **kwargs: Additional arguments

        Returns:
            Dictionary with execution results
        """
        pass

    def finalize(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Finalize and return results. Override if needed.

        Args:
            result: Raw execution results

        Returns:
            Processed results
        """
        return result

    def _collect_python_files(self, codebase_path: Path) -> list[Path]:
        """Collect all Python files in the codebase."""
        python_files = []
        for py_file in codebase_path.rglob("*.py"):
            # Skip hidden directories and __pycache__
            parts = py_file.parts
            if any(p.startswith(".") or p == "__pycache__" for p in parts):
                continue
            python_files.append(py_file)
        return python_files
