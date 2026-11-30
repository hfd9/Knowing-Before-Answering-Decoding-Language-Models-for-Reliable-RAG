"""Replay two local SEC development snapshots, not an independent legal review."""
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SNAP = ROOT / 'runs/answer-change-sec-source-snapshot-v1'
EXPECTED = {'2016': 'f199943b4cf546dbe6458acbad992138cc435497bac6f51cd66171f5877490a9',
            '2021': 'bf6d11f32ab8d6bb904206d85ecbc7543dde28e20dc39ba45105a0c4e880ab19'}


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def main():
    rules = json.loads((ROOT / 'docs/review/2026-11-26-new-rule-materials-v1/rules.json').read_bytes())
    rule = next(r for r in rules['rules'] if r['id'] == 'adviser_aum')
    for index, year in enumerate(('2016', '2021')):
        raw = (SNAP / f'sec-{year}.html').read_bytes()
        if hashlib.sha256(raw).hexdigest() != EXPECTED[year]:
            raise ValueError(f'{year} snapshot digest mismatch')
        parser = Text()
        parser.feed(raw.decode('utf-8'))
        text = re.sub(r'\s+', ' ', ' '.join(parser.parts))
        excerpt = rule['evidence'][index]['excerpt']
        subject = 'qualified client means a natural person who, or a company that, ' + excerpt
        if text.count(excerpt) != 1 or text.count(subject) != 1:
            raise ValueError(f'{year} subject or excerpt mismatch')
        if year == '2021' and text.count('effective as of August 16, 2021') != 1:
            raise ValueError('2021 effective date mismatch')
    print('SEC development source snapshots verified; independent legal review not performed.')


if __name__ == '__main__':
    main()
