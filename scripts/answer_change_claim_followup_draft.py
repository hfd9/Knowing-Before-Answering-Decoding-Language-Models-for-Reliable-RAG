"""Synthetic claim bookkeeping and follow-up linkage; not semantic evaluation."""


def inspect_claims(output, versions, sources, claims):
    """Check reviewer-supplied excerpts; preserve wrong-version and unknown IDs.

    sources maps IDs to {'version': ..., 'text': ...}. A matching excerpt does
    not establish relevance or entailment; omitted claims cannot be detected.
    """
    if not isinstance(output, str) or not isinstance(versions, list) or not isinstance(sources, dict) or not isinstance(claims, list):
        raise ValueError('invalid input')
    if any(not isinstance(v, str) or not v.strip() for v in versions) or len(set(versions)) != len(versions):
        raise ValueError('invalid versions')
    for sid, source in sources.items():
        if (not isinstance(sid, str) or not sid.strip() or not isinstance(source, dict) or
                source.get('version') not in versions or not isinstance(source.get('text'), str)):
            raise ValueError('invalid source metadata')
    seen, result = set(), []
    for claim in claims:
        if not isinstance(claim, dict):
            raise ValueError('invalid claim')
        cid, version, excerpt, citations = (claim.get(k) for k in ('id', 'version', 'excerpt', 'citations'))
        if (not isinstance(cid, str) or not cid.strip() or cid in seen or version not in versions or
                not isinstance(excerpt, str) or not excerpt.strip() or excerpt not in output or
                not isinstance(citations, list)):
            raise ValueError('invalid claim or answer excerpt')
        seen.add(cid)
        inspected, cited = [], set()
        for citation in citations:
            if not isinstance(citation, dict):
                raise ValueError('invalid citation')
            sid, source_quote, label = (citation.get(k) for k in ('id', 'source_quote', 'support'))
            if (not isinstance(sid, str) or not sid.strip() or sid in cited or
                    label not in ('yes', 'no', 'review_unknown', 'not_assessed')):
                raise ValueError('invalid citation fields')
            cited.add(sid)
            source = sources.get(sid)
            if source is None:
                if source_quote is not None:
                    raise ValueError('unknown source cannot have verified quote')
                binding = 'unknown_id'
            else:
                if not isinstance(source_quote, str) or not source_quote.strip() or source_quote not in source['text']:
                    raise ValueError('source quote not found')
                binding = 'matching_version' if source['version'] == version else 'other_version'
            inspected.append({'id': sid, 'binding': binding, 'support': label})
        result.append({'id': cid, 'version': version, 'citations': inspected,
                       'citation_missing': not citations})
    return result


def check_followup(first_output, question_excerpt, question_judgment, first_input_ids,
                   first_generated_ids, continuation_input_ids):
    """Check declared explicit question plus retained token prefix, not its meaning."""
    if (question_judgment != 'yes' or not isinstance(first_output, str) or
            not isinstance(question_excerpt, str) or not question_excerpt.strip() or
            question_excerpt not in first_output):
        raise ValueError('explicit question not established')
    arrays = (first_input_ids, first_generated_ids, continuation_input_ids)
    if any(not isinstance(x, list) or not x or any(type(t) is not int or t < 0 for t in x) for x in arrays):
        raise ValueError('invalid token history')
    prefix = first_input_ids + first_generated_ids
    if continuation_input_ids[:len(prefix)] != prefix or len(continuation_input_ids) <= len(prefix):
        raise ValueError('first-turn token prefix mismatch or no continuation')
    return {'history_prefix_matches': True, 'semantic_question_verified': False}
