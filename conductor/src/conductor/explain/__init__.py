"""The explanation layer. Reads a finished DecisionRecord, returns prose.

Rule one lives at this boundary: the deterministic model decides, the
LLM explains. Nothing in this package produces or changes a number, a
score or a ranking. The deterministic fallback means the engine runs
with no model and no key.
"""

from conductor.explain.base import Explainer, explain_plan
from conductor.explain.config import ExplainConfig, build_explainer
from conductor.explain.fallback import TemplateExplainer

__all__ = [
    "ExplainConfig",
    "Explainer",
    "TemplateExplainer",
    "build_explainer",
    "explain_plan",
]
