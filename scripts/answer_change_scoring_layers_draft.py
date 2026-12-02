"""Aggregate explicit synthetic annotations, never infer semantic labels from text."""
from collections import Counter


GENERATION = {'complete', 'truncated', 'empty', 'failed', 'unexpected_stop', 'not_run'}
PARSE = {'valid', 'invalid', 'not_attempted', 'not_applicable'}
VERSION = {'correct', 'incorrect', 'model_unknown', 'model_conflict', 'review_unknown', 'not_available'}
RESPONSE = {'valid', 'invalid', 'unresolved', 'review_unknown', 'not_produced'}
ROUTES = {'direct', 'by_version', 'structured'}


def summarize(rows):
    """Count supplied labels separately; no labels or missing attempts are invented.

    Each planned row must have a unique id, route, generation, parse, two version
    labels, and response label. This draft assumes exactly two possible versions.
    Semantic judgments are supplied externally and are not validated here.
    """
    counts = {k: Counter() for k in ('generation', 'parse', 'versions', 'response')}
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('row must be an object')
        identity = row.get('id')
        if not isinstance(identity, str) or not identity.strip() or identity in seen:
            raise ValueError('invalid or duplicate row id')
        seen.add(identity)
        route, generation, parse, versions, response = (row.get(k) for k in
            ('route', 'generation', 'parse', 'versions', 'response'))
        if (route not in ROUTES or generation not in GENERATION or parse not in PARSE or
                response not in RESPONSE or not isinstance(versions, list) or len(versions) != 2 or
                any(v not in VERSION for v in versions)):
            raise ValueError('invalid row labels')
        if route != 'structured' and parse != 'not_applicable':
            raise ValueError('natural-language route has no structured parse')
        if route == 'structured':
            if generation == 'complete' and parse not in {'valid', 'invalid'}:
                raise ValueError('complete structured output requires parse result')
            if generation != 'complete' and parse != 'not_attempted':
                raise ValueError('incomplete structured output cannot be parsed')
            if parse != 'valid' and any(v != 'not_available' for v in versions):
                raise ValueError('no structured version labels without valid parse')
            if parse != 'valid' and response != 'not_produced':
                raise ValueError('fallback response is not modeled in this draft')
        if generation != 'complete' and (response != 'not_produced' or
                                          any(v != 'not_available' for v in versions)):
            raise ValueError('incomplete attempt cannot yield complete-response labels')
        for key, value in (('generation', generation), ('parse', parse), ('response', response)):
            counts[key][value] += 1
        counts['versions'].update(versions)
    return {'planned': len(seen),
            'generation': {k: counts['generation'][k] for k in sorted(GENERATION)},
            'parse': {k: counts['parse'][k] for k in sorted(PARSE)},
            'versions': {k: counts['versions'][k] for k in sorted(VERSION)},
            'response': {k: counts['response'][k] for k in sorted(RESPONSE)}}
