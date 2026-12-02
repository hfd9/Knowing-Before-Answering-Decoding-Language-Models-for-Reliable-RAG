import unittest

from scripts.answer_change_claim_followup_draft import check_followup, inspect_claims
from scripts.answer_change_annotation_draft import replay, seal_reference


class SyntheticClaimAndFollowupTests(unittest.TestCase):
    def setUp(self):
        self.sources = {'s1': {'version': 'v1', 'text': 'Source one says red.'},
                        's2': {'version': 'v2', 'text': 'Source two says blue.'}}
        self.output = 'Version one is red [s2]. Version two is blue [s3].'
        self.claims = [
            {'id': 'c1', 'version': 'v1', 'excerpt': 'Version one is red',
             'citations': [{'id': 's2', 'source_quote': 'says blue', 'support': 'no'}]},
            {'id': 'c2', 'version': 'v2', 'excerpt': 'Version two is blue',
             'citations': [{'id': 's3', 'source_quote': None, 'support': 'review_unknown'}]},
        ]

    def test_wrong_version_and_unknown_id_are_kept_as_observations(self):
        claims = inspect_claims(self.output, ['v1', 'v2'], self.sources, self.claims)
        self.assertEqual(claims[0]['citations'][0]['binding'], 'other_version')
        self.assertEqual(claims[1]['citations'][0]['binding'], 'unknown_id')
        self.assertEqual(claims[0]['citations'][0]['support'], 'no')

    def test_missing_citation_is_kept_and_invented_quote_rejected(self):
        self.claims[0]['citations'] = []
        self.assertTrue(inspect_claims(self.output, ['v1', 'v2'], self.sources, self.claims)[0]['citation_missing'])
        self.claims[1]['citations'][0]['source_quote'] = 'made up'
        with self.assertRaises(ValueError):
            inspect_claims(self.output, ['v1', 'v2'], self.sources, self.claims)

    def test_followup_needs_reviewed_question_and_exact_prefix(self):
        result = check_followup('Which date?', 'Which date?', 'yes', [1, 2], [3, 4], [1, 2, 3, 4, 5])
        self.assertTrue(result['history_prefix_matches'])
        self.assertFalse(result['semantic_question_verified'])
        for judgment, token_ids in [('no', [1, 2, 3, 4, 5]), ('yes', [1, 2, 9, 4, 5]),
                                    ('yes', [1, 2, 3, 4])]:
            with self.subTest(judgment=judgment, tokens=token_ids), self.assertRaises(ValueError):
                check_followup('Which date?', 'Which date?', judgment, [1, 2], [3, 4], token_ids)

    def test_fictional_reference_review_claim_and_followup_flow(self):
        plan = [{'id': 'fictional-task'}]
        references = {'fictional-task': 'fictional reference'}
        seal = seal_reference(plan, references)
        text = 'Version one is red [s1]. Which date?'
        attempts = [{'id': 'fictional-task', 'status': 'complete', 'output': text}]
        labels = {'content': 'yes', 'citation_support': 'review_unknown', 'invented_date': 'no',
                  'explicit_question': 'yes', 'response': 'review_unknown'}
        reviews = [{'reviewer_id': 'fictional-' + str(i), 'labels': [
            {'id': 'fictional-task', 'labels': labels.copy(), 'excerpt': 'Which date?'}]} for i in (1, 2)]
        self.assertEqual(replay(plan, references, seal, attempts, reviews)['disagreements'], [])
        claims = [{'id': 'c1', 'version': 'v1', 'excerpt': 'Version one is red',
                   'citations': [{'id': 's1', 'source_quote': 'says red', 'support': 'review_unknown'}]}]
        result = inspect_claims(text, ['v1', 'v2'], self.sources, claims)
        self.assertEqual(result[0]['citations'][0]['binding'], 'matching_version')
        self.assertEqual(result[0]['citations'][0]['support'], 'review_unknown')
        self.assertTrue(check_followup(text, 'Which date?', 'yes', [1], [2], [1, 2, 3])['history_prefix_matches'])
