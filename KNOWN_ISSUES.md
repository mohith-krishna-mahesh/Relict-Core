# Known Issues (Relict-Core)

This document records the current known issues and limitations at the freeze point of Member 1 (Core Model / ML) work.

For detailed model-level diagnostics and probe data, see [app/core_model/training/KNOWN_ISSUES.md](app/core_model/training/KNOWN_ISSUES.md).

---

## Model & Objective Resolution

- **Over-refusal on short objectives (`OBSERVED` / `UNCONFIRMED` cause)**
  - **OBSERVED:** Short, plain direction+target objectives without a named gene, number, or purpose clause return `CLARIFICATION_REQUIRED` (e.g., *"Increase heat tolerance in the captive black rhino population."*). Tested in `app/core_model/training/probe_rhino.py` (22 prompts across groups A-E; genuinely ambiguous control group F stayed 4/4 `CLARIFICATION_REQUIRED`).
  - **UNCONFIRMED (hypothesis):** `CLEAR` training rows are long gene-specific sentences, whereas short direction+target prompts appear in training almost exclusively as `CLARIFICATION_REQUIRED`.
  - **Status:** Retrain plan is deferred, pending the team lead's written `CLEAR`-vs-`CLARIFICATION_REQUIRED` decision.

- **Evaluation metric scope (`OBSERVED`)**
  - `app/core_model/training/evaluate.py` compares `ambiguity_status` only (`47/48` on the hand-authored eval set vs. `45/48` baseline). This measures ambiguity-gate accuracy, not field-level extraction quality.

- **Descriptive `retrieval_targets` (`OBSERVED` / `UNCONFIRMED` downstream effect)**
  - **OBSERVED:** The model emits descriptive phrases in `retrieval_targets` (e.g., *"MHC class II locus in Diceros bicornis"*) rather than canonical gene symbols/IDs.
  - **UNCONFIRMED:** Whether downstream retrieval failures are directly caused by phrase-style `retrieval_targets`.

- **`ambiguity_status` casing inconsistency (`OBSERVED` / `UNCONFIRMED` expected casing)**
  - **OBSERVED:** `ambiguity_status` casing differs between stored rows (`'clear'` in `b700b96f` vs. `'CLARIFICATION_REQUIRED'` in `7644ff6f`).
  - **UNCONFIRMED:** `app/openapi/api.contract.json` does not specify `ambiguity_status` casing, so the expected canonical casing is unconfirmed.

---

## Pipeline & Integration

- **Missing `scope` in `POST /v1/runs` (`OBSERVED` / `UNCONFIRMED` effect)**
  - **OBSERVED:** Core logs `"POST /v1/runs: contract has no scope field; using default scope=de-extinction"`.
  - **UNCONFIRMED:** Whether this causes Conservation projects to receive the wrong retrieval sources.

- **Rhino MHC run retrieval failure (`OBSERVED` / `UNCONFIRMED` cause)**
  - **OBSERVED:** The Rhino MHC run fails at the Knowledge Retrieval stage with `INSUFFICIENT_EVIDENCE`.
  - **UNCONFIRMED:** Root cause is unconfirmed; candidate causes include phrase-style `retrieval_targets`, wrong `scope` (`de-extinction` instead of `conservation`), or sparse upstream data.

- **Validator called without objective or evidence (`VERIFIED` in code)**
  - **VERIFIED:** In `app/run_manager/orchestrator.py` (line 494), `self._validator.validate(selected_strategy, run_config)` is called without `objective`, `project`, or `evidence`, so objective-based validation checks never run in production.

- **Post-plan partial analysis (`OBSERVED`, by design)**
  - Post-plan analysis returns `PARTIAL_ANALYSIS` when optional external tools (e.g., guide/risk tools) are unavailable; the run still completes by design.

- **Repeated `GET /health 404 Not Found` in Core logs (`OBSERVED` / `UNCONFIRMED` cause)**
  - **OBSERVED:** Core logs show repeated `GET /health 404 Not Found` requests.
  - **UNCONFIRMED:** Cause is unconfirmed (probably harmless).

---

## Setup & Environment

- **CUDA GPU requirement (`OBSERVED` / `REPORTED`)**
  - **OBSERVED:** Running the fine-tuned QLoRA adapter requires an NVIDIA GPU with CUDA (`pip install -e ".[gpu]"`).
  - **REPORTED:** `relict-core bootstrap --skip-model` (or `RELICT_SKIP_MODEL_DOWNLOAD=1`) is for development and CI only; without the model, objective resolution falls back to a regex heuristic that is not suitable for real runs.

---

## Final Run Result

- **OBSERVED:** The last run stored in Core's DB (`7644ff6f`, 27 Dec, species *Gorilla gorilla*, objective `'increase fertility rate'`) was correctly refused as `CLARIFICATION_REQUIRED` at `objective_resolution`. The last successful end-to-end run in the DB is `b700b96f` (24 Dec, mammoth objective, `candidate_genes ['UCP1']`): it reached `post_plan` with `PARTIAL_ANALYSIS` and 1 strategy. A mammoth run through Shell on 27 Dec was not recorded in Core's DB; cause **UNCONFIRMED**.
