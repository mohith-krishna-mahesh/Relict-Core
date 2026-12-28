"""Tests for Genome10K conservation and de-extinction clients."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from app.knowledge_retrieval.conservation.genome10k import (
    Genome10KClient as ConservationGenome10KClient,
)
from app.knowledge_retrieval.de_extinction.genome10k import (
    Genome10KClient as DeExtinctionGenome10KClient,
)


@pytest.mark.parametrize(
    "client_cls",
    [ConservationGenome10KClient, DeExtinctionGenome10KClient],
)
@pytest.mark.asyncio
async def test_genome10k_returns_empty_when_species_not_in_response(client_cls) -> None:
    client = client_cls()
    fake_resp = SimpleNamespace(text="<html><body>GenomeArk home page</body></html>")
    with patch.object(client, "_get", new=AsyncMock(return_value=fake_resp)):
        records = await client.query(targets=["MHC"], species="Diceros bicornis")
    assert records == []


@pytest.mark.parametrize(
    "client_cls",
    [ConservationGenome10KClient, DeExtinctionGenome10KClient],
)
@pytest.mark.asyncio
async def test_genome10k_returns_record_when_species_present(client_cls) -> None:
    client = client_cls()
    fake_resp = SimpleNamespace(text="<html><body>Assembly for Diceros_bicornis</body></html>")
    with patch.object(client, "_get", new=AsyncMock(return_value=fake_resp)):
        records = await client.query(targets=["MHC"], species="Diceros bicornis")
    assert len(records) == 1
    assert records[0].entity_a == "Diceros bicornis"
    assert records[0].relationship == "species_assembly"
