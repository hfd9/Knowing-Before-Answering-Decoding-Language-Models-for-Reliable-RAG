import unittest

from scripts.answer_change_pair_counts_draft import summarize_pairs


class SyntheticPairCountsTests(unittest.TestCase):
    def test_pair_categories_and_incomplete_observed_failure(self):
        rows = [{'id': 'a', 'same': 'yes', 'different': 'yes'},
                {'id': 'b', 'same': 'no', 'different': 'review_unknown'},
                {'id': 'c', 'same': 'yes', 'different': 'review_unknown'},
                {'id': 'd', 'same': 'no', 'different': 'not_available'}]
        result = summarize_pairs(rows)
        self.assertEqual(result['planned_pairs'], 4)
        self.assertEqual(result['categories'], {'both_success': 1, 'incomplete': 1,
                                                'observed_failure': 1, 'review_unknown': 1})
        self.assertEqual(result['pairs_with_observed_failure_including_incomplete'], 2)

    def test_duplicate_or_missing_pair_is_not_silently_counted(self):
        with self.assertRaises(ValueError):
            summarize_pairs([{'id': 'x', 'same': 'yes', 'different': 'yes'}] * 2)
        with self.assertRaises(ValueError):
            summarize_pairs([{'id': 'x', 'same': 'yes'}])
        self.assertEqual(summarize_pairs([])['planned_pairs'], 0)


if __name__ == '__main__':
    unittest.main()
