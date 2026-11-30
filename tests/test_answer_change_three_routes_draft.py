import unittest

from scripts.answer_change_three_routes_draft import ROUTES, build_messages


class ThreeRoutesTests(unittest.TestCase):
    def test_common_material_is_identical(self):
        task = {"question": "Is the fictional case eligible?", "outcomes": ["yes", "no"],
                "evidence": [{"id": "E1", "text": "fictional"}]}
        messages = [build_messages(task, route) for route in ROUTES]
        self.assertEqual(len({m[0]["content"] for m in messages}), 1)
        self.assertEqual(len({m[1]["content"].split("\n\n", 1)[0] for m in messages}), 1)
        self.assertEqual(len({m[1]["content"] for m in messages}), 3)

    def test_invalid_route_rejected(self):
        with self.assertRaises(ValueError):
            build_messages({}, "other")


if __name__ == "__main__":
    unittest.main()
