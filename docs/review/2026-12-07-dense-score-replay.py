#!/usr/bin/env python3
"""CPU-only, predeclared routing comparison on already exposed saved results."""
import argparse
import base64
import gzip
import hashlib
import json
import math
from pathlib import Path

EXPECTED = {
    'pool': 'd31e3e5e6160b1af964b9faf24271260d160c34517b056adf66a5f843e325a2b',
    'dense': '10000e334694b57013ea1cbfc1a67f904a5b853681078adb8e40549c8db5dbcf',
    'observations': '673a0a5af2f04065aec2d7cb31cea71d6a3bd6cf4660a52de1e85b4fd2fd7ebb',
    'decisions': '82199ef4e044be3d89f3d7e3960eafcfd432d0c77426a444034ef51db8733f4f',
    'per_question': '0125cfcbf4d8838198bec8c366c5a8459b6af0dec0b63665e6132d43c9c374a6',
}


def require(v, message):
    if not v:
        raise ValueError(message)


def read(path, key):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == EXPECTED[key], key + ': hash')
    return data


def rows(data, filter_dataset):
    all_rows = [json.loads(line) for line in data.splitlines() if line]
    if filter_dataset:
        all_rows = [r for r in all_rows if r['dataset'] == 'qasper']
    keyed = {r['question_id']: r for r in all_rows}
    require(len(keyed) == len(all_rows) == 60, 'duplicate or missing IDs')
    return keyed


def outcome(ids, records):
    vals = [records[i]['delta'] for i in ids]
    g, l = vals.count(1), vals.count(-1)
    return {'n': len(vals), 'gain': g, 'loss': l, 'net': g-l}


def main():
    ap = argparse.ArgumentParser()
    for name in ['pool-base64', 'dense', 'observations', 'decisions', 'per-question']:
        ap.add_argument('--'+name, required=True, type=Path)
    a = ap.parse_args()
    raw_pool = gzip.decompress(base64.b64decode(a.pool_base64.read_bytes()))
    require(hashlib.sha256(raw_pool).hexdigest() == EXPECTED['pool'], 'pool: hash')
    pool = json.loads(raw_pool)
    questions = [q for q in pool['questions'] if q['dataset'] == 'qasper']
    qs = {q['question_id']: q for q in questions}
    require(len(qs) == len(questions) == 60, 'pool IDs')
    d = rows(read(a.dense, 'dense'), False)
    o = rows(read(a.observations, 'observations'), True)
    p = rows(read(a.per_question, 'per_question'), True)
    b = rows(read(a.decisions, 'decisions'), True)
    require(set(qs) == set(d) == set(o) == set(p) == set(b), 'ID sets')
    records = {}
    for qid in sorted(qs):
        q, old, obs, extra = qs[qid], d[qid], o[qid], b[qid]
        doc = pool['documents'][q['document']]
        ctx, ids = old['context'], obs['candidate_ids']
        require(len(ctx) == len(ids) == len(set(ids)) == 10, qid + ': candidates')
        require(old['question'] == q['question'] and old['paper_id'] == q['document'].split('/', 1)[1], qid + ': identity')
        require([v['idx'] for v in ctx] == ids, qid + ': rank')
        require(all(str(c['idx']) in doc and doc[str(c['idx'])] == c['text'] for c in ctx), qid + ': text')
        scores = [c['score'] for c in ctx]
        require(all(math.isfinite(s) for s in scores) and all(x >= y for x, y in zip(scores,scores[1:])), qid + ': scores')
        logit = extra['reranker_logits']['bge']
        require(len(logit) == 10 and all(math.isfinite(s) for s in logit), qid + ': logits')
        positions = sorted(range(10), key=lambda i: (-logit[i], i))[:5]
        selected = [ids[i] for i in sorted(positions)]
        require(obs['selected_ids']['first5'] == ids[:5] and obs['selected_ids']['bge'] == selected, qid + ': selections')
        require(p[qid]['dense']['ids'] == ids[:5], qid + ': first5')
        groups = obs['gold_sets']
        require(groups and all(g and all(str(i) in doc for i in g) for g in groups), qid + ': gold')
        complete = lambda x: any(set(g) <= set(x) for g in groups)
        first, rerank = complete(ids[:5]), complete(selected)
        require(int(first) == p[qid]['dense']['complete'], qid + ': complete')
        records[qid] = {'dense':sum(scores[:5])/5, 'bge':sum(logit[:5])/5,
                         'first':int(first), 'delta':int(rerank)-int(first)}
    base = sum(x['first'] for x in records.values())
    total = outcome(records, records)
    result = {'n':60, 'base_complete':base, 'all':total, 'budgets':{}}
    for k in (10, 20, 30):
        dense = set(sorted(records, key=lambda i: (records[i]['dense'], i))[:k])
        bge = set(sorted(records, key=lambda i: (records[i]['bge'], i))[:k])
        ds, bs = outcome(dense, records), outcome(bge, records)
        result['budgets'][str(k)] = {'dense':ds, 'bge':bs,
            'shared':outcome(dense & bge, records), 'dense_only':outcome(dense-bge, records),
            'bge_only':outcome(bge-dense, records),
            'random_expected':{'gain':total['gain']*k/60,'loss':total['loss']*k/60,'net':total['net']*k/60}}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
