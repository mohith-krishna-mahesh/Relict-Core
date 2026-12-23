"""AdapterModelClient: ModelClient backed by the local PEFT adapter.

torch/peft are imported lazily so the base install can still import the app.
Only constructed when settings.use_adapter_model is True.
"""

import threading

from app.core_model.inference.base import ModelClient


class AdapterModelClient(ModelClient):
    def __init__(self, max_new_tokens: int = 512) -> None:
        self.max_new_tokens = max_new_tokens
        self._lock = threading.Lock()  # one GPU generate at a time

    def warmup(self) -> None:
        """Load base model + adapter now, so the first request is not slow."""
        from app.core_model.training import merge_adapter

        merge_adapter._load()

    def generate(self, prompt: str) -> str:
        from app.core_model.training.merge_adapter import generate

        with self._lock:
            return generate(prompt, max_new_tokens=self.max_new_tokens)