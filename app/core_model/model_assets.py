"""Download and check Core Model assets (base model + QLoRA adapter) via Hugging Face.

Files land in the Hugging Face cache. merge_adapter.py loads the adapter from a local
checkpoint folder if present, else from settings.adapter_repo_id; from_pretrained reads
the HF cache, so no path wiring is needed.

Does not import torch/transformers/peft at module level.
"""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from pathlib import Path

from app.config import settings

# Keep in sync with BASE_MODEL_NAME in merge_adapter.py and MODEL_NAME in train_qlora.py.
BASE_MODEL_NAME = "Qwen/Qwen3-4B-Instruct-2507"

_REQUIRED_PACKAGES = ("torch", "transformers", "peft", "bitsandbytes", "accelerate")
_ADAPTER_FILES = ("adapter_config.json", "adapter_model.safetensors")
_BASE_PATTERNS = ["*.json", "*.safetensors", "*.txt"]

GPU_INSTALL_HELP = (
    'Install the GPU packages first:  pip install -e ".[gpu]"\n'
    "On RTX 50-series (Blackwell) cards install torch from the CUDA 12.8 index:\n"
    "  pip install torch --index-url https://download.pytorch.org/whl/cu128"
)


def missing_packages() -> list[str]:
    return [p for p in _REQUIRED_PACKAGES if importlib.util.find_spec(p) is None]


def cuda_available() -> bool:
    try:
        import torch

        return bool(torch.cuda.is_available())
    except Exception:
        return False


def preflight() -> list[str]:
    """Return human-readable problems that stop the model from running here."""
    problems: list[str] = []
    missing = missing_packages()
    if missing:
        problems.append(f"Missing packages: {', '.join(missing)}")
    elif not cuda_available():
        problems.append("CUDA is not available (an NVIDIA GPU with CUDA is required).")
    return problems


def _cached(repo_id: str, patterns: list[str] | None = None) -> Path | None:
    try:
        from huggingface_hub import snapshot_download

        return Path(
            snapshot_download(repo_id=repo_id, allow_patterns=patterns, local_files_only=True)
        )
    except Exception:
        return None


def assets_present() -> bool:
    """True if adapter and base model are already in the local HF cache."""
    adapter = _cached(settings.adapter_repo_id)
    if adapter is None or any(not (adapter / f).exists() for f in _ADAPTER_FILES):
        return False
    return _cached(BASE_MODEL_NAME, _BASE_PATTERNS) is not None


def download_model_assets(log: Callable[[str], None] = print) -> int:
    """Download adapter and base model into the HF cache. Returns 0 on success."""
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        log("huggingface-hub is not installed.")
        return 1

    try:
        log(f"Downloading adapter {settings.adapter_repo_id} ...")
        adapter_path = Path(snapshot_download(repo_id=settings.adapter_repo_id))
        missing = [f for f in _ADAPTER_FILES if not (adapter_path / f).exists()]
        if missing:
            log(f"Adapter download is incomplete, missing: {', '.join(missing)}")
            return 1

        log(f"Downloading base model {BASE_MODEL_NAME} (roughly 8 GB) ...")
        snapshot_download(repo_id=BASE_MODEL_NAME, allow_patterns=_BASE_PATTERNS)
    except Exception as exc:
        log(f"Download failed: {exc}")
        return 1

    log("Model assets are in the Hugging Face cache.")
    return 0