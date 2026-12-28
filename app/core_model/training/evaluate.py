import json
import re
from pathlib import Path

from app.core_model.objective_parser import (
    StructuredObjective,
    _extract_json,
    _load_prompt_template,
)

EVAL_SET_PATH = Path(__file__).parent / "datasets" / "active" / "eval_set.jsonl"
RESULTS_PATH = Path(__file__).parent / "datasets" / "active" / "eval_results.json"

_LIST_FIELDS = (
    "target_phenotypes",
    "biological_processes",
    "relevant_concepts",
    "retrieval_targets",
)


def _tokenize(value: str | list[str] | None) -> set[str]:
    if not value:
        return set()
    text = " ".join(str(item) for item in value) if isinstance(value, list) else str(value)
    return {tok for tok in re.findall(r"[a-z0-9]+", text.lower()) if tok}


def _token_f1(actual: str | list[str] | None, expected: str | list[str] | None) -> float:
    a_tokens = _tokenize(actual)
    e_tokens = _tokenize(expected)
    if not a_tokens and not e_tokens:
        return 1.0
    if not a_tokens or not e_tokens:
        return 0.0
    overlap = len(a_tokens & e_tokens)
    if overlap == 0:
        return 0.0
    precision = overlap / len(a_tokens)
    recall = overlap / len(e_tokens)
    return round(2 * precision * recall / (precision + recall), 4)


def score_prediction(actual: dict, expected: dict) -> dict:
    """Compute ambiguity-gate accuracy and field-level extraction metrics."""
    status_match = actual.get("ambiguity_status") == expected.get("ambiguity_status")

    if expected.get("ambiguity_status") == "CLARIFICATION_REQUIRED":
        non_status_fields = (*_LIST_FIELDS, "desired_change")
        null_count = sum(1 for f in non_status_fields if not actual.get(f))
        return {
            "status_match": status_match,
            "refusal_fields_empty": null_count == len(non_status_fields),
            "field_f1": {},
            "field_f1_mean": None,
        }

    field_f1 = {field: _token_f1(actual.get(field), expected.get(field)) for field in _LIST_FIELDS}
    field_f1["desired_change"] = _token_f1(
        actual.get("desired_change"), expected.get("desired_change")
    )
    mean_f1 = round(sum(field_f1.values()) / len(field_f1), 4)
    return {
        "status_match": status_match,
        "refusal_fields_empty": None,
        "field_f1": field_f1,
        "field_f1_mean": mean_f1,
    }


def load_eval_set() -> list[dict]:
    with open(EVAL_SET_PATH, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _resolve(generate_fn, prompt_template: str, objective_text: str) -> dict:
    prompt = prompt_template.format(objective=objective_text)
    raw_output = generate_fn(prompt)
    parsed = _extract_json(raw_output)
    return StructuredObjective(**parsed).model_dump()


def run_eval() -> None:
    from app.core_model.inference.ollama import generate as baseline_generate
    from app.core_model.training.merge_adapter import generate as finetuned_generate

    eval_set = load_eval_set()
    prompt_template = _load_prompt_template()
    results = []

    for i, example in enumerate(eval_set):
        objective = example["objective"]
        expected = example["expected_output"]
        row = {"index": i, "objective": objective, "expected": expected}

        print(f"[{i}] {objective}")

        try:
            b_actual = _resolve(baseline_generate, prompt_template, objective)
            b_metrics = score_prediction(b_actual, expected)
            b_match = b_metrics["status_match"]
            row["baseline_actual"], row["baseline_match"] = b_actual, b_match
            row["baseline_metrics"] = b_metrics
            print(
                f"    baseline   {b_actual['ambiguity_status']:<22} {'PASS' if b_match else 'FAIL'}"
            )
        except Exception as e:
            row["baseline_error"] = str(e)
            print(f"    baseline   PARSE ERROR: {e}")

        try:
            f_actual = _resolve(finetuned_generate, prompt_template, objective)
            f_metrics = score_prediction(f_actual, expected)
            f_match = f_metrics["status_match"]
            row["finetuned_actual"], row["finetuned_match"] = f_actual, f_match
            row["finetuned_metrics"] = f_metrics
            print(
                f"    finetuned  {f_actual['ambiguity_status']:<22} {'PASS' if f_match else 'FAIL'}"
            )
        except Exception as e:
            row["finetuned_error"] = str(e)
            print(f"    finetuned  PARSE ERROR: {e}")

        print()
        results.append(row)

    total = len(results)
    b_passed = sum(1 for r in results if r.get("baseline_match"))
    f_passed = sum(1 for r in results if r.get("finetuned_match"))
    b_errors = sum(1 for r in results if "baseline_error" in r)
    f_errors = sum(1 for r in results if "finetuned_error" in r)
    b_f1_vals = [
        r["baseline_metrics"]["field_f1_mean"]
        for r in results
        if r.get("baseline_metrics", {}).get("field_f1_mean") is not None
    ]
    f_f1_vals = [
        r["finetuned_metrics"]["field_f1_mean"]
        for r in results
        if r.get("finetuned_metrics", {}).get("field_f1_mean") is not None
    ]
    b_f1 = round(sum(b_f1_vals) / len(b_f1_vals), 4) if b_f1_vals else 0.0
    f_f1 = round(sum(f_f1_vals) / len(f_f1_vals), 4) if f_f1_vals else 0.0

    print(f"\n{'=' * 50}")
    print(f"Total: {total}")
    print(
        f"Baseline  - gate: {b_passed}/{total} | mean field F1 (CLEAR): {b_f1:.4f} | parse errors: {b_errors}"
    )
    print(
        f"Finetuned - gate: {f_passed}/{total} | mean field F1 (CLEAR): {f_f1:.4f} | parse errors: {f_errors}"
    )
    print(f"Delta: {f_passed - b_passed:+d}")

    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\nFull results written to {RESULTS_PATH}")


if __name__ == "__main__":
    run_eval()
