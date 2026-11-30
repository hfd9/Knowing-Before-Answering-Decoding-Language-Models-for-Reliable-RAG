import copy
import json
import unittest

from scripts.answer_change_structured_prototype import parse_and_merge


class StructuredPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.task = {"window": {"start": "2020-01-01", "end": "2021-12-31"},
                     "versions": [{"id": "v1", "start": "2020-01-01", "end": "2020-12-31", "available_evidence": ["E1"]},
                                  {"id": "v2", "start": "2021-01-01", "end": "2021-12-31", "available_evidence": ["E2"]}],
                     "outcomes": ["yes", "no"]}
        self.rows = [{"id": "v1", "status": "known", "answer": "yes", "evidence": ["E1"]},
                     {"id": "v2", "status": "known", "answer": "no", "evidence": ["E2"]}]

    def parse(self, rows):
        return parse_and_merge(json.dumps({"versions": rows}), self.task)

    def test_all_versions_are_preserved_and_merged(self):
        self.assertEqual(self.parse(self.rows)["decision"], "conditional")
        self.rows[1]["answer"] = "yes"
        self.assertEqual(self.parse(self.rows)["decision"], "common")

    def test_unresolved_and_known_date(self):
        self.rows[1].update(status="unknown", answer=None, evidence=[])
        self.assertEqual(self.parse(self.rows)["decision"], "unknown")
        self.task["event_date"] = "2020-03-01"
        self.assertEqual(self.parse(self.rows)["decision"], "common")

    def test_omitted_duplicate_extra_and_wrong_citation_fail(self):
        variants = [self.rows[:1], self.rows + [self.rows[0]],
                    [self.rows[0], {**self.rows[1], "extra": 1}],
                    [self.rows[0], {**self.rows[1], "evidence": ["E1"]}],
                    [self.rows[0], {**self.rows[1], "answer": "maybe"}]]
        for rows in variants:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.parse(rows)

    def test_raw_response_is_strict_json(self):
        raw = json.dumps({"versions": self.rows})
        for text in ("```json\n" + raw + "\n```", raw + " trailing", '{"versions": [], "versions": []}'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_and_merge(text, self.task)

    def test_metadata_cannot_be_changed_by_model_and_unknown_is_null(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["start"] = "1999-01-01"
        with self.assertRaises(ValueError):
            self.parse(rows)

    def test_discrete_dates_do_not_infer_intervening_coverage(self):
        task = copy.deepcopy(self.task)
        del task["window"]
        task["possible_dates"] = ["2020-01-01", "2021-01-01"]
        for version, day in zip(task["versions"], task["possible_dates"]):
            del version["start"]
            del version["end"]
            version["date"] = day
        raw = json.dumps({"versions": self.rows})
        self.assertEqual(parse_and_merge(raw, task)["decision"], "conditional")
        task["event_date"] = "2020-06-01"
        self.assertEqual(parse_and_merge(raw, task)["reason"], "date_outside_possible_dates")
        rows = copy.deepcopy(self.rows)
        rows[0]["status"] = "unknown"
        with self.assertRaises(ValueError):
            self.parse(rows)


if __name__ == "__main__":
    unittest.main()
