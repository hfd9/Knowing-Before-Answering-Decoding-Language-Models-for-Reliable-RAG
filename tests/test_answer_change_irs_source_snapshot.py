import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import answer_change_irs_source_snapshot as snapshot


class SourceSnapshotTests(unittest.TestCase):
    def test_matching_is_year_specific_and_normalizes_html_whitespace(self):
        page = b'<html><p>For taxable years beginning in 2024, text <b>exceeds</b> $100.</p></html>'
        self.assertEqual(snapshot.check_page(page, '2024', 'text exceeds $100.')['normalized_sentence_occurrences'], 1)
        with self.assertRaises(ValueError):
            snapshot.check_page(page, '2025', 'text exceeds $100.')
        with self.assertRaises(ValueError):
            snapshot.check_page(page.replace(b'</html>', b''), '2024', 'text exceeds $100.')
        with self.assertRaises(ValueError):
            snapshot.check_page(page.replace(b'</html>', b'<p>text exceeds $100.</p></html>'),
                                '2024', 'text exceeds $100.')

    def test_ingest_replay_and_detect_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rules = root / 'rules.json'
            rules.write_text(json.dumps({'rules': [{'id': 'eitc_investment', 'evidence': [
                {'source_id': 'irs2024', 'excerpt': 'old excerpt'},
                {'source_id': 'irs2025', 'excerpt': 'new excerpt'}]}]}))
            old, new = root / 'old.html', root / 'new.html'
            old.write_text('<html>For taxable years beginning in 2024, old excerpt</html>')
            new.write_text('<html>For taxable years beginning in 2025, new excerpt</html>')
            out = root / 'sealed'
            with patch.object(snapshot, 'RULES', rules), patch.object(snapshot, 'OUT', out):
                snapshot.ingest({'2024': old, '2025': new})
                snapshot.verify()
                with self.assertRaisesRegex(ValueError, 'exists'):
                    snapshot.ingest({'2024': old, '2025': new})
                (out / 'irs-2024.html').write_text('tampered')
                with self.assertRaisesRegex(ValueError, 'bytes mismatch'):
                    snapshot.verify()


if __name__ == '__main__':
    unittest.main()
