import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_migration_readiness as m


class MigrationReadinessTests(unittest.TestCase):
    def test_files_report_match_missing_and_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'good').write_bytes(b'hello')
            (root / 'changed').write_bytes(b'changed')
            digest = hashlib.sha256(b'hello').hexdigest()
            self.assertEqual(m.check_files(root, {'good': digest, 'changed': digest, 'absent': digest}),
                             {'good': 'match', 'changed': 'mismatch', 'absent': 'missing'})
            with self.assertRaises(ValueError):
                m.check_files(root, {'../escape': digest})

    def test_inspection_distinguishes_model_not_checked_and_different_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pack = root / m.PACK
            pack.mkdir(parents=True)
            plan = [{'fixture': True}]
            encoded = (json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode()
            manifest = {'versions': {}, 'model': '/original/model', 'model_sha256': {},
                        'sources_sha256': {}, 'plan_sha256': hashlib.sha256(encoded).hexdigest()}
            (pack / 'plan.json').write_text(json.dumps(plan))
            (pack / 'manifest.json').write_text(json.dumps(manifest))
            with patch.object(m, 'SNAPSHOTS', {}):
                result = m.inspect(root)
                self.assertTrue(result['plan_hash_matches'])
                self.assertEqual(result['model']['files'], 'not_checked')
                self.assertFalse(result['gpu_checked'])
                self.assertFalse(result['run_directory_exists'])
                result = m.inspect(root, root / 'model')
                self.assertFalse(result['model']['path_matches_runner'])
                self.assertEqual(result['model']['files'], {})
                (root / m.RUN).mkdir(parents=True)
                self.assertTrue(m.inspect(root)['run_directory_exists'])


if __name__ == '__main__':
    unittest.main()
