"""check_overlap.py - val/test leakage vs train, per category.

Measures exact, skeleton, and fuzzy (SequenceMatcher >= 0.85) overlap.
Run from repo root:
    python -m app.core_model.training.datasets.generators.check_overlap
ASCII-only output (Windows cp1252 safe).
"""
import json
import re
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

ACTIVE = Path("app/core_model/training/datasets/active")
TRAIN = ACTIVE / "sft_task1_train.jsonl"
VAL = ACTIVE / "sft_task1_val_clean.jsonl"
TEST = ACTIVE / "sft_task1_test.jsonl"
FUZZY = 0.85


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def get_text(rec):
    for k in ("objective", "input", "prompt", "objective_text", "text"):
        v = rec.get(k)
        if isinstance(v, str) and v.strip():
            return v
    msgs = rec.get("messages")
    if isinstance(msgs, list):
        for m in msgs:
            if m.get("role") == "user" and isinstance(m.get("content"), str):
                return m["content"]
    return None


def get_cat(rec):
    for k in ("category", "type", "kind", "bucket"):
        if isinstance(rec.get(k), str):
            return rec[k]
    return "unknown"


def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip()


def skeleton(s):
    s = norm(s)
    s = re.sub(r"\d+(\.\d+)?", "#", s)
    s = re.sub(r"\b[a-z]+ [a-z]+(?= \()", "SPECIES", s)
    return s


def check(name, rows, train_rows):
    train_texts = [get_text(r) for r in train_rows]
    train_exact = {norm(t) for t in train_texts if t}
    train_skel = {skeleton(t) for t in train_texts if t}
    train_by_cat = defaultdict(list)
    for r, t in zip(train_rows, train_texts):
        if t:
            train_by_cat[get_cat(r)].append(norm(t))

    stats = defaultdict(lambda: [0, 0, 0, 0])  # n, exact, skel, fuzzy
    for r in rows:
        t = get_text(r)
        if not t:
            print("OBJECTIVE TEXT NOT FOUND. Keys:", list(r.keys()))
            return
        c = get_cat(r)
        s = stats[c]
        s[0] += 1
        n = norm(t)
        if n in train_exact:
            s[1] += 1
        if skeleton(t) in train_skel:
            s[2] += 1
        pool = train_by_cat.get(c, [])
        if any(SequenceMatcher(None, n, x).ratio() >= FUZZY for x in pool):
            s[3] += 1

    print("\n== %s vs train ==" % name)
    print("%-22s %5s %7s %7s %7s" % ("category", "n", "exact", "skel", "fuzzy"))
    tot = [0, 0, 0, 0]
    for c in sorted(stats):
        s = stats[c]
        print("%-22s %5d %7d %7d %7d" % (c, *s))
        for i in range(4):
            tot[i] += s[i]
    print("%-22s %5d %7d %7d %7d" % ("TOTAL", *tot))


def main():
    train, val, test = load(TRAIN), load(VAL), load(TEST)
    print("train=%d val=%d test=%d" % (len(train), len(val), len(test)))
    check("VAL", val, train)
    check("TEST", test, train)
    print("\nNote: fuzzy false-positives on direction_ambiguous scaffolding.")
    print("Trust skel vs fuzzy gap, not fuzzy alone.")


if __name__ == "__main__":
    main()