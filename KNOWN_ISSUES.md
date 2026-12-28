# Known Issues (Relict-Core)

This document records the current known issues and limitations at the freeze point of Member 1 (Core Model / ML) work.

For detailed model-level diagnostics and probe data, see [app/core_model/training/KNOWN_ISSUES.md](app/core_model/training/KNOWN_ISSUES.md).

---

## Model & Objective Resolution

- **Over-refusal on short objectives (`OBSERVED` / `UNCONFIRMED` cause)**
  - **OBSERVED:** Short, plain direction+target objectives without a named gene, number, or purpose clause return `CLARIFICATION_REQUIRED` (e.g., *"Increase heat tolerance in the captive black rhino population."*). Tested in `app/core_model/training/probe_rhino.py` (22 prompts across groups A-E; genuinely ambiguous control group F stayed 4/4 `CLARIFICATION_REQUIRED`).
  - **UNCONFIRMED (hypothesis):** `CLEAR` training rows are long gene-specific sentences, whereas short direction+target prompts appear in training almost exclusively as `CLARIFICATION_REQUIRED`.
  - **Status:** Retrain plan is deferred, pending the team lead's written `CLEAR`-vs-`CLARIFICATION_REQUIRED` decision.

- **Descriptive `retrieval_targets` (`OBSERVED` / `UNCONFIRMED` downstream effect)**
  - **OBSERVED:** The model emits descriptive phrases in `retrieval_targets` (e.g., *"MHC class II locus in Diceros bicornis"*) rather than canonical gene symbols/IDs.
  - **Note:** Knowledge Retrieval now derives concise fallback targets from descriptive phrases when no short targets exist (`f12b401`), and UniProt and NCBI eUtils now issue free-text queries for multi-word targets (`d4a1494`), but the model itself still emits phrase-style targets.

---

## Pipeline & Integration

- **Rhino MHC run retrieval failure (`OBSERVED` / `UNCONFIRMED` remaining causes)**
  - **OBSERVED:** The Rhino MHC run previously failed at Knowledge Retrieval with `INSUFFICIENT_EVIDENCE`.
  - **Status:** Phrase-target dropping in `_build_targets()` is fixed (`f12b401`), Genome10K no longer emits records on unrelated HTTP 200 responses (`4150f88`), UniProt/NCBI eUtils support multi-word queries (`d4a1494`), and unambiguous species prefix matching (`"black rhino"` → `Diceros bicornis`) plus explicit `SpeciesResolutionError` messaging are in place (`068c4c0`). An end-to-end live rerun is still needed to rule out sparse upstream data.

- **Post-plan partial analysis (`OBSERVED`, by design)**
  - Post-plan analysis returns `PARTIAL_ANALYSIS` when optional external tools (e.g., guide/risk tools) are unavailable; the run still completes by design.

---

## Setup & Environment

- **CUDA GPU requirement (`OBSERVED` / `REPORTED`)**
  - **OBSERVED:** Running the fine-tuned QLoRA adapter requires an NVIDIA GPU with CUDA (`pip install -e ".[gpu]"`).
  - **REPORTED:** `relict-core bootstrap --skip-model` (or `RELICT_SKIP_MODEL_DOWNLOAD=1`) is for development and CI only; without the model, objective resolution falls back to a regex heuristic that is not suitable for real runs.

---

## Final Run Result

- **OBSERVED:** The last run stored in Core's DB (`7644ff6f`, 27 Dec, species *Gorilla gorilla*, objective `'increase fertility rate'`) was correctly refused as `CLARIFICATION_REQUIRED` at `objective_resolution`. The last successful end-to-end run in the DB is `b700b96f` (24 Dec, mammoth objective, `candidate_genes ['UCP1']`): it reached `post_plan` with `PARTIAL_ANALYSIS` and 1 strategy. A mammoth run through Shell on 27 Dec was not recorded in Core's DB; cause **UNCONFIRMED**.
