"""inspect_cluster.py - what does the train set say about the MHC / diversity cluster?
Run from repo root:
    python -m app.core_model.training.datasets.generators.inspect_cluster
"""
import json
import re
from collections import Counter
from pathlib import Path

TRAIN = Path("app/core_model/training/datasets/active/sft_task1_train.jsonl")


def load():
    with open(TRAIN, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def status(r):
    return r["expected_output"]["ambiguity_status"]


def report(label, rows):
    c = Counter((r["category"], status(r)) for r in rows)
    print("\n== %s: %d rows ==" % (label, len(rows)))
    for k in sorted(c):
        print("  %-24s %-24s %d" % (k[0], k[1], c[k]))


def main():
    rows = load()
    mhc = [r for r in rows if re.search(r"\bMHC\b", r["objective"])]
    report("contains MHC", mhc)

    div_loc = [r for r in rows
               if re.search(r"diversity", r["objective"], re.I)
               and re.search(r"\bloci\b|\blocus\b", r["objective"], re.I)]
    report("diversity + locus/loci", div_loc)

    inc_div = [r for r in rows
               if re.match(r"\s*(Increase|Boost|Enhance|Improve)\b.*genetic diversity",
                           r["objective"], re.I)]
    report("starts with increase-verb + genetic diversity", inc_div)

    print("\n== MHC rows labeled CR (objective text) ==")
    for r in mhc:
        if status(r) == "CLARIFICATION_REQUIRED":
            print("[%s] %s" % (r["category"], r["objective"]))

    print("\n== MHC rows labeled CLEAR (objective text, first 15) ==")
    n = 0
    for r in mhc:
        if status(r) == "CLEAR" and n < 15:
            print("[%s] %s" % (r["category"], r["objective"]))
            n += 1


if __name__ == "__main__":
    main()