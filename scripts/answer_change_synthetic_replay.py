"""Synthetic-only persisted interface replay; no model, tokenizer, or GPU."""
import hashlib
import json
from pathlib import Path

from scripts.answer_change_interface_v2_draft import build_messages
from scripts.answer_change_interface_flow_draft import respond


def encode(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()


def evaluate(case):
    return {'messages': build_messages(case['public'], 'structured'),
            'flow': respond(case['task'], case['status'], case['raw'], case['descriptions'])}


def create(directory, case):
    """Create a new local simulation directory; caller supplies fictional data only."""
    directory = Path(directory)
    directory.mkdir(mode=0o700, parents=False, exist_ok=False)
    payloads = {'case.json': encode(case), 'result.json': encode(evaluate(case))}
    for name, content in payloads.items():
        with (directory / name).open('xb') as target:
            target.write(content)
    seal = {name: hashlib.sha256(content).hexdigest() for name, content in payloads.items()}
    with (directory / 'seal.json').open('xb') as target:
        target.write(encode(seal))


def verify(directory):
    directory = Path(directory)
    if {p.name for p in directory.iterdir()} != {'case.json', 'result.json', 'seal.json'}:
        raise ValueError('file set differs')
    seal = json.loads((directory / 'seal.json').read_text())
    if not isinstance(seal, dict) or set(seal) != {'case.json', 'result.json'}:
        raise ValueError('invalid seal')
    for name, expected in seal.items():
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != expected:
            raise ValueError('seal mismatch')
    case = json.loads((directory / 'case.json').read_text())
    result = json.loads((directory / 'result.json').read_text())
    if result != evaluate(case):
        raise ValueError('replay mismatch')
    return result
