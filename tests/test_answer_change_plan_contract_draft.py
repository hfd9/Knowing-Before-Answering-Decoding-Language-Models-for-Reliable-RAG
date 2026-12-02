import copy
import unittest

from scripts.answer_change_plan_contract_draft import validate


def fictional_plan():
    plan = []
    for rule in ('invented-a', 'invented-b'):
        for case in ('same', 'different'):
            for condition in ('missing', 'old', 'new'):
                for route in ('direct', 'by_version', 'structured'):
                    plan.append({'id': '/'.join((rule, case, condition, route)), 'rule': rule,
                                 'case': case, 'condition': condition, 'route': route,
                                 'public': {'question': 'fictional', 'date_status': condition,
                                            'fictional_value': 8 if case == 'same' else 9}})
    return plan


class SyntheticPlanContractTests(unittest.TestCase):
    def test_two_fictional_rules_have_complete_shared_input(self):
        self.assertEqual(validate(fictional_plan()), {'rules': 2, 'first_turn_calls': 36,
                                                      'same_input_groups': 12})

    def test_missing_duplicate_and_unequal_public_inputs_are_rejected(self):
        plan = fictional_plan()
        bad = [plan[:-1], plan + [copy.deepcopy(plan[0])]]
        altered = copy.deepcopy(plan)
        altered[0]['public']['question'] = 'different'
        bad.append(altered)
        for variant in bad:
            with self.subTest(size=len(variant)), self.assertRaises(ValueError):
                validate(variant)

    def test_duplicate_cell_with_new_id_is_rejected(self):
        plan = fictional_plan()
        duplicate = copy.deepcopy(plan[0])
        duplicate['id'] = 'new-id-same-cell'
        with self.assertRaisesRegex(ValueError, 'duplicate planned cell'):
            validate(plan + [duplicate])
