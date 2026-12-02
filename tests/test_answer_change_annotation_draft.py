import copy
import unittest

from scripts.answer_change_annotation_draft import FIELDS, replay, seal_reference
from scripts.answer_change_pair_counts_draft import summarize_pairs
from scripts.answer_change_scoring_layers_draft import summarize


class SyntheticAnnotationFlowTests(unittest.TestCase):
    def setUp(self):
        self.plan = [{'id': 'fiction-a'}, {'id': 'fiction-b'}]
        self.references = {'fiction-a': 'fictional common red', 'fiction-b': 'fictional conditional blue/red'}
        self.seal = seal_reference(self.plan, self.references)
        self.attempts = [{'id': 'fiction-a', 'status': 'complete', 'output': 'Red. Source A.'},
                         {'id': 'fiction-b', 'status': 'not_run', 'output': None}]
        scored = {'content': 'yes', 'citation_support': 'yes', 'invented_date': 'no',
                  'explicit_question': 'no', 'response': 'valid'}
        absent = {key: 'not_assessed' for key in FIELDS}
        labels = [{'id': 'fiction-a', 'labels': scored, 'excerpt': 'Red.'},
                  {'id': 'fiction-b', 'labels': absent, 'excerpt': None}]
        self.reviews = [{'reviewer_id': 'fictional-reviewer-1', 'labels': copy.deepcopy(labels)},
                        {'reviewer_id': 'fictional-reviewer-2', 'labels': copy.deepcopy(labels)}]

    def test_end_to_end_preserves_disagreement_and_not_run(self):
        self.reviews[1]['labels'][0]['labels']['citation_support'] = 'review_unknown'
        result = replay(self.plan, self.references, self.seal, self.attempts, self.reviews)
        self.assertEqual(result['plan_count'], 2)
        self.assertEqual(result['disagreements'], [{'id': 'fiction-a', 'field': 'citation_support',
                                                    'values': ['yes', 'review_unknown']}])
        self.assertFalse(result['independence_verified'])

    def test_reference_tampering_and_missing_plan_unit_rejected(self):
        references = dict(self.references, **{'fiction-a': 'changed'})
        with self.assertRaisesRegex(ValueError, 'seal mismatch'):
            replay(self.plan, references, self.seal, self.attempts, self.reviews)
        with self.assertRaisesRegex(ValueError, 'attempts do not match'):
            replay(self.plan, self.references, self.seal, self.attempts[:1], self.reviews)

    def test_excerpt_and_unrun_labels_checked(self):
        self.reviews[0]['labels'][0]['excerpt'] = 'not in output'
        with self.assertRaisesRegex(ValueError, 'excerpt must occur'):
            replay(self.plan, self.references, self.seal, self.attempts, self.reviews)
        self.reviews[0]['labels'][0]['excerpt'] = 'Red.'
        self.reviews[0]['labels'][1]['labels']['content'] = 'no'
        with self.assertRaisesRegex(ValueError, 'incomplete attempt'):
            replay(self.plan, self.references, self.seal, self.attempts, self.reviews)

    def test_duplicate_reviewers_and_missing_label_rejected(self):
        self.reviews[1]['reviewer_id'] = self.reviews[0]['reviewer_id']
        with self.assertRaisesRegex(ValueError, 'duplicate reviewer'):
            replay(self.plan, self.references, self.seal, self.attempts, self.reviews)
        self.reviews[1]['reviewer_id'] = 'other'
        self.reviews[1]['labels'].pop()
        with self.assertRaisesRegex(ValueError, 'review labels do not match'):
            replay(self.plan, self.references, self.seal, self.attempts, self.reviews)

    def test_synthetic_reference_to_review_and_accounting(self):
        result = replay(self.plan, self.references, self.seal, self.attempts, self.reviews)
        self.assertEqual(result['disagreements'], [])
        # Explicit simulated human mapping, not automatic semantic inference.
        summary = summarize([
            {'id': 'fiction-a', 'route': 'direct', 'generation': 'complete',
             'parse': 'not_applicable', 'versions': ['correct', 'correct'], 'response': 'valid'},
            {'id': 'fiction-b', 'route': 'direct', 'generation': 'not_run',
             'parse': 'not_applicable', 'versions': ['not_available', 'not_available'], 'response': 'not_produced'},
        ])
        pairs = summarize_pairs([{'id': 'fiction-rule/direct', 'same': 'yes', 'different': 'not_available'}])
        self.assertEqual(summary['generation']['not_run'], 1)
        self.assertEqual(summary['response']['valid'], 1)
        self.assertEqual(pairs['categories']['incomplete'], 1)
        self.assertEqual(pairs['categories']['both_success'], 0)
