"""Synthetic-only structural check of a proposed full-material first-turn plan."""
import hashlib
import json
from collections import defaultdict


CASES = {'same', 'different'}
CONDITIONS = {'missing', 'old', 'new'}
ROUTES = {'direct', 'by_version', 'structured'}


def validate(plan):
    """Check coverage and equal public inputs; does not certify fairness or secrecy.

    Each item is one planned call. Caller must independently ensure source rights,
    semantic equivalence, no reference leakage, appropriate review and budget.
    """
    if not isinstance(plan, list) or not plan:
        raise ValueError('empty plan')
    ids, cells, common = set(), set(), defaultdict(set)
    for row in plan:
        if not isinstance(row, dict):
            raise ValueError('invalid plan item')
        identity, rule, case, condition, route, public = (row.get(k) for k in
            ('id', 'rule', 'case', 'condition', 'route', 'public'))
        if (not isinstance(identity, str) or not identity.strip() or identity in ids or
                not isinstance(rule, str) or not rule.strip() or case not in CASES or
                condition not in CONDITIONS or route not in ROUTES or not isinstance(public, dict)):
            raise ValueError('invalid plan fields')
        ids.add(identity)
        cell = (rule, case, condition, route)
        if cell in cells:
            raise ValueError('duplicate planned cell')
        cells.add(cell)
        encoded = json.dumps(public, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        common[(rule, case, condition)].add(hashlib.sha256(encoded).hexdigest())
    rules = {cell[0] for cell in cells}
    expected = {(r, case, condition, route) for r in rules for case in CASES
                for condition in CONDITIONS for route in ROUTES}
    if cells != expected:
        raise ValueError('missing planned cells')
    if any(len(digests) != 1 for digests in common.values()):
        raise ValueError('routes have different public input')
    return {'rules': len(rules), 'first_turn_calls': len(plan),
            'same_input_groups': len(common)}
