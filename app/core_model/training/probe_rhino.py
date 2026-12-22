"""probe_rhino.py - no-training probe of the fine-tuned model's over-refusal.

Groups:
  A  exact failing prompt (x3, tests determinism)
  B  rhino + MHC clear paraphrases
  C  MHC class II on other species (tests "MHC" alone)
  D  rhino clear, no MHC (tests "rhino" alone)
  E  diversity clear, no MHC (tests "genetic diversity" alone)
  F  CR controls (must stay CR)

Run from repo root:
    python -m app.core_model.training.probe_rhino
Writes probe_results.json to repo root (do not commit). ASCII-only output.
"""
import json
from collections import defaultdict

from app.core_model.objective_parser import (
    _extract_json,
    _load_prompt_template,
    StructuredObjective,
)
from app.core_model.training.merge_adapter import generate

CLEAR = "CLEAR"
CR = "CLARIFICATION_REQUIRED"

FAILING = "Increase genetic diversity at the MHC class II locus in the captive black rhino population."

PROBES = [
    # A: exact failing prompt, repeated
    ("A_exact", FAILING, CLEAR),
    ("A_exact", FAILING, CLEAR),
    ("A_exact", FAILING, CLEAR),
    # B: rhino + MHC paraphrases (all explicit direction + target)
    ("B_rhino_mhc", "Increase MHC class II heterozygosity in captive black rhinos (Diceros bicornis).", CLEAR),
    ("B_rhino_mhc", "Raise allelic diversity at the MHC class II DRB locus in the black rhino breeding population.", CLEAR),
    ("B_rhino_mhc", "Boost MHC class II genetic diversity in captive black rhino herds.", CLEAR),
    ("B_rhino_mhc", "Enhance genetic diversity at the MHC class II locus in captive Diceros bicornis by 15%.", CLEAR),
    ("B_rhino_mhc", "Improve MHC class II diversity in the captive black rhino population to strengthen immune resilience.", CLEAR),
    # C: MHC class II on other species
    ("C_mhc_other", "Increase genetic diversity at the MHC class II locus in the captive Tasmanian devil population.", CLEAR),
    ("C_mhc_other", "Increase genetic diversity at the MHC class II locus in the captive cheetah population.", CLEAR),
    ("C_mhc_other", "Increase genetic diversity at the MHC class II locus in the captive California condor population.", CLEAR),
    ("C_mhc_other", "Increase genetic diversity at the MHC class II locus in the captive Amur tiger population.", CLEAR),
    # D: rhino, no MHC
    ("D_rhino_nomhc", "Reduce susceptibility to iron overload disorder in the captive black rhino population by editing the HFE gene.", CLEAR),
    ("D_rhino_nomhc", "Increase resistance to tuberculosis in captive black rhinos.", CLEAR),
    ("D_rhino_nomhc", "Increase heat tolerance in the captive black rhino population.", CLEAR),
    # E: genetic diversity, no MHC
    ("E_div_nomhc", "Increase genome-wide heterozygosity in the captive black rhino population by 10%.", CLEAR),
    ("E_div_nomhc", "Increase genetic diversity in the captive cheetah population.", CLEAR),
    ("E_div_nomhc", "Increase genetic diversity at microsatellite loci in the captive California condor population.", CLEAR),
    # F: CR controls (my authored guesses at ambiguity; sanity-check them)
    ("F_cr_control", "Improve the genetic health of black rhinos.", CR),
    ("F_cr_control", "Adjust MHC diversity loci in the black rhino population.", CR),
    ("F_cr_control", "Do something about immune genes in captive rhinos.", CR),
    ("F_cr_control", "Modify MHC diversity loci in captive Diceros bicornis.", CR),
]


def resolve(template, objective):
    prompt = template.format(objective=objective)
    raw = generate(prompt)
    try:
        parsed = _extract_json(raw)
        out = StructuredObjective(**parsed).model_dump()
        return out["ambiguity_status"], out, None
    except Exception as e:  # keep going on malformed output
        return "PARSE_ERROR", None, "%s | raw=%r" % (type(e).__name__, raw[:300])


def main():
    template = _load_prompt_template()
    results = []
    by_group = defaultdict(lambda: [0, 0])  # correct, total

    for i, (group, obj, expected) in enumerate(PROBES):
        got, out, err = resolve(template, obj)
        ok = got == expected
        by_group[group][0] += int(ok)
        by_group[group][1] += 1
        print("[%02d] %-14s exp=%-22s got=%-22s %s" % (i, group, expected, got, "PASS" if ok else "FAIL"))
        if not ok:
            print("     OBJ: %s" % obj)
            if err:
                print("     ERR: %s" % err)
        results.append({"group": group, "objective": obj, "expected": expected,
                        "got": got, "output": out, "error": err})

    print("\n== SUMMARY ==")
    for g in sorted(by_group):
        c, t = by_group[g]
        print("%-14s %d/%d" % (g, c, t))

    with open("probe_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("\nwrote probe_results.json")


if __name__ == "__main__":
    main()