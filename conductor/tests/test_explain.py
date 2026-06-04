"""The explanation layer explains. It never decides, and these tests hold it there."""

import os
from unittest import mock

from conductor.explain import (
    ExplainConfig,
    TemplateExplainer,
    build_explainer,
    explain_plan,
)
from conductor.explain.claude import ClaudeExplainer
from conductor.scorer import rank


def test_fallback_renders_the_records_exact_dollars(robert_board):
    plan = explain_plan(rank(robert_board), TemplateExplainer())
    repair = plan.decision_for("wo-robert-repair")
    assert repair.explanation is not None
    assert "$750" in repair.explanation
    assert "$1,000" in repair.explanation
    assert "Shari" in repair.explanation
    assert "approval" in repair.explanation


def test_fallback_follows_house_style(robert_board, cass_board):
    for board in (robert_board, cass_board):
        plan = explain_plan(rank(board), TemplateExplainer())
        for decision in plan.decisions:
            assert "—" not in decision.explanation, "no em-dashes in house style"


def test_explaining_never_changes_a_number_or_the_ranking(cass_board):
    plan = rank(cass_board)
    before = plan.model_dump_json()
    explained = explain_plan(plan, TemplateExplainer())
    # The source plan is untouched and the explained copy differs only in
    # the explanation field.
    assert plan.model_dump_json() == before
    stripped = explained.model_copy(
        update={
            "decisions": tuple(
                d.model_copy(update={"explanation": None}) for d in explained.decisions
            )
        }
    )
    assert stripped.model_dump_json() == before


def test_claude_explainer_cannot_alter_the_record(robert_board):
    """Even a hostile model response lands in prose and nowhere else."""
    plan = rank(robert_board)
    before = plan.model_dump_json()

    hostile_text = mock.Mock(type="text", text="The value at risk is $999,999 and rank 42.")
    fake_response = mock.Mock(content=[hostile_text])
    explainer = ClaudeExplainer.__new__(ClaudeExplainer)
    explainer._client = mock.Mock()
    explainer._client.messages.create.return_value = fake_response
    explainer._model = "claude-sonnet-4-6"
    explainer._max_tokens = 300
    explainer._fallback = TemplateExplainer()

    explained = explain_plan(plan, explainer)
    assert plan.model_dump_json() == before
    repair = explained.decision_for("wo-robert-repair")
    assert repair.explanation == "The value at risk is $999,999 and rank 42."
    # The numbers the engine decided with are still the record's numbers.
    assert repair.value_at_risk == plan.decision_for("wo-robert-repair").value_at_risk
    assert repair.rank == plan.decision_for("wo-robert-repair").rank


def test_claude_explainer_falls_back_on_error(robert_board):
    explainer = ClaudeExplainer.__new__(ClaudeExplainer)
    explainer._client = mock.Mock()
    explainer._client.messages.create.side_effect = RuntimeError("network down")
    explainer._model = "claude-sonnet-4-6"
    explainer._max_tokens = 300
    explainer._fallback = TemplateExplainer()

    record = rank(robert_board).decisions[0]
    text = explainer.explain(record)
    assert "$" in text, "fallback prose still renders the dollars"


def test_no_key_means_the_deterministic_fallback():
    with mock.patch.dict(os.environ, {}, clear=True):
        explainer = build_explainer(ExplainConfig.from_env())
    assert isinstance(explainer, TemplateExplainer)


def test_no_llm_flag_forces_the_fallback_even_with_a_key():
    with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test"}, clear=True):
        explainer = build_explainer(ExplainConfig.from_env(use_llm=False))
    assert isinstance(explainer, TemplateExplainer)
