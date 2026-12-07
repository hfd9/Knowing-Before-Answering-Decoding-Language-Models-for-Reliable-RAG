#!/usr/bin/env python3
"""Offline replay of predeclared QASPER selection; no model or network."""
import argparse
import base64
import gzip
import hashlib
import json
import math
from pathlib import Path

EXPECTED = {
    "per_question": "0125cfcbf4d8838198bec8c366c5a8459b6af0dec0b63665e6132d43c9c374a6",
    "observations": "673a0a5af2f04065aec2d7cb31cea71d6a3bd6cf4660a52de1e85b4fd2fd7ebb",
    "decisions": "82199ef4e044be3d89f3d7e3960eafcfd432d0c77426a444034ef51db8733f4f",
}
POOL_HASH = "d31e3e5e6160b1af964b9faf24271260d160c34517b056adf66a5f843e325a2b"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load_rows(path, expected):
    raw = path.read_bytes()
    check(digest(raw) == expected, f"hash mismatch: {path}")
    records = [json.loads(line) for line in raw.splitlines() if line]
    records = [row for row in records if row["dataset"] == "qasper"]
    result = {row["question_id"]: row for row in records}
    check(len(result) == len(records) == 60, f"duplicate or missing IDs: {path}")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool-base64", type=Path, required=True)
    ap.add_argument("--per-question", type=Path, required=True)
    ap.add_argument("--observations", type=Path, required=True)
    ap.add_argument("--decisions", type=Path, required=True)
    args = ap.parse_args()
    raw_pool = gzip.decompress(base64.b64decode(args.pool_base64.read_bytes()))
    check(digest(raw_pool) == POOL_HASH, "pool hash mismatch")
    pool = json.loads(raw_pool)
    questions = [q for q in pool["questions"] if q["dataset"] == "qasper"]
    questions_by_id = {q["question_id"]: q for q in questions}
    check(len(questions_by_id) == len(questions) == 60, "invalid pool IDs")
    per = load_rows(args.per_question, EXPECTED["per_question"])
    obs = load_rows(args.observations, EXPECTED["observations"])
    dec = load_rows(args.decisions, EXPECTED["decisions"])
    check(set(questions_by_id) == set(per) == set(obs) == set(dec), "IDs differ")
    scored = []
    for qid in sorted(obs):
        q, p, o, d = questions_by_id[qid], per[qid], obs[qid], dec[qid]
        doc = pool["documents"][q["document"]]
        ids = o["candidate_ids"]
        check(len(ids) == len(set(ids)) == 10 and all(str(i) in doc for i in ids), qid + ": candidates")
        groups = o["gold_sets"]
        check(bool(groups) and all(g and all(str(i) in doc for i in g) for g in groups), qid + ": gold")
        scores = d["reranker_logits"]["bge"]
        check(len(scores) == 10 and all(math.isfinite(x) for x in scores), qid + ": logits")
        positions = sorted(range(10), key=lambda i: (-scores[i], i))[:5]
        bge = [ids[i] for i in sorted(positions)]
        first = ids[:5]
        check(o["selected_ids"]["first5"] == first and o["selected_ids"]["bge"] == bge, qid + ": ordering")
        check(p["dense"]["ids"] == first and p["jev"]["ids"] == o["selected_ids"]["jev"], qid + ": selections")
        check(len(bge) == len(set(bge)) == 5, qid + ": BGE selection")
        complete = lambda selection: any(set(g) <= set(selection) for g in groups)
        a, b = complete(first), complete(bge)
        check(int(a) == p["dense"]["complete"], qid + ": gold mismatch")
        scored.append((sum(scores[:5]) / 5, qid, a, b))
    gain = sum(not a and b for _, _, a, b in scored)
    loss = sum(a and not b for _, _, a, b in scored)
    base = sum(a for _, _, a, _ in scored)
    output = {"n": len(scored), "papers": len({q["document"] for q in questions}),
              "base_complete": base, "always_gain": gain, "always_loss": loss,
              "always_complete": base + gain - loss, "budgets": {}}
    for k in (10, 20, 30):
        selected = sorted(scored)[:k]
        g = sum(not a and b for _, _, a, b in selected)
        l = sum(a and not b for _, _, a, b in selected)
        output["budgets"][str(k)] = {"gain": g, "loss": l, "net": g - l,
            "complete_after": base + g - l, "random_gain_expected": gain * k / 60,
            "random_loss_expected": loss * k / 60, "random_net_expected": (gain-loss)*k/60}
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
