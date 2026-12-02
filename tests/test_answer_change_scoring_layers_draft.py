import unittest

from scripts.answer_change_scoring_layers_draft import summarize


class SyntheticLayerScoringTests(unittest.TestCase):
    def row(self, **changes):
        row = {'id': 'synthetic-1', 'route': 'structured', 'generation': 'complete',
               'parse': 'valid', 'versions': ['model_unknown', 'review_unknown'],
               'response': 'not_produced'}
        return {**row, **changes}

    def test_model_unknown_review_unknown_and_no_response_remain_distinct(self):
        result = summarize([self.row()])
        self.assertEqual(result['parse']['valid'], 1)
        self.assertEqual(result['versions']['model_unknown'], 1)
        self.assertEqual(result['versions']['review_unknown'], 1)
        self.assertEqual(result['response']['not_produced'], 1)
        self.assertEqual(result['response']['valid'], 0)

    def test_model_conflict_is_not_counted_as_model_unknown(self):
        result = summarize([self.row(versions=['model_conflict', 'model_unknown'])])
        self.assertEqual(result['versions']['model_conflict'], 1)
        self.assertEqual(result['versions']['model_unknown'], 1)

    def test_truncation_and_unrun_are_not_incorrect_answers(self):
        rows = [self.row(id=str(i), generation=status, parse='not_attempted',
                         versions=['not_available', 'not_available'])
                for i, status in enumerate(('truncated', 'not_run'))]
        result = summarize(rows)
        self.assertEqual(result['planned'], 2)
        self.assertEqual(result['versions']['incorrect'], 0)
        self.assertEqual(result['response']['not_produced'], 2)

    def test_inconsistent_rows_are_rejected(self):
        bad = [self.row(parse='invalid'),
               self.row(parse='invalid', versions=['not_available', 'not_available'], response='valid'),
               self.row(generation='truncated'),
               self.row(generation='not_run', parse='not_attempted',
                        versions=['not_available', 'not_available'], response='valid'),
               self.row(route='direct', parse='valid')]
        for row in bad:
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize([row])
        with self.assertRaises(ValueError):
            summarize([self.row(), self.row()])

    def test_complete_natural_language_has_no_json_denominator(self):
        row = self.row(route='direct', parse='not_applicable',
                       versions=['correct', 'incorrect'], response='invalid')
        result = summarize([row])
        self.assertEqual(result['parse']['not_applicable'], 1)
        self.assertEqual(result['versions']['correct'], 1)
        self.assertEqual(result['versions']['incorrect'], 1)


if __name__ == '__main__':
    unittest.main()
