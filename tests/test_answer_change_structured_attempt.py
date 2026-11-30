import json
import unittest

from scripts.answer_change_structured_attempt import assess_attempt


class StructuredAttemptTests(unittest.TestCase):
    def setUp(self):
        self.task = {"window": {"start": "2020-01-01", "end": "2020-12-31"},
                     "versions": [{"id": "v", "start": "2020-01-01", "end": "2020-12-31", "available_evidence": ["E"]}],
                     "outcomes": ["yes", "no"]}
        self.output = json.dumps({"versions": [{"id": "v", "status": "known", "answer": "yes", "evidence": ["E"]}]})

    def test_complete_and_invalid_preserve_original(self):
        result = assess_attempt(self.task, "complete", self.output)
        self.assertEqual((result["parse_status"], result["decision"]["decision"]), ("valid", "common"))
        result = assess_attempt(self.task, "complete", self.output + " trailing")
        self.assertEqual(result["parse_status"], "invalid")
        self.assertIsNone(result["decision"])
        self.assertEqual(result["raw_output"], self.output + " trailing")

    def test_noncomplete_cannot_receive_decision(self):
        for status in ("truncated", "failed", "empty", "unexpected_stop"):
            result = assess_attempt(self.task, status, self.output)
            self.assertEqual(result["parse_status"], "not_attempted")
            self.assertIsNone(result["decision"])
        self.assertIsNone(assess_attempt(self.task, "not_run", None)["decision"])
        with self.assertRaises(ValueError):
            assess_attempt(self.task, "not_run", self.output)

    def test_complete_unknown_is_valid_but_unresolved(self):
        output = json.dumps({"versions": [{"id": "v", "status": "unknown", "answer": None, "evidence": []}]})
        result = assess_attempt(self.task, "complete", output)
        self.assertEqual(result["parse_status"], "valid")
        self.assertEqual(result["decision"]["decision"], "unknown")


if __name__ == "__main__":
    unittest.main()
