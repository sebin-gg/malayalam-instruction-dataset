#!/usr/bin/env python3
"""Before/after evaluation for the Malayalam instruction dataset.

Compares two instruction/response JSONL files row-by-row and dataset-wide.
Every metric here is deterministic: given the same files it returns the same
numbers, so anyone can re-run it and check the results in results.json.

Usage:
    python3 evaluate.py data/original_seed.jsonl data/improved_adapted.jsonl \
        --out results.json
"""
import argparse
import json
import re
import unicodedata
from collections import Counter

MALAYALAM = re.compile(r"[\u0D00-\u0D7F]")
LATIN = re.compile(r"[A-Za-z]")
# Sentence-final punctuation used in Malayalam and English.
END_PUNCT = re.compile(r"[.!?\u0964]$")


def load(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            prompt = r.get("instruction") or r.get("prompt") or ""
            completion = r.get("response") or r.get("completion") or ""
            rows.append({
                "prompt": prompt.strip(),
                "completion": completion.strip(),
                "category": r.get("category", ""),
            })
    return rows


def norm(text):
    text = unicodedata.normalize("NFC", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def script_share(text):
    """Share of letters that are Malayalam script, 0.0 to 1.0."""
    mal = len(MALAYALAM.findall(text))
    lat = len(LATIN.findall(text))
    if mal + lat == 0:
        return 0.0
    return mal / (mal + lat)


def language_target(prompt):
    """What language the answer should be in, from what the prompt asks.

    'english' when the user asked for an English output, 'malayalam' when the
    answer should be Malayalam (including prompts that ask for a translation
    into Malayalam), None when the prompt does not fix a language.
    """
    p = prompt.lower()
    if "ഇംഗ്ലീഷിലേക്ക്" in prompt or "ഇംഗ്ലീഷിൽ" in prompt:
        return "english"
    if "translate to malayalam" in p or "മലയാളത്തിലേക്ക്" in prompt:
        return "malayalam"
    if "translate" in p or "മാറ്റുക" in prompt or "മാറ്റിയെഴുതുക" in prompt:
        return None
    return "malayalam"


def routing_ok(row):
    target = language_target(row["prompt"])
    if target is None:
        return None
    share = script_share(row["completion"])
    if target == "english":
        return share < 0.35
    return share > 0.65


def words(text):
    return len([w for w in re.split(r"\s+", text) if w])


def evaluate(rows):
    n = len(rows)
    if n == 0:
        raise SystemExit("no rows")
    prompts = [norm(r["prompt"]) for r in rows]
    dupes = n - len(set(prompts))

    script = [script_share(r["completion"]) for r in rows]
    lengths = [words(r["completion"]) for r in rows]
    ends_clean = [bool(END_PUNCT.search(r["completion"])) for r in rows]
    routed = [routing_ok(r) for r in rows]
    routed = [x for x in routed if x is not None]

    # Lexical diversity: distinct word types / total words across the dataset.
    tokens = []
    for r in rows:
        tokens.extend(re.findall(r"[\u0D00-\u0D7F]+", r["completion"]))
    diversity = len(set(tokens)) / len(tokens) if tokens else 0.0

    cats = Counter(r["category"] for r in rows if r["category"])

    return {
        "rows": n,
        "duplicate_prompt_rate": round(dupes / n, 3),
        "malayalam_script_share": round(sum(script) / n, 3),
        "responses_25_words_or_more": round(sum(1 for x in lengths if x >= 25) / n, 3),
        "mean_response_words": round(sum(lengths) / n, 1),
        "responses_ending_with_punctuation": round(sum(ends_clean) / n, 3),
        "language_routing_accuracy": round(sum(routed) / len(routed), 3) if routed else None,
        "language_routing_rows": len(routed),
        "type_token_ratio": round(diversity, 3),
        "categories": dict(sorted(cats.items())),
    }


COMPOSITE_WEIGHTS = {
    # Weights are a judgement call, stated in the README so they can be checked.
    "language_routing_accuracy": 0.30,
    "malayalam_script_share": 0.20,
    "responses_25_words_or_more": 0.20,
    "responses_ending_with_punctuation": 0.10,
    "type_token_ratio": 0.10,
    "no_duplicate_prompts": 0.10,
}


def composite(m):
    parts = {
        "language_routing_accuracy": m["language_routing_accuracy"] or 0.0,
        "malayalam_script_share": m["malayalam_script_share"],
        "responses_25_words_or_more": m["responses_25_words_or_more"],
        "responses_ending_with_punctuation": m["responses_ending_with_punctuation"],
        "type_token_ratio": min(m["type_token_ratio"], 1.0),
        "no_duplicate_prompts": 1.0 - m["duplicate_prompt_rate"],
    }
    return round(sum(parts[k] * w for k, w in COMPOSITE_WEIGHTS.items()), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--out", default="results.json")
    args = ap.parse_args()

    before = load(args.before)
    after = load(args.after)
    mb, ma = evaluate(before), evaluate(after)

    result = {
        "before": mb,
        "after": ma,
        "composite_score": {
            "before": composite(mb),
            "after": composite(ma),
            "weights": COMPOSITE_WEIGHTS,
        },
    }
    result["composite_score"]["change"] = round(
        result["composite_score"]["after"] - result["composite_score"]["before"], 3
    )

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)

    keys = [
        "rows",
        "duplicate_prompt_rate",
        "malayalam_script_share",
        "responses_25_words_or_more",
        "mean_response_words",
        "responses_ending_with_punctuation",
        "language_routing_accuracy",
        "type_token_ratio",
    ]
    print(f"{'metric':38} {'before':>8} {'after':>8}")
    for k in keys:
        print(f"{k:38} {str(mb[k]):>8} {str(ma[k]):>8}")
    print(f"{'composite_score':38} {result['composite_score']['before']:>8} "
          f"{result['composite_score']['after']:>8}")
    print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
