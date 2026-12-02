"""Four exposed single-version diagnostic calls; user alone runs GPU collect."""
import argparse
import json
from pathlib import Path

from scripts import answer_change_three_route_dev as runner
from scripts.answer_change_three_routes_draft import SYSTEM

ROOT = runner.ROOT
PACK = ROOT / 'docs/review/2026-12-02-single-version-diagnostic-v1'
RUN = ROOT / 'runs/answer-change-single-version-diagnostic-v1'
PROTOCOL = PACK / 'protocol.md'
IDS = ('eitc_investment/same/old', 'eitc_investment/same/new',
       'eitc_investment/different/old', 'eitc_investment/different/new')
INSTRUCTION = ('Use the supplied version and facts only. Answer separately: '
               '(1) Does the stated investment income strictly exceed the threshold? '
               '(2) Does this investment-income limitation alone disallow the credit? '
               'Briefly explain and cite the evidence ID. If the evidence is insufficient, say so.')


def build_plan(public):
    cases = {c['id']: c for c in public['cases']}
    runner.base.require(all(identity in cases for identity in IDS), 'missing diagnostic case')
    plan = []
    for identity in IDS:
        case = cases[identity]
        index = 0 if identity.endswith('/old') else 1
        evidence = case['evidence'][index]
        day = case['old_date'] if index == 0 else case['new_date']
        expected_id = 'E1' if index == 0 else 'E2'
        runner.base.require(evidence['id'] == expected_id and day in case['facts_and_date_status'],
                            'version and explicit date differ')
        public_task = {'question': case['question'], 'case_facts': case['facts_and_date_status'],
                       'version_metadata': f'Author-prepared metadata: {expected_id} applies to taxable years beginning in {day[:4]}.',
                       'evidence': [{'id': expected_id, 'official_source_excerpt': evidence['excerpt']}]}
        common = json.dumps(public_task, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        plan.append({'id': identity + '/single_version', 'route': 'single_version', 'task': {},
                     'messages': [{'role': 'system', 'content': SYSTEM},
                                  {'role': 'user', 'content': 'Task materials:\n' + common + '\n\n' + INSTRUCTION}]})
    runner.base.require(len(plan) == 4, 'expected four diagnostic calls')
    return plan


def configure():
    runner.PACK, runner.RUN = PACK, RUN
    runner.FILES = runner.FILES + [Path(__file__), PROTOCOL]
    runner.build_plan = build_plan


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'check', 'collect', 'verify'))
    args = parser.parse_args()
    configure()
    {'prepare': runner.prepare, 'check': lambda: (runner.check(), print('Prepared inputs verified.')),
     'collect': runner.collect, 'verify': runner.verify}[args.stage]()
