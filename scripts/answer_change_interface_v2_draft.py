"""Synthetic-only prompt revision; not a frozen protocol or collection runner."""
from scripts.answer_change_three_routes_draft import ROUTES, SYSTEM
import json


STRUCTURED = (
    'Return exactly one JSON object, not an array and not Markdown. '
    'Its only top-level key is "versions"; its value is an array. '
    'Use the shape {"versions":[{"id":"<version id>","status":"<status>",'
    '"answer":null,"evidence":[]}]}; placeholders describe fields, not task answers. '
    'Include every listed version exactly once with exactly id, status, answer, evidence. '
    'For known, use a listed outcome code as answer and a nonempty list of supporting '
    'evidence IDs for that version. For unknown or conflict, answer must be null; '
    'evidence is an array. Use only known, unknown, or conflict as status. Do not guess.'
)


def build_messages(public_task, route):
    if route not in ROUTES or not isinstance(public_task, dict):
        raise ValueError('invalid route or public task')
    common = json.dumps(public_task, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    instruction = STRUCTURED if route == 'structured' else ROUTES[route]
    return [{'role': 'system', 'content': SYSTEM},
            {'role': 'user', 'content': 'Task materials:\n' + common + '\n\n' + instruction}]
