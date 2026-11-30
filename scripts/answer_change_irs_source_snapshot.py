"""Ingest and replay two already-downloaded IRS development source snapshots.

No network access or legal assessment; snapshots are local and Git-ignored.
"""
import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / 'docs/review/2026-11-26-new-rule-materials-v1/rules.json'
OUT = ROOT / 'runs/answer-change-irs-source-snapshot-v1'
URLS = {'2024': 'https://www.irs.gov/irb/2023-48_IRB',
        '2025': 'https://www.irs.gov/irb/2024-45_IRB'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


class PageText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def check_page(raw, year, excerpt):
    html = raw.decode('utf-8')
    if '</html>' not in html.lower():
        raise ValueError('HTML has no closing document tag')
    parser = PageText()
    parser.feed(html)
    normalized = re.sub(r'\s+', ' ', ' '.join(parser.parts))
    sentence = f'For taxable years beginning in {year}, {excerpt}'
    if normalized.count(sentence) != 1 or normalized.count(excerpt) != 1:
        raise ValueError('year and excerpt must have one normalized occurrence together')
    return {'normalized_sentence_occurrences': 1, 'normalized_excerpt_occurrences': 1}


def load_rule(raw):
    rules = json.loads(raw)['rules']
    matches = [r for r in rules if r['id'] == 'eitc_investment']
    if len(matches) != 1:
        raise ValueError('IRS development rule not unique')
    evidence = matches[0]['evidence']
    if len(evidence) != 2 or [x['source_id'] for x in evidence] != ['irs2024', 'irs2025']:
        raise ValueError('unexpected IRS source IDs')
    return {'2024': evidence[0]['excerpt'], '2025': evidence[1]['excerpt']}


def write_new(path, raw):
    with path.open('xb') as f:
        f.write(raw)
        f.flush()


def ingest(paths):
    if OUT.exists():
        raise ValueError('snapshot directory exists; preserve it')
    rules_raw = RULES.read_bytes()
    excerpts = load_rule(rules_raw)
    pages = {year: paths[year].read_bytes() for year in URLS}
    findings = {year: check_page(pages[year], year, excerpts[year]) for year in URLS}
    manifest = {'version': 1, 'status': 'development_source_snapshot_not_independent_review',
                'ingested_at_utc': datetime.now(timezone.utc).isoformat(),
                'retrieval_note': 'Files supplied from prior curl downloads; time records ingestion, not retrieval.',
                'rules_sha256': digest(rules_raw), 'pages': {
                    year: {'requested_url': URLS[year], 'filename': f'irs-{year}.html',
                           'sha256': digest(pages[year]), 'bytes': len(pages[year]), **findings[year]}
                    for year in URLS}}
    OUT.mkdir(parents=True, mode=0o700)
    for year, raw in pages.items():
        write_new(OUT / f'irs-{year}.html', raw)
    write_new(OUT / 'manifest.json', (json.dumps(manifest, indent=2, sort_keys=True) + '\n').encode())
    print(json.dumps(manifest, ensure_ascii=False))


def verify():
    manifest = json.loads((OUT / 'manifest.json').read_bytes())
    if manifest['version'] != 1 or manifest['rules_sha256'] != digest(RULES.read_bytes()):
        raise ValueError('manifest version or rules digest differs')
    excerpts = load_rule(RULES.read_bytes())
    for year, url in URLS.items():
        item = manifest['pages'][year]
        if item['requested_url'] != url or item['filename'] != f'irs-{year}.html':
            raise ValueError('source metadata mismatch')
        raw = (OUT / item['filename']).read_bytes()
        if digest(raw) != item['sha256'] or len(raw) != item['bytes']:
            raise ValueError('snapshot bytes mismatch')
        if any(item.get(k) != v for k, v in check_page(raw, year, excerpts[year]).items()):
            raise ValueError('normalized occurrence counts differ')
    print('Two local IRS source snapshots replayed; no independent review or legal judgment.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    command = sub.add_parser('ingest')
    command.add_argument('--year-2024', type=Path, required=True)
    command.add_argument('--year-2025', type=Path, required=True)
    sub.add_parser('verify')
    args = parser.parse_args()
    if args.action == 'ingest':
        ingest({'2024': args.year_2024, '2025': args.year_2025})
    else:
        verify()
