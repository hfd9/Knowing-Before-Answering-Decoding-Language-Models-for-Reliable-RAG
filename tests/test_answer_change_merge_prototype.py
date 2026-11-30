import copy
import unittest

from scripts.answer_change_merge_prototype import merge


class MergePrototypeTests(unittest.TestCase):
    def setUp(self):
        self.window = {"start": "2020-01-01", "end": "2021-12-31"}
        self.versions = [
            {"id": "old", "start": "2020-01-01", "end": "2020-12-31", "status": "known", "answer": "yes", "available_evidence": ["A"], "evidence": ["A"]},
            {"id": "new", "start": "2021-01-01", "end": "2021-12-31", "status": "known", "answer": "yes", "available_evidence": ["B"], "evidence": ["B"]},
        ]

    def test_same_and_different_with_evidence(self):
        result = merge(self.window, self.versions)
        self.assertEqual(result["decision"], "common")
        self.assertEqual([b["evidence"] for b in result["branches"]], [["A"], ["B"]])
        self.versions[1]["answer"] = "no"
        result = merge(self.window, self.versions)
        self.assertEqual(result["decision"], "conditional")
        self.assertEqual([b["answer"] for b in result["branches"]], ["yes", "no"])

    def test_unknown_and_conflict_are_never_same_answer(self):
        for status in ("unknown", "conflict"):
            versions = copy.deepcopy(self.versions)
            versions[1].update(status=status, answer=None)
            self.assertEqual(merge(self.window, versions)["decision"], "unknown")
            self.assertEqual(merge(self.window, versions, "2020-12-31")["decision"], "common")
            self.assertEqual(merge(self.window, versions, "2021-01-01")["decision"], "unknown")

    def test_invalid_partition_and_evidence_rejected(self):
        for key, value in (("start", "2021-01-02"), ("start", "2020-12-31"), ("evidence", ["A"])):
            versions = copy.deepcopy(self.versions)
            versions[1][key] = value
            with self.assertRaises(ValueError):
                merge(self.window, versions)

    def test_outside_date_unknown_and_missing_data_rejected(self):
        self.assertEqual(merge(self.window, self.versions, "2022-01-01")["reason"], "date_outside_window")
        self.versions[0]["evidence"] = []
        with self.assertRaises(ValueError):
            merge(self.window, self.versions)


if __name__ == "__main__":
    unittest.main()
