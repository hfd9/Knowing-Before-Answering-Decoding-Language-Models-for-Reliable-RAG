import contextlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import answer_change_single_version_diagnostic as diagnostic
from scripts import answer_change_three_route_dev as runner


class DiagnosticTests(unittest.TestCase):
    def test_four_single_versions_and_no_reference_in_model_input(self):
        plan = diagnostic.build_plan(runner.load(runner.SOURCE))
        self.assertEqual(len(plan), 4)
        self.assertEqual([p['id'] for p in plan], [i + '/single_version' for i in diagnostic.IDS])
        for item in plan:
            body = item['messages'][1]['content']
            task = json.loads(body.split('\n\n', 1)[0].removeprefix('Task materials:\n'))
            index = 0 if '/old/' in item['id'] else 1
            self.assertEqual(len(task['evidence']), 1)
            self.assertEqual(task['evidence'][0]['id'], ('E1', 'E2')[index])
            self.assertIn(('2024-01-01', '2025-01-01')[index], task['case_facts'])
            self.assertNotIn(('E2', 'E1')[index], json.dumps(task))
            self.assertNotIn('eitc_investment/', body)
            self.assertNotIn('reference', body.lower())

    def test_shared_runner_synthetic_complete_and_truncated(self):
        class Sequence:
            def __init__(self, values): self.values = values
            def __getitem__(self, key): return Sequence(self.values[key[1]])
            def tolist(self): return self.values
        class Tokenizer:
            pad_token_id = 0
            def decode(self, tokens, **kwargs): return 'fictional output'
        class Cuda:
            is_available = staticmethod(lambda: True)
            device_count = staticmethod(lambda: 1)
            is_bf16_supported = staticmethod(lambda: True)
            mem_get_info = staticmethod(lambda i: (20 * 1024**3, 24 * 1024**3))
            get_device_name = staticmethod(lambda i: 'fictional')
        class Model:
            generation_config = types.SimpleNamespace(eos_token_id=[4], bos_token_id=1)
            truncated = False
            def eval(self): return self
            def generate(self, **kwargs): return Sequence([1, 2] + ([3] * runner.LIMIT if self.truncated else [3, 4]))
        torch = types.SimpleNamespace(cuda=Cuda(), bfloat16='bf16', long='long', tensor=lambda *a, **k: object(),
                                      ones_like=lambda x: x, inference_mode=contextlib.nullcontext)
        transformers = types.SimpleNamespace(AutoModelForCausalLM=types.SimpleNamespace(from_pretrained=lambda *a, **k: Model()),
                                             GenerationConfig=lambda **k: k)
        plan = diagnostic.build_plan(runner.load(runner.SOURCE))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pack, model = root / 'pack', root / 'model'
            pack.mkdir()
            model.mkdir()
            runner.base.write_new(pack / 'manifest.json', {})
            runner.base.write_new(model / 'generation_config.json', {'eos_token_id': [4]})
            for truncated in (False, True):
                Model.truncated = truncated
                run = root / str(truncated)
                with patch.object(runner, 'RUN', run), patch.object(runner, 'PACK', pack), \
                     patch.object(runner.base, 'MODEL', model), patch.object(runner, 'check', return_value=({}, plan, Tokenizer())), \
                     patch.object(runner.base, 'render', return_value=('fictional', [1, 2])), \
                     patch.dict(sys.modules, {'torch': torch, 'transformers': transformers}), \
                     patch.dict('os.environ', {'ANSWER_CHANGE_USER_EXECUTED': '1'}):
                    if truncated:
                        with self.assertRaisesRegex(ValueError, 'non-complete output'):
                            runner.collect()
                        self.assertFalse((run / 'seal.json').exists())
                        self.assertEqual(runner.load(run / '00.record.json')['status'], 'truncated')
                    else:
                        runner.collect()
                        runner.verify()
                        self.assertEqual(len(list(run.glob('*.record.json'))), 4)
                        (run / '00.record.json').write_text('{}')
                        with self.assertRaisesRegex(ValueError, 'seal mismatch'):
                            runner.verify()
                    with self.assertRaisesRegex(ValueError, 'run exists'):
                        runner.collect()
