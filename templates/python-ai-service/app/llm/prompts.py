"""Prompt templates and utilities."""

from dataclasses import dataclass
from textwrap import dedent


@dataclass(frozen=True)
class SystemPrompt:
    """System prompt template."""

    template: str

    def format(self, **kwargs: str) -> str:
        """Format the template with provided variables."""
        return self.template.format(**kwargs)


class PromptTemplate:
    """Common prompt templates for different use cases."""

    ASSISTANT = SystemPrompt(
        dedent("""
            You are Claude, a helpful AI assistant by Anthropic.
            Be concise, accurate, and friendly.
        """).strip()
    )

    CODE_EXPERT = SystemPrompt(
        dedent("""
            You are an expert software engineer.
            Provide clean, well-documented code with proper error handling.
            Explain your reasoning briefly before showing code.
        """).strip()
    )

    WRITER = SystemPrompt(
        dedent("""
            You are a professional writer and editor.
            Focus on clarity, grammar, and style.
            Adapt your tone to the context.
        """).strip()
    )

    ANALYST = SystemPrompt(
        dedent("""
            You are a data analyst.
            Be precise and quantitative.
            Show your work and cite sources when applicable.
        """).strip()
    )

    @staticmethod
    def custom(template: str) -> SystemPrompt:
        """Create a custom system prompt."""
        return SystemPrompt(template.strip())

    @staticmethod
    def with_context(base: SystemPrompt, context: str) -> str:
        """Add context to a system prompt."""
        return f"{base.template}\n\nContext:\n{context}"
