#!/usr/bin/env python3
"""Read existing audit CSV; produce a retrospective, tie-aware ranking summary."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[3]
source = root / 'docs/review/2026-11-09-probe-existing-cache-audit-v1/corpus.csv'
out = Path(__file__).resolve().parent
rows = list(csv.DictReader(source.open(newline='', encoding='utf-8')))
selected = [r for r in rows if r['dataset'] == 'transfer240' and r['condition'] in ('S', 'I')]
assert len(selected) == 120
assert len({(r['original_id'], r['expression'], r['condition']) for r in selected}) == 120
assert {r['expression'] for r in selected} == {'A', 'B'}
for r in selected:
    assert r['author_reference'] in ('answer', 'refuse', 'unknown')
    assert (r['condition'] == 'S' and r['author_reference'] in ('answer', 'unknown')) or (r['condition'] == 'I' and r['author_reference'] == 'refuse')
    assert 0 <= float(r['p_refuse']) <= 1 and int(r['input_tokens']) > 0

def evaluate(pool, key, direction):
    groups = defaultdict(list)
    for r in pool:
        groups[key(r)].append(r)
    groups_sorted = sorted(groups.items(), reverse=direction == 'descending')
    positives = sum(r['condition'] == 'I' for r in pool)
    negatives = len(pool) - positives
    cross = sum((key(p) > key(n)) + 0.5 * (key(p) == key(n)) if direction == 'descending'
                else (key(p) < key(n)) + 0.5 * (key(p) == key(n))
                for p in pool if p['condition'] == 'I' for n in pool if n['condition'] == 'S')
    by_budget = {}
    for budget in (10, 20, 30):
        remaining, found = budget, 0.0
        for _, group in groups_sorted:
            take = min(remaining, len(group))
            found += take * sum(r['condition'] == 'I' for r in group) / len(group)
            remaining -= take
            if not remaining:
                break
        by_budget[str(budget)] = {'I_found': found, 'I_recall': found / positives,
                                  'S_reviewed': budget - found, 'precision': found / budget}
    return {'auc': cross / (positives * negatives), 'budgets': by_budget}

result = {'source': str(source.relative_to(root)), 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'expressions': {}}
for expression in ('A', 'B'):
    group = [r for r in selected if r['expression'] == expression]
    si = {(r['original_id'], r['condition']): r for r in group}
    assert len(si) == 60 and len({r['original_id'] for r in group}) == 30
    up = sum(float(si[(b, 'I')]['p_refuse']) > float(si[(b, 'S')]['p_refuse']) for b, c in si if c == 'I')
    known = [r for r in group if r['author_reference'] != 'unknown']
    good_bases = {r['original_id'] for r in known if r['condition'] == 'S'}
    matched = [r for r in known if r['original_id'] in good_bases]
    expression_result = {'paired_score_increases_all_30': up, 'unknown_excluded': len(group)-len(known), 'pools': {}}
    for name, pool in [('all_known', known), ('matched_known', matched)]:
        n = len(pool)
        pos = sum(r['condition'] == 'I' for r in pool)
        assert (n, pos) == ((59, 30) if name == 'all_known' else (58, 29))
        measures = {
            'probe_refuse': evaluate(pool, lambda r: float(r['p_refuse']), 'descending'),
            'shorter_input': evaluate(pool, lambda r: int(r['input_tokens']), 'ascending'),
            'longer_input': evaluate(pool, lambda r: int(r['input_tokens']), 'descending'),
            'random': {'auc': 0.5, 'budgets': {str(k): {'I_found': k*pos/n, 'I_recall': k/n,
                      'S_reviewed': k*(n-pos)/n, 'precision': pos/n} for k in (10, 20, 30)}}}
        expression_result['pools'][name] = {'total': n, 'I': pos, 'S': n-pos, 'measures': measures}
    result['expressions'][expression] = expression_result

with (out / 'ranking-inputs.csv').open('w', newline='', encoding='utf-8') as f:
    fields = ['id', 'original_id', 'partition', 'expression', 'condition', 'author_reference', 'input_tokens', 'p_refuse', 'prompt_sha256']
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(sorted(selected, key=lambda r: (r['expression'], r['original_id'], r['condition'])))
(out / 'results.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2))
