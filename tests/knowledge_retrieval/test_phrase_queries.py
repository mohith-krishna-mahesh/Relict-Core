"""Tests for phrase-style query handling in UniProt and NCBI eUtils clients."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from app.knowledge_retrieval.common.ncbi.eutils import NCBIeUtilsClient
from app.knowledge_retrieval.common.uniprot import UniprotClient


@pytest.mark.asyncio
async def test_uniprot_uses_free_text_for_phrase_targets() -> None:
    client = UniprotClient()
    fake_resp = SimpleNamespace(json=lambda: {"results": []})
    mock_get = AsyncMock(return_value=fake_resp)
    with patch.object(client, "_get", new=mock_get):
        await client.query(targets=["MHC class II locus"], species="Diceros bicornis")
    sent_query = mock_get.call_args.kwargs["params"]["query"]
    assert '("MHC class II locus")' in sent_query
    assert "gene:MHC class II locus" not in sent_query
    assert 'organism_name:"Diceros bicornis"' in sent_query


@pytest.mark.asyncio
async def test_uniprot_uses_gene_field_for_symbol_targets() -> None:
    client = UniprotClient()
    fake_resp = SimpleNamespace(json=lambda: {"results": []})
    mock_get = AsyncMock(return_value=fake_resp)
    with patch.object(client, "_get", new=mock_get):
        await client.query(targets=["UCP1"], species="Mammuthus primigenius")
    sent_query = mock_get.call_args.kwargs["params"]["query"]
    assert "gene:UCP1" in sent_query
    assert 'organism_name:"Mammuthus primigenius"' in sent_query


@pytest.mark.asyncio
async def test_ncbi_eutils_uses_free_text_for_phrase_targets() -> None:
    client = NCBIeUtilsClient()
    fake_resp = SimpleNamespace(json=lambda: {"esearchresult": {"idlist": []}})
    mock_get = AsyncMock(return_value=fake_resp)
    with patch.object(client, "_get", new=mock_get):
        await client.query(targets=["MHC class II locus"], species="Diceros bicornis")
    sent_term = mock_get.call_args.kwargs["params"]["term"]
    assert '("MHC class II locus")' in sent_term
    assert "[Gene]" not in sent_term
    assert "Diceros bicornis[Organism]" in sent_term


@pytest.mark.asyncio
async def test_ncbi_eutils_uses_gene_qualifier_for_symbol_targets() -> None:
    client = NCBIeUtilsClient()
    fake_resp = SimpleNamespace(json=lambda: {"esearchresult": {"idlist": []}})
    mock_get = AsyncMock(return_value=fake_resp)
    with patch.object(client, "_get", new=mock_get):
        await client.query(targets=["UCP1"], species="Mammuthus primigenius")
    sent_term = mock_get.call_args.kwargs["params"]["term"]
    assert "UCP1[Gene]" in sent_term
    assert "Mammuthus primigenius[Organism]" in sent_term
