"""Regression checks for the released observations. Run with python -m unittest."""
import unittest

from analyze import ROOT, analyze, candidate_effects, read_data, sign_test


class StudyChecks(unittest.TestCase):
    def setUp(self):
        self.tasks, self.keys, self.rows = read_data(ROOT / 'data')

    def run_analysis(self):
        return analyze(self.tasks, self.keys, self.rows)

    def test_denominators_and_baselines(self):
        tokens, report = self.run_analysis()
        self.assertIsNone(tokens['C3']['P'])
        pairs = report['matched_ladder_tasks']
        self.assertEqual(pairs['tasks'], 17)
        self.assertEqual(pairs['correct'], dict(M=17, C=17, P=17))
        self.assertEqual(pairs['P_vs_M']['higher'], 17)
        self.assertEqual(pairs['P_vs_C'], dict(lower=13, equal=0, higher=4))
        self.assertEqual(pairs['reasoning_totals'], dict(M=8137, C=12238, P=11811))
        self.assertEqual(report['complete_ladders']['families'], list('ABDEF'))
        self.assertEqual(report['complete_ladders']['tasks'], 15)

    def test_repeats_do_not_enter_the_ladder(self):
        _, before = self.run_analysis()
        row = next(r for r in self.rows if r['task'] == 'A3c' and r['arm'] == 'P')
        row['reasoning_tokens'] = '1'
        _, after = self.run_analysis()
        self.assertNotEqual(before['A3_including_first'], after['A3_including_first'])
        self.assertEqual(before['complete_ladders'], after['complete_ladders'])
        self.assertEqual(before['matched_ladder_tasks'], after['matched_ladder_tasks'])

    def test_missing_is_not_a_zero(self):
        next(r for r in self.rows if r['event'] == 'missing')['reasoning_tokens'] = '0'
        with self.assertRaisesRegex(ValueError, 'empty fields'):
            self.run_analysis()

    def test_duplicate_observations_fail(self):
        self.rows.append(self.rows[0])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.run_analysis()

    def test_sign_test_drops_ties(self):
        self.assertEqual(sign_test([1.0, 1.0]), 1)
        self.assertEqual(sign_test([2.0] * 5 + [1.0]), 0.0625)

    def test_recheck_requires_an_observed_revised_tool_call(self):
        _, report = self.run_analysis()
        data = report['feedback_totals_by_branch']
        for branches in data.values():
            left, right = branches['L'], branches['R']
            self.assertEqual((left['checks'], right['checks']), (2, 6))
            self.assertEqual((right['rejected'], right['revised_and_rechecked']), (4, 4))
            self.assertEqual(left['checks_after_acceptance'] + right['checks_after_acceptance'], 0)
        self.assertEqual([data['P'][b]['tokens_including_shared_root'] for b in 'LR'], [603, 1039])
        # Returning the same invalid proposal must not count as a revision.
        rows = [r for r in self.rows if r['arm'] == 'P' and r['task'] == 'G' and r['branch'] == 'R']
        rows[0]['value'] = '3 0 4'
        rows[1]['incoming_feedback'] = 'z <= 2'
        _, edited = self.run_analysis()
        self.assertEqual(edited['feedback_paths']['P']['G_R']['revised_and_rechecked'], 1)

    def test_misaligned_feedback_fails(self):
        next(r for r in self.rows if r['incoming_feedback'] == 'y <= 1')['incoming_feedback'] = 'accepted'
        with self.assertRaisesRegex(ValueError, 'Feedback mismatch'):
            self.run_analysis()

    def test_external_candidate_check_is_a_separate_measure(self):
        _, report = self.run_analysis()
        hints = report['candidate_checks']
        self.assertEqual([hints[a]['more_tokens_with_false_candidate'] for a in 'MCP'], [3, 2, 4])
        self.assertEqual((hints['P']['mean_true_tokens'], hints['P']['mean_false_tokens']), (811.5, 1003))

    def test_equal_weight_changes_are_not_changes_in_totals(self):
        _, report = self.run_analysis()
        hints = report['candidate_checks']
        for a, equal, pooled, p in [('M', 29.248296, 17.033853, 0.625),
                                    ('C', -1.967972, -13.237519, 1.0),
                                    ('P', 19.83018, 23.598275, 0.125)]:
            self.assertEqual(hints[a]['equal_weight_change_pct'], equal)
            self.assertEqual(hints[a]['pooled_change_pct'], pooled)
            self.assertEqual(hints[a]['two_sided_sign_p'], p)
            self.assertEqual(hints[a]['pairs'], 4)
        self.assertEqual(hints['P']['total_true_tokens'], 3246)
        self.assertEqual(hints['P']['total_false_tokens'], 4012)

    def test_offset_and_geometric_weighting(self):
        # With the +1 offset the ratios are 2, 1/2, 1, 1. They cancel in log space.
        tokens = {'A2T': {'P': 0}, 'A2W': {'P': 1}, 'B2T': {'P': 99}, 'B2W': {'P': 49},
                  'E2T': {'P': 0}, 'E2W': {'P': 0}, 'F2T': {'P': 1}, 'F2W': {'P': 1}}
        result = candidate_effects(tokens, 'P')
        self.assertEqual(result['equal_weight_change_pct'], 0)
        self.assertEqual(result['pooled_change_pct'], -49)
        self.assertEqual(result['more_tokens_with_false_candidate'], 1)

    def test_feedback_shares_one_root_per_arm_and_task(self):
        _, report = self.run_analysis()
        self.assertEqual(report['ledger']['reported_reasoning_tokens'], 68034)
        for arm, paths in report['feedback_paths'].items():
            self.assertTrue(all(path['optimal'] for path in paths.values()))
            rows = [r for r in self.rows if r['arm'] == arm and r['task'] in ('G', 'H')]
            roots = [r for r in rows if r['branch'] == 'root']
            self.assertEqual(len(roots), 2)
            self.assertEqual(sum(p['tokens_including_shared_root'] for p in paths.values()),
                             sum(int(r['reasoning_tokens']) for r in rows + roots))


if __name__ == '__main__':
    unittest.main()
