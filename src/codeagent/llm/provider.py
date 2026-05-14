"""
LLM Provider - Unified interface for Language Model providers.
"""

from abc import ABC, abstractmethod
from typing import Optional

from codeagent.config import LLMConfig


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def analyze(self, prompt: str) -> str:
        """Analyze code and return insights."""
        pass

    @abstractmethod
    def refactor(self, prompt: str) -> str:
        """Generate refactoring proposals."""
        pass

    @abstractmethod
    def complete(self, prompt: str, max_tokens: int = None) -> str:
        """Generate completion for a prompt."""
        pass


class ClaudeProvider(BaseLLMProvider):
    """Anthropic Claude provider."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize Claude client."""
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=self.config.api_key)
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize Claude client: {e}")

    def analyze(self, prompt: str) -> str:
        """Analyze code using Claude."""
        return self._call_api(
            system="You are an expert code analyst. Analyze the provided code and identify issues, smells, and improvements.",
            user=prompt,
        )

    def refactor(self, prompt: str) -> str:
        """Generate refactoring proposals using Claude."""
        return self._call_api(
            system="You are an expert code refactoring assistant. Generate high-quality refactoring proposals that improve code quality while preserving functionality.",
            user=prompt,
        )

    def complete(self, prompt: str, max_tokens: int = None) -> str:
        """Generate completion using Claude."""
        return self._call_api(
            system="You are a helpful coding assistant.",
            user=prompt,
            max_tokens=max_tokens,
        )

    def _call_api(self, system: str, user: str, max_tokens: int = None) -> str:
        """Call Claude API."""
        if not self.client:
            raise RuntimeError("Claude client not initialized")

        try:
            response = self.client.messages.create(
                model=self.config.model,
                max_tokens=max_tokens or self.config.max_tokens_per_request,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
            return response.content[0].text
        except Exception as e:
            raise RuntimeError(f"Claude API call failed: {e}")


class OpenAIProvider(BaseLLMProvider):
    """OpenAI GPT provider."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize OpenAI client."""
        try:
            import openai
            self.client = openai.OpenAI(api_key=self.config.api_key)
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize OpenAI client: {e}")

    def analyze(self, prompt: str) -> str:
        """Analyze code using GPT."""
        return self._call_api(
            system="You are an expert code analyst. Analyze the provided code and identify issues, smells, and improvements.",
            user=prompt,
        )

    def refactor(self, prompt: str) -> str:
        """Generate refactoring proposals using GPT."""
        return self._call_api(
            system="You are an expert code refactoring assistant. Generate high-quality refactoring proposals that improve code quality while preserving functionality.",
            user=prompt,
        )

    def complete(self, prompt: str, max_tokens: int = None) -> str:
        """Generate completion using GPT."""
        return self._call_api(
            system="You are a helpful coding assistant.",
            user=prompt,
            max_tokens=max_tokens,
        )

    def _call_api(self, system: str, user: str, max_tokens: int = None) -> str:
        """Call OpenAI API."""
        if not self.client:
            raise RuntimeError("OpenAI client not initialized")

        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                max_tokens=max_tokens or self.config.max_tokens_per_request,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API call failed: {e}")


class MiMoProvider(BaseLLMProvider):
    """Xiaomi MiMo provider."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize MiMo client."""
        # MiMo API integration would go here
        # For now, using OpenAI-compatible interface
        try:
            import openai
            self.client = openai.OpenAI(
                api_key=self.config.api_key,
                base_url="https://api.mimo.xiaomi.com/v1",  # Example endpoint
            )
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize MiMo client: {e}")

    def analyze(self, prompt: str) -> str:
        """Analyze code using MiMo."""
        return self._call_api(
            system="You are an expert code analyst. Analyze the provided code and identify issues, smells, and improvements.",
            user=prompt,
        )

    def refactor(self, prompt: str) -> str:
        """Generate refactoring proposals using MiMo."""
        return self._call_api(
            system="You are an expert code refactoring assistant. Generate high-quality refactoring proposals that improve code quality while preserving functionality.",
            user=prompt,
        )

    def complete(self, prompt: str, max_tokens: int = None) -> str:
        """Generate completion using MiMo."""
        return self._call_api(
            system="You are a helpful coding assistant.",
            user=prompt,
            max_tokens=max_tokens,
        )

    def _call_api(self, system: str, user: str, max_tokens: int = None) -> str:
        """Call MiMo API."""
        if not self.client:
            raise RuntimeError("MiMo client not initialized")

        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                max_tokens=max_tokens or self.config.max_tokens_per_request,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"MiMo API call failed: {e}")


class LLMProvider:
    """
    Unified LLM Provider interface.

    Supports multiple providers:
    - Claude (Anthropic)
    - GPT (OpenAI)
    - MiMo (Xiaomi)
    """

    def __init__(self, config: LLMConfig):
        self.config = config
        self.provider = self._create_provider()

    def _create_provider(self) -> BaseLLMProvider:
        """Create the appropriate LLM provider based on configuration."""
        provider_name = self.config.provider.lower()

        if provider_name == "claude":
            return ClaudeProvider(self.config)
        elif provider_name == "openai":
            return OpenAIProvider(self.config)
        elif provider_name == "mimo":
            return MiMoProvider(self.config)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider_name}")

    def analyze(self, prompt: str) -> str:
        """Analyze code using the configured provider."""
        return self.provider.analyze(prompt)

    def refactor(self, prompt: str) -> str:
        """Generate refactoring proposals using the configured provider."""
        return self.provider.refactor(prompt)

    def complete(self, prompt: str, max_tokens: int = None) -> str:
        """Generate completion using the configured provider."""
        return self.provider.complete(prompt, max_tokens)
