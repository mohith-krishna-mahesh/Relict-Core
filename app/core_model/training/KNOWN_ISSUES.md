\# Known Issues - Core Model (Task 1: Objective Resolution)



Written 2026-12-23. Owner: Member 1 (Core Model / ML).



## 0. Model requirement and dev fallback

- Real runs require the fine-tuned adapter (`Qwen/Qwen3-4B-Instruct-2507` plus the QLoRA adapter from Hugging Face) and an NVIDIA GPU with CUDA. Install with `pip install -e ".[gpu]"`.
- `relict-core bootstrap` checks the GPU stack, downloads about 8 GB into the Hugging Face cache, and sets `RELICT_USE_ADAPTER_MODEL=true`.
- `relict-core bootstrap --skip-model` (or `RELICT_SKIP_MODEL_DOWNLOAD=1`) is for dev/CI only. With no model client configured, objective resolution uses a regex heuristic. It does not represent model behaviour and must not be used for real runs.
- The model is adapter-only. No merged checkpoint exists.
- A fresh-machine download from the Hugging Face Hub has not been tested end to end.
\## 1. Over-refusal on short, plain, clear objectives



The fine-tuned adapter (final/root, epoch 3) returns CLARIFICATION\_REQUIRED

(all other fields null) for some objectives that have an explicit direction

and target but no gene, number, or stated purpose.



\- Safe direction: the model refuses rather than guesses. 0 guess errors

&#x20; (CR answered as CLEAR) on 24 eval CR examples and 4 probe controls.

&#x20; Sample sizes are small; do not claim "never guesses".

\- Deterministic: greedy decoding, identical output on repeated runs.

\- Discovered via eval idx 8: "Increase genetic diversity at the MHC class II

&#x20; locus in the captive black rhino population." Expected CLEAR, got CR.

\- The baseline (prompted base model) passed idx 8, so this is a regression

&#x20; from fine-tuning, not a hard prompt.



\## 2. Probe results (probe\_rhino.py, 22 prompts, expected labels authored by Member 1)



| Group | What it tests | Result |

|---|---|---|

| A\_exact | exact failing prompt x3 | 0/3 |

| B\_rhino\_mhc | rhino + MHC paraphrases | 2/5 |

| C\_mhc\_other | same wording, other species | 0/4 |

| D\_rhino\_nomhc | rhino without MHC | 1/3 |

| E\_div\_nomhc | genetic diversity without MHC | 1/3 |

| F\_cr\_control | genuinely ambiguous prompts | 4/4 |



Pattern: prompts with a number ("by 15%"), a named gene (HFE), or a purpose

clause ("to strengthen immune resilience") tend to pass. Short

"Increase X in Y population" prompts tend to fail.



Not rhino-specific, not MHC-specific.



\## 3. Likely cause (hypothesis, not proven)



CLEAR training rows are long, engineered, gene-specific sentences. Short

direction+target prompts appear in training almost only as CR

(fully\_vague / direction\_ambiguous). Train rows starting with

"increase-verb + genetic diversity": 2, both CR.



\## 4. Caveats



\- Probe CLEAR labels are Member 1's judgment. Convention is unconfirmed:

&#x20; is "Increase heat tolerance in the captive black rhino population" CLEAR

&#x20; or CR for Relict? Open question for the team lead.

\- eval\_set.jsonl scored 47/48 but does not cover this style. evaluate.py

&#x20; compares ambiguity\_status only, so 47/48 is "ambiguity-gate accuracy",

&#x20; not field quality.

\- check\_overlap.py: val/test vs train has 0 exact and 0 skeleton overlap.

&#x20; Fuzzy (>= 0.85) hits are mostly direction\_ambiguous template scaffolding.

&#x20; Leakage is not the cause. Skeleton regex may be weak, so read this as

&#x20; "no exact leakage" only.

\- Label defect (separate): 95 fully\_vague rows labeled CLEAR in

&#x20; conservation, synthetic-biology, precision-medicine. Do NOT relabel these

&#x20; alone: it adds CR pressure to a model that already over-refuses.



\## 5. Planned fix (deferred)



Only if the lead confirms short objectives should be CLEAR:



1\. Add \~300-400 short CLEAR rows across all 6 domains, from deterministic

&#x20;  templates (never LLM-generated), paired with short CR counterparts.

2\. Apply the 95-row relabel in the same retrain, not before.

3\. Rebuild merged file and splits, retrain once, then evaluate.



Acceptance: probe groups A-E mostly CLEAR, F stays 4/4, evaluate.py >= 47/48.

Do not accept a model that fixes A-E by guessing on F.



\## 6. Tools



\- app/core\_model/training/probe\_rhino.py

\- app/core\_model/training/datasets/generators/check\_overlap.py

\- app/core\_model/training/datasets/generators/inspect\_cluster.py

