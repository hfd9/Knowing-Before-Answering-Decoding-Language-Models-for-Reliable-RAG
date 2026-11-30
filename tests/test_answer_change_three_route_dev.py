import contextlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import answer_change_three_route_dev as m
from scripts.answer_change_three_routes_draft import ROUTES


class ThreeRouteDevTests(unittest.TestCase):
    def test_plan_common_input_and_no_reference(self):
        plan = m.build_plan(m.load(m.SOURCE))
        self.assertEqual(len(plan), 6)
        for offset in (0, 3):
            group = plan[offset:offset + 3]
            self.assertEqual([x['route'] for x in group], list(ROUTES))
            common = [x['messages'][1]['content'].rsplit('\n\n', 1)[0] for x in group]
            self.assertEqual(len(set(common)), 1)
            self.assertNotIn('eitc_investment/', common[0])
            self.assertNotIn('independently_reviewed', common[0])
            self.assertEqual(group[0]['task']['possible_dates'], ['2024-01-01', '2025-01-01'])

    def test_synthetic_seal_tamper_and_partial_preserved(self):
        class Sequence:
            def __init__(self, values): self.values = values
            def __getitem__(self, key): return Sequence(self.values[key[1]])
            def tolist(self): return self.values
        class Tokenizer:
            pad_token_id = 0
            def decode(self, tokens, **kwargs): return 'synthetic answer'
        class Cuda:
            is_available = staticmethod(lambda: True)
            device_count = staticmethod(lambda: 1)
            is_bf16_supported = staticmethod(lambda: True)
            mem_get_info = staticmethod(lambda i: (20 * 1024**3, 24 * 1024**3))
            get_device_name = staticmethod(lambda i: 'synthetic')
        class Model:
            generation_config = types.SimpleNamespace(eos_token_id=[4], bos_token_id=1)
            truncated = False
            def eval(self): return self
            def generate(self, **kwargs): return Sequence([1, 2] + ([3] * m.LIMIT if self.truncated else [3, 4]))
        torch = types.SimpleNamespace(cuda=Cuda(), bfloat16='bf16', long='long', tensor=lambda *a, **k: object(),
                                      ones_like=lambda x: x, inference_mode=contextlib.nullcontext)
        transformers = types.SimpleNamespace(AutoModelForCausalLM=types.SimpleNamespace(from_pretrained=lambda *a, **k: Model()),
                                             GenerationConfig=lambda **k: k)
        plan = m.build_plan(m.load(m.SOURCE))[:1]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pack, model = root / 'pack', root / 'model'
            pack.mkdir()
            model.mkdir()
            m.base.write_new(pack / 'manifest.json', {})
            m.base.write_new(model / 'generation_config.json', {'eos_token_id': [4]})
            for truncated in (False, True):
                Model.truncated = truncated
                run = root / str(truncated)
                with patch.object(m, 'RUN', run), patch.object(m, 'PACK', pack), patch.object(m.base, 'MODEL', model), \
                     patch.object(m, 'check', return_value=({}, plan, Tokenizer())), \
                     patch.object(m.base, 'render', return_value=('rendered', [1, 2])), \
                     patch.dict(sys.modules, {'torch': torch, 'transformers': transformers}), \
                     patch.dict('os.environ', {'ANSWER_CHANGE_USER_EXECUTED': '1'}):
                    if truncated:
                        with self.assertRaisesRegex(ValueError, 'non-complete output'):
                            m.collect()
                        self.assertFalse((run / 'seal.json').exists())
                        self.assertEqual(m.load(run / '00.record.json')['status'], 'truncated')
                    else:
                        m.collect()
                        m.verify()
                        (run / '00.record.json').write_text('{}')
                        with self.assertRaisesRegex(ValueError, 'seal mismatch'):
                            m.verify()
                    with self.assertRaisesRegex(ValueError, 'run exists'):
                        m.collect()


if __name__ == '__main__':
    unittest.main()
