import json
import unittest
import tempfile
from pathlib import Path

from scripts.answer_change_interface_v2_draft import build_messages
from scripts.answer_change_structured_attempt import assess_attempt
from scripts.answer_change_render_draft import render
from scripts.answer_change_synthetic_replay import create, verify
from scripts.answer_change_interface_flow_draft import respond
from scripts import answer_change_structured_v2_dev as v2
from scripts import answer_change_three_route_dev as previous


class SyntheticInterfaceFlowTests(unittest.TestCase):
    def setUp(self):
        self.task = {
            'possible_dates': ['2030-01-01', '2032-01-01'],
            'outcomes': ['red', 'blue'],
            'versions': [
                {'id': 'v1', 'date': '2030-01-01', 'available_evidence': ['s1']},
                {'id': 'v2', 'date': '2032-01-01', 'available_evidence': ['s2']},
            ],
        }
        self.rows = [
            {'id': 'v1', 'status': 'known', 'answer': 'red', 'evidence': ['s1']},
            {'id': 'v2', 'status': 'known', 'answer': 'blue', 'evidence': ['s2']},
        ]

    def assess(self, rows, status='complete', wrapped=True):
        raw = json.dumps({'versions': rows} if wrapped else rows)
        return assess_attempt(self.task, status, raw)

    def test_common_input_and_explicit_object_shape(self):
        messages = [build_messages(self.task, r) for r in ('direct', 'by_version', 'structured')]
        self.assertEqual(len({m[0]['content'] for m in messages}), 1)
        self.assertEqual(len({m[1]['content'].rsplit('\n\n', 1)[0] for m in messages}), 1)
        self.assertIn('{"versions":[', messages[2][1]['content'])
        self.assertIn('not an array', messages[2][1]['content'])

    def test_complete_synthetic_results_and_unresolved(self):
        result = self.assess(self.rows)
        self.assertEqual(result['parse_status'], 'valid')
        self.assertEqual(result['decision']['decision'], 'conditional')
        self.assertEqual([x['answer'] for x in result['decision']['branches']], ['red', 'blue'])
        self.rows[1]['answer'] = 'red'
        self.assertEqual(self.assess(self.rows)['decision']['decision'], 'common')
        self.rows[1].update(status='unknown', answer=None, evidence=[])
        self.assertEqual(self.assess(self.rows)['decision']['decision'], 'unknown')
        self.rows[1]['status'] = 'conflict'
        self.assertEqual(self.assess(self.rows)['decision']['decision'], 'unknown')

    def test_invalid_output_and_failed_generation_never_decide(self):
        cases = [self.assess(self.rows, wrapped=False), self.assess(self.rows, status='truncated')]
        self.rows[1]['evidence'] = ['s1']
        cases.append(self.assess(self.rows))
        for result in cases:
            self.assertNotEqual(result['parse_status'], 'valid')
            self.assertIsNone(result['decision'])
        self.assertEqual(cases[1]['parse_status'], 'not_attempted')

    def test_absent_date_is_not_filled_in(self):
        self.task['event_date'] = '2031-01-01'
        self.assertEqual(self.assess(self.rows)['decision']['reason'], 'date_outside_possible_dates')

    def test_end_to_end_render_retains_dates_and_unresolved(self):
        descriptions = {'red': '红色', 'blue': '蓝色'}
        text = render(self.assess(self.rows)['decision'], descriptions)
        self.assertIn('2030-01-01：红色（证据：s1）', text)
        self.assertIn('2032-01-01：蓝色（证据：s2）', text)
        self.rows[1].update(status='unknown', answer=None, evidence=[])
        self.assertEqual(render(self.assess(self.rows)['decision'], descriptions), '无法根据现有信息确定结论。')

    def test_render_rejects_contradictory_decision(self):
        decision = self.assess(self.rows)['decision']
        decision['decision'] = 'common'
        with self.assertRaises(ValueError):
            render(decision, {'red': '红色', 'blue': '蓝色'})

    def test_synthetic_persistent_replay_detects_tampering_and_refuses_overwrite(self):
        case = {'task': self.task, 'public': self.task, 'status': 'complete',
                'raw': json.dumps({'versions': self.rows}),
                'descriptions': {'red': '红色', 'blue': '蓝色'}}
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'simulation'
            create(directory, case)
            self.assertEqual(verify(directory)['flow']['assessment']['decision']['decision'], 'conditional')
            with self.assertRaises(FileExistsError):
                create(directory, case)
            (directory / 'result.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'seal mismatch'):
                verify(directory)

    def test_response_flow_distinguishes_failure_unknown_and_rendering(self):
        desc = {'red': '红色', 'blue': '蓝色'}
        raw = json.dumps({'versions': self.rows})
        self.assertEqual(respond(self.task, 'complete', raw, desc)['response_status'], 'rendered')
        self.assertEqual(respond(self.task, 'truncated', raw, desc)['response_status'], 'generation_incomplete')
        self.assertEqual(respond(self.task, 'complete', json.dumps(self.rows), desc)['response_status'], 'invalid_format')
        self.assertEqual(respond(self.task, 'complete', raw, {})['response_status'], 'render_failed')
        self.rows[1].update(status='unknown', answer=None, evidence=[])
        result = respond(self.task, 'complete', json.dumps({'versions': self.rows}), desc)
        self.assertEqual(result['response_status'], 'unresolved')
        self.assertEqual(result['response'], '无法根据现有信息确定结论。')

    def test_development_plan_preserves_exposed_tasks_and_common_input(self):
        public = previous.load(previous.SOURCE)
        old = [x for x in previous.build_plan(public) if x['route'] == 'structured']
        new = v2.build_plan(public)
        self.assertEqual(len(new), 2)
        for before, after in zip(old, new):
            self.assertEqual(before['id'], after['id'])
            self.assertEqual(before['task'], after['task'])
            self.assertEqual(before['messages'][0], after['messages'][0])
            self.assertEqual(before['messages'][1]['content'].rsplit('\n\n', 1)[0],
                             after['messages'][1]['content'].rsplit('\n\n', 1)[0])
            self.assertNotEqual(before['messages'][1], after['messages'][1])


if __name__ == '__main__':
    unittest.main()
