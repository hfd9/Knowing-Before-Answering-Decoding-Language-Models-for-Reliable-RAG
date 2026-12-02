"""Two-call exposed-case prompt development; user alone executes GPU collection."""
import argparse
import json
from pathlib import Path

from scripts import answer_change_three_route_dev as prior
from scripts.answer_change_interface_v2_draft import build_messages

ROOT = prior.ROOT
PACK = ROOT / 'docs/review/2026-12-02-structured-v2-interface-dev'
RUN = ROOT / 'runs/answer-change-structured-v2-interface-dev'
original_plan = prior.build_plan


def build_plan(public):
    plan = []
    for old in original_plan(public):
        if old['route'] != 'structured':
            continue
        common = old['messages'][1]['content'].rsplit('\n\n', 1)[0]
        prefix = 'Task materials:\n'
        if not common.startswith(prefix):
            raise ValueError('unexpected prior input format')
        task = json.loads(common[len(prefix):])
        plan.append({**old, 'messages': build_messages(task, 'structured')})
    if len(plan) != 2:
        raise ValueError('expected two exposed development cases')
    return plan


def configure():
    """Configure the existing sealed runner in this process for a new package."""
    prior.PACK = PACK
    prior.RUN = RUN
    prior.FILES = prior.FILES + [Path(__file__), ROOT / 'scripts/answer_change_interface_v2_draft.py']
    prior.build_plan = build_plan


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'check', 'collect', 'verify'))
    args = parser.parse_args()
    configure()
    {'prepare': prior.prepare, 'check': lambda: (prior.check(), print('Prepared inputs verified.')),
     'collect': prior.collect, 'verify': prior.verify}[args.stage]()
