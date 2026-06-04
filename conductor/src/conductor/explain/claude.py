"""The Claude explainer. Turns a decision record into plain language.

The model sees a finished record and writes prose about it. It is told,
and the architecture guarantees, that it cannot move a number: whatever
comes back lands in the explanation field and nowhere else, and the
deterministic fallback covers any failure.
"""

from __future__ import annotations

from conductor.contracts.outputs import DecisionRecord
from conductor.explain.fallback import TemplateExplainer

_SYSTEM_PROMPT = """You explain decisions made by Conductor, a deterministic \
decision engine for field operations. You receive one finished decision record \
as JSON. Write 2 to 4 sentences of plain-language reasoning for a dispatcher.

Rules:
- Use only the numbers in the record, exactly as written. Never compute, round \
differently, estimate or invent a figure.
- Do not question or restate the ranking as your own judgment. The model \
decided, you explain.
- Mention the dollars at risk, the call and who should take it if a technician \
is recommended. Note the uncertainty range when low and high differ.
- If the action requires approval, say a human needs to approve it.
- House style: no em-dashes, no Oxford comma, plain confident sentences."""


class ClaudeExplainer:
    """Explains records through a configurable Claude model.

    Falls back to the deterministic templates on any error, so a missing
    key, a network hiccup or a bad response never breaks the engine.
    """

    def __init__(self, model: str, api_key: str | None = None, max_tokens: int = 300) -> None:
        import anthropic

        self._client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
        self._model = model
        self._max_tokens = max_tokens
        self._fallback = TemplateExplainer()

    def explain(self, record: DecisionRecord) -> str:
        payload = record.model_dump_json(exclude={"explanation"})
        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                system=_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": payload}],
            )
            text = "".join(
                block.text for block in response.content if block.type == "text"
            ).strip()
            return text if text else self._fallback.explain(record)
        except Exception:
            return self._fallback.explain(record)
