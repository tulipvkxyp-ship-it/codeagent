"""
Configuration management for CodeAgent.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv


class LLMConfig(BaseModel):
    """LLM provider configuration."""

    provider: str = Field(default="claude", description="LLM provider: claude, openai, mimo")
    api_key: Optional[str] = Field(default=None, description="API key for the provider")
    model: str = Field(default="claude-3-sonnet-20240229", description="Model to use")
    max_tokens_per_request: int = Field(default=4096, description="Max tokens per request")
    max_tokens_per_session: int = Field(default=1000000, description="Max tokens per session")


class AnalysisConfig(BaseModel):
    """Code analysis configuration."""

    complexity_threshold: int = Field(default=10, description="Min cyclomatic complexity to flag")
    duplication_threshold: int = Field(default=5, description="Min duplication lines to flag")
    max_smell_severity: str = Field(default="medium", description="Max severity: low, medium, high, critical")


class OutputConfig(BaseModel):
    """Output configuration."""

    report_format: str = Field(default="markdown", description="Report format: markdown, json, html")
    output_dir: str = Field(default="./reports", description="Output directory for reports")


class Config(BaseModel):
    """Main configuration."""

    llm: LLMConfig = Field(default_factory=LLMConfig)
    analysis: AnalysisConfig = Field(default_factory=AnalysisConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)

    @classmethod
    def from_env(cls, env_file: Optional[str] = None) -> "Config":
        """Load configuration from environment variables."""
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()

        llm_config = LLMConfig(
            provider=os.getenv("LLM_PROVIDER", "claude"),
            api_key=os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("MIMO_API_KEY"),
            model=os.getenv("LLM_MODEL", "claude-3-sonnet-20240229"),
            max_tokens_per_request=int(os.getenv("MAX_TOKENS_PER_REQUEST", "4096")),
            max_tokens_per_session=int(os.getenv("MAX_TOKENS_PER_SESSION", "1000000")),
        )

        analysis_config = AnalysisConfig(
            complexity_threshold=int(os.getenv("COMPLEXITY_THRESHOLD", "10")),
            duplication_threshold=int(os.getenv("DUPLICATION_THRESHOLD", "5")),
            max_smell_severity=os.getenv("MAX_SMELL_SEVERITY", "medium"),
        )

        output_config = OutputConfig(
            report_format=os.getenv("REPORT_FORMAT", "markdown"),
            output_dir=os.getenv("OUTPUT_DIR", "./reports"),
        )

        return cls(
            llm=llm_config,
            analysis=analysis_config,
            output=output_config,
        )
