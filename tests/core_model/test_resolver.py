"""Pins CR handling and the no-silent-fallback rule in CoreModelObjectiveResolver."""

import pytest

from app.core_model.resolver import CoreModelObjectiveResolver
from app.models.requests import (
    AmbiguityStatus,
    ProjectContext,
    RunConfiguration,
    Scope,
    StrategyMode,
)

CR_JSON = (
    '{"target_phenotypes": null, "biological_processes": null, "desired_change": null, '
    '"relevant_concepts": null, "retrieval_targets": null, '
    '"ambiguity_status": "CLARIFICATION_REQUIRED"}'
)
CLEAR_JSON = (
    '{"target_phenotypes": ["heat tolerance"], "biological_processes": ["heat shock response"], '
    '"desired_change": "Increase heat tolerance", "relevant_concepts": ["HSP70"], '
    '"retrieval_targets": ["HSP70 black rhino"], "ambiguity_status": "CLEAR"}'
)
CONFIG = RunConfiguration(max_edits=1, strategy=StrategyMode.MINIMAL)


def _project(objective: str) -> ProjectContext:
    return ProjectContext(
        project_id="t", species="Diceros bicornis", scope=Scope.CONSERVATION, objective=objective
    )


class FakeClient:
    def __init__(self, output: str | None = None, exc: Exception | None = None) -> None:
        self.output = output
        self.exc = exc

    def generate(self, prompt: str) -> str:
        if self.exc is not None:
            raise self.exc
        assert self.output is not None
        return self.output


async def test_heuristic_vague_objective_returns_valid_cr() -> None:
    result = await CoreModelObjectiveResolver().resolve(_project("Improve health"), CONFIG)
    assert result.ambiguity_status == AmbiguityStatus.CLARIFICATION_REQUIRED
    assert result.retrieval_targets == []
    assert result.desired_change == ""


async def test_model_cr_returns_cr() -> None:
    resolver = CoreModelObjectiveResolver(model_client=FakeClient(CR_JSON))
    result = await resolver.resolve(_project("Increase heat tolerance in rhinos."), CONFIG)
    assert result.ambiguity_status == AmbiguityStatus.CLARIFICATION_REQUIRED


async def test_model_clear_is_passed_through() -> None:
    resolver = CoreModelObjectiveResolver(model_client=FakeClient(CLEAR_JSON))
    result = await resolver.resolve(_project("Increase heat tolerance in rhinos."), CONFIG)
    assert result.ambiguity_status == AmbiguityStatus.CLEAR
    assert result.retrieval_targets == ["HSP70 black rhino"]


async def test_model_failure_does_not_fall_back_to_heuristic() -> None:
    # The heuristic would resolve this as CLEAR; with a model client it must raise instead.
    resolver = CoreModelObjectiveResolver(model_client=FakeClient(exc=RuntimeError("boom")))
    with pytest.raises(RuntimeError, match="boom"):
        await resolver.resolve(
            _project("Increase cold tolerance in the mammoth via UCP1 upregulation"), CONFIG
        )


async def test_model_garbage_output_raises() -> None:
    resolver = CoreModelObjectiveResolver(model_client=FakeClient("not json at all"))
    with pytest.raises(ValueError):
        await resolver.resolve(_project("Increase heat tolerance in rhinos."), CONFIG)


async def test_missing_status_is_treated_as_cr() -> None:
    resolver = CoreModelObjectiveResolver(model_client=FakeClient('{"desired_change": "x"}'))
    result = await resolver.resolve(_project("Increase heat tolerance in rhinos."), CONFIG)
    assert result.ambiguity_status == AmbiguityStatus.CLARIFICATION_REQUIRED