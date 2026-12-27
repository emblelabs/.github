from unittest import TestCase, main
from compare_alerts import compare, read, step


class Handover(TestCase):
    def setUp(self):
        self.cases = read()
        self.results = [compare(case) for case in self.cases]

    def test_all_checks_and_clean_control(self):
        self.assertEqual(len(self.results), 6)
        self.assertEqual(sum(map(len, self.results)), 23)
        self.assertEqual([r['accepted_with_review'] for r in self.results[0]], [['A'], ['B'], ['A'], []])
        self.assertFalse(any(r['check_manually'] for r in self.results[0]))

    def test_identical_durable_state(self):
        reject, interrupted = self.cases[1:3]
        for case in (reject, interrupted):
            self.assertEqual([r["saved"] for r in case["checks"]], [["A"]] * 4)
        self.assertEqual(self.results[1][1]["accepted"], [])
        self.assertEqual(self.results[2][1]["accepted"], ["B"])
        for case in self.results[1:3]:
            self.assertEqual(case[-1]["check_manually"], [("first", "B", "A")])
            self.assertEqual(case[-1]["accepted_with_review"], [])

    def test_review_delays_recovery(self):
        later = self.results[3]
        self.assertEqual(later[2]['accepted'], ['C'])
        self.assertEqual(later[2]['accepted_with_review'], [])
        self.assertEqual(later[-1]['check_manually'], [('first','B','C')])

    def test_removed_record_needs_confirmation(self):
        self.assertEqual(self.results[4][-1]['check_manually'], [('first','B','absent')])

    def test_second_can_continue_at_next_check(self):
        later = self.results[5][1]
        self.assertEqual(later['accepted_with_review'], ['D'])
        self.assertEqual(later['check_manually'], [('first','A','A')])

    def test_reject_changed_history_or_unknown_fault(self):
        self.cases[0]['checks'][0]['accepted'] = []
        with self.assertRaises(ValueError):
            compare(self.cases[0])
        with self.assertRaises(ValueError):
            step(['A'], 'unknown', {}, {})


if __name__ == '__main__':
    main()
