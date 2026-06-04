"""Explainer selection. Model and key come from config, never hardcoded.

claude-sonnet-4-6 is the default: a current cost-effective Sonnet-class
model, verified against docs.claude.com, swappable via CONDUCTOR_EXPLAIN_MODEL.
With no key, the deterministic fallback runs and the engine works anyway.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from conductor.explain.base import Explainer
from conductor.explain.fallback import TemplateExplainer

DEFAULT_MODEL = "claude-sonnet-4-6"


@dataclass(frozen=True)
class ExplainConfig:
    model: str = DEFAULT_MODEL
    api_key: str | None = None
    use_llm: bool = True

    @classmethod
    def from_env(cls, use_llm: bool = True) -> ExplainConfig:
        return cls(
            model=os.environ.get("CONDUCTOR_EXPLAIN_MODEL", DEFAULT_MODEL),
            api_key=os.environ.get("ANTHROPIC_API_KEY"),
            use_llm=use_llm,
        )


def build_explainer(config: ExplainConfig) -> Explainer:
    """The Claude explainer when configured for it, templates otherwise."""
    if config.use_llm and config.api_key:
        from conductor.explain.claude import ClaudeExplainer

        return ClaudeExplainer(model=config.model, api_key=config.api_key)
    return TemplateExplainer()
