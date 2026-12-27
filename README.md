# Relict-Core

Backend engine for Relict. It turns a natural-language biological or gene-editing objective into an evidence-grounded, constrained strategy.

Pipeline (orchestrated by `app/run_manager/orchestrator.py`):

Objective Resolution (the only learned component) -> Knowledge Retrieval -> Planner -> Validator -> Post-Plan Analysis

Everything after Objective Resolution is deterministic. The model refuses to guess: ambiguous objectives return `CLARIFICATION_REQUIRED`.

## Requirements

- Python 3.11+
- NVIDIA GPU with CUDA (the fine-tuned model runs in 4-bit and does not run on CPU)
- About 8 GB of free disk for the base model and adapter (Hugging Face cache)

## Quick start

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -e ".[gpu]"
relict-core bootstrap
relict-core status
relict-core start
```

On RTX 50-series (Blackwell) GPUs, install torch from the cu128 index first:

```powershell
pip install torch --index-url https://download.pytorch.org/whl/cu128
```

`relict-core start` serves the API on port 8000. Look for "fine-tuned adapter active" in the startup log.

`relict-core bootstrap --skip-model` (or `RELICT_SKIP_MODEL_DOWNLOAD=1`) is for development and CI only. Without the model, objective resolution uses a regex heuristic that is not suitable for real runs.

Never commit `.env`; it holds the API key.

## Tests

```powershell
python -m pytest -q
```

One timing test, `tests/knowledge_retrieval/test_adversarial.py::test_bulk_lookup_performance`, depends on machine speed and may fail on slower machines.

## Documentation

- [Self-hosting and bootstrap](docs/self-hosting.md)
- [Architecture](docs/architecture.md)
- [Core model known issues](app/core_model/training/KNOWN_ISSUES.md) (includes the over-refusal limitation on short objectives)
- [External data source reference](docs/oracle-api-reference.md) (upstream APIs used by Knowledge Retrieval)
- [Known issues](KNOWN_ISSUES.md)
- API contract: `app/openapi/api.contract.json`