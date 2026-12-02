"""Synthetic annotation workflow; hashes and validators do not certify review independence."""
import hashlib
import json


FIELDS = {
    'content': {'yes', 'no', 'review_unknown', 'not_assessed'},
    'citation_support': {'yes', 'no', 'review_unknown', 'not_assessed'},
    'invented_date': {'yes', 'no', 'review_unknown', 'not_assessed'},
    'explicit_question': {'yes', 'no', 'review_unknown', 'not_assessed'},
    'response': {'valid', 'invalid', 'unresolved', 'review_unknown', 'not_assessed'},
}
STATES = {'complete', 'truncated', 'empty', 'failed', 'unexpected_stop', 'not_run'}


def _digest(obj):
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(raw).hexdigest()


def seal_reference(plan, references):
    """Link a predetermined plan to references, without touching model outputs."""
    ids = _ids(plan, 'plan')
    if not isinstance(references, dict) or set(references) != ids:
        raise ValueError('references do not match plan')
    if any(not isinstance(value, str) or not value.strip() for value in references.values()):
        raise ValueError('empty reference')
    return {'plan_sha256': _digest(plan), 'references_sha256': _digest(references)}


def _ids(rows, name):
    if not isinstance(rows, list) or not rows:
        raise ValueError(name + ' must be a nonempty list')
    ids = [row.get('id') if isinstance(row, dict) else None for row in rows]
    if any(not isinstance(x, str) or not x.strip() for x in ids) or len(set(ids)) != len(ids):
        raise ValueError('invalid or duplicate ' + name + ' id')
    return set(ids)


def replay(plan, references, seal, attempts, reviews):
    """Check complete accounting and retain both reviews and disagreements.

    The caller must actually seal inputs before exposing output. Hash equality
    alone does not prove time order, identity, expertise, or independence.
    """
    if seal != seal_reference(plan, references):
        raise ValueError('reference seal mismatch')
    ids = _ids(plan, 'plan')
    if _ids(attempts, 'attempt') != ids:
        raise ValueError('attempts do not match plan')
    by_id = {row['id']: row for row in attempts}
    for row in attempts:
        state, output = row.get('status'), row.get('output')
        if state not in STATES or (state == 'not_run' and output is not None):
            raise ValueError('invalid attempt state')
        if state != 'not_run' and not isinstance(output, str):
            raise ValueError('attempt must retain text')
        if state == 'complete' and not output.strip():
            raise ValueError('complete output is empty')
    if not isinstance(reviews, list) or len(reviews) != 2:
        raise ValueError('two separate reviews required')
    reviewer_ids = set()
    judgments = []
    for review in reviews:
        if not isinstance(review, dict):
            raise ValueError('review must be an object')
        reviewer = review.get('reviewer_id')
        if not isinstance(reviewer, str) or not reviewer.strip() or reviewer in reviewer_ids:
            raise ValueError('invalid or duplicate reviewer')
        reviewer_ids.add(reviewer)
        labels = review.get('labels')
        if _ids(labels, 'label') != ids:
            raise ValueError('review labels do not match plan')
        mapping = {}
        for item in labels:
            identity = item['id']
            if set(item) != {'id', 'labels', 'excerpt'}:
                raise ValueError('invalid annotation fields')
            values, excerpt = item['labels'], item['excerpt']
            if not isinstance(values, dict) or set(values) != set(FIELDS):
                raise ValueError('invalid annotation label fields')
            if any(values[k] not in allowed for k, allowed in FIELDS.items()):
                raise ValueError('invalid annotation label')
            if by_id[identity]['status'] == 'complete':
                if not isinstance(excerpt, str) or not excerpt.strip() or excerpt not in by_id[identity]['output']:
                    raise ValueError('excerpt must occur in output')
            elif excerpt is not None or any(v != 'not_assessed' for v in values.values()):
                raise ValueError('incomplete attempt cannot have full-response judgments')
            mapping[identity] = values
        judgments.append(mapping)
    differences = [{'id': identity, 'field': field, 'values': [judgments[0][identity][field], judgments[1][identity][field]]}
                   for identity in sorted(ids) for field in FIELDS
                   if judgments[0][identity][field] != judgments[1][identity][field]]
    return {'plan_count': len(ids), 'reviewer_ids': sorted(reviewer_ids),
            'attempts_sha256': _digest(attempts), 'reviews_sha256': _digest(reviews),
            'disagreements': differences, 'independence_verified': False}
