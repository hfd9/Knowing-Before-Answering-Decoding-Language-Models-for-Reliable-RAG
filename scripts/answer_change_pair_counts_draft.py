"""Synthetic-only accounting for explicitly annotated rule pairs."""
from collections import Counter


LABELS = {'yes', 'no', 'review_unknown', 'not_available'}
CATEGORIES = {'both_success', 'observed_failure', 'review_unknown', 'incomplete'}


def summarize_pairs(rows):
    """Count mutually exclusive pair states and separately expose observed failures.

    Each row is one planned rule and route, with one same-answer and one
    different-answer task. The input labels must be supplied by a reviewer;
    unavailable is a missing outcome, not a failed or unknown judgment.
    """
    counts, seen, observed_no = Counter(), set(), 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('pair must be an object')
        identity = row.get('id')
        same, different = row.get('same'), row.get('different')
        if not isinstance(identity, str) or not identity.strip() or identity in seen:
            raise ValueError('invalid or duplicate planned pair')
        if same not in LABELS or different not in LABELS:
            raise ValueError('invalid pair label')
        seen.add(identity)
        values = (same, different)
        observed_no += 'no' in values
        if 'not_available' in values:
            category = 'incomplete'
        elif 'no' in values:
            category = 'observed_failure'
        elif 'review_unknown' in values:
            category = 'review_unknown'
        else:
            category = 'both_success'
        counts[category] += 1
    return {'planned_pairs': len(seen),
            'categories': {key: counts[key] for key in sorted(CATEGORIES)},
            'pairs_with_observed_failure_including_incomplete': observed_no}
