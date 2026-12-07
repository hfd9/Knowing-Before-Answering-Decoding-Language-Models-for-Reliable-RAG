#!/usr/bin/env python3
"""Compare selected accessible train/val and exposed materials; never open test."""
import argparse
import base64
import gzip
import hashlib
import json
import re
import unicodedata
import zipfile
from pathlib import Path

POOL_HASH = 'd31e3e5e6160b1af964b9faf24271260d160c34517b056adf66a5f843e325a2b'
FILES = [
    'runs/qwen2.5-3b-controlled-evidence-pilot-v1/materials/inputs.json',
    'runs/qwen2.5-3b-probe-support-expression-v1/materials/inputs.json',
    'runs/qwen2.5-3b-semantic-transfer-materials-v4-r2/materials/inputs.json',
    'docs/review/2026-11-11-new-controlled-exploration-v1/materials.json',
]


def norm(s):
    return ' '.join(unicodedata.normalize('NFKC', s).casefold().split())


def extract(rows):
    questions, docs, ids = set(), set(), set()
    for row in rows:
        q = row.get('question')
        if isinstance(q, str) and norm(q):
            questions.add(norm(q))
        for doc in row.get('docs', []):
            if isinstance(doc, str) and norm(doc):
                docs.add(norm(doc))
        for key in ('article_id', 'paper_id', 'arxiv_id'):
            if isinstance(row.get(key), str):
                ids.add(row[key].casefold())
    return questions, docs, ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pool-base64', required=True, type=Path)
    args = ap.parse_args()
    raw = gzip.decompress(base64.b64decode(args.pool_base64.read_bytes()))
    if hashlib.sha256(raw).hexdigest() != POOL_HASH:
        raise ValueError('pool hash')
    pool = json.loads(raw)
    candidate = [q for q in pool['questions'] if q['dataset'] == 'qasper']
    if len(candidate) != 60 or len({q['question_id'] for q in candidate}) != 60:
        raise ValueError('candidate IDs')
    corpora = {}
    with zipfile.ZipFile('dataset/instances.zip') as z:
        for part in ('train', 'val'):
            with z.open(f'instances_{part}.jsonl') as h:
                corpora['archive_'+part] = [json.loads(x) for x in h if x.strip()]
    for path in FILES:
        p = Path(path)
        if p.exists():
            data = json.loads(p.read_bytes())
            corpora[path] = data['rows'] if isinstance(data, dict) else data
        else:
            corpora[path] = None
    out = {}
    for name, rows in corpora.items():
        if rows is None:
            out[name] = {'status': 'missing'}
            continue
        old_q, old_d, old_ids = extract(rows)
        hits_q = hits_d = hits_id = 0
        for q in candidate:
            doc = pool['documents'][q['document']]
            paper = q['document'].split('/', 1)[1].casefold()
            hits_q += norm(q['question']) in old_q
            hits_d += any(norm(s) in old_d for s in doc.values() if norm(s))
            hits_id += paper in old_ids
        out[name] = {'status': 'checked', 'rows': len(rows),
                     'old_distinct_questions':len(old_q), 'old_distinct_texts':len(old_d),
                     'structured_article_ids':len(old_ids),
                     'candidate_questions_with_exact_question':hits_q,
                     'candidate_questions_with_exact_paragraph':hits_d,
                     'candidate_questions_with_structured_article_id':hits_id}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
