"""
CodeAgent - AI-driven automated code review and refactoring system.

A multi-agent system that scans codebases for technical debt,
generates refactoring proposals, and validates changes through
automated testing.
"""

__version__ = "0.1.0"
__author__ = "CodeAgent Team"

from codeagent.orchestrator import Orchestrator
from codeagent.config import Config

__all__ = ["Orchestrator", "Config"]
