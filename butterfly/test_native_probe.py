"""Causal and numerical fixtures, using no declared pilot seed."""
import copy
import math
import unittest

import run_native_probe as run
import audit_native_probe as audit


def without_timing(result):
    result = copy.deepcopy(result)
    for key in ('choice_seconds','execution_seconds'):
        result.pop(key,None)
    return result


class NativeProbeContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = run.world(17,'single')
        cls.initial = run.acquire(cls.world['acquisition'])
        cls.active = run.run_policy('inspector',cls.initial,
            lambda t,c:cls.world['potential'][t-1][c],cls.world['schedules'])

    def test_paired_worlds_and_wrong_family(self):
        worlds = [run.world(17,k) for k in run.KINDS]
        for w in worlds:
            audit.world_audit(w)
            self.assertEqual(w['acquisition'],self.world['acquisition'])
            self.assertEqual(w['schedules'],self.world['schedules'])
        double = worlds[1]['truth']
        self.assertFalse(any(double==[run.probability(h,c) for c in range(8)] for h in range(9)))

    def test_independent_information_formula(self):
        native = run.DirectionStrengthLearner.restore(self.initial)
        side = run.companion(native,'inspector')
        for t,(c,y) in enumerate(((3,1),(3,1),(1,0),(7,1)),1):
            view = side.inspect()
            ws = [h['posterior_weight'] for h in view['hypotheses']]
            for f,value in zip(view['forecasts'],audit.information(ws)):
                self.assertAlmostEqual(f['expected_information_bits'],value,places=12)
            side.select(str(t),reason='fixture',probe_id=f'c{c}')
            side.record(str(t),outcome_id=f'fixture/{t}',outcome=y)

    def test_unchosen_labels_are_inaccessible(self):
        changed = copy.deepcopy(self.world['potential'])
        for event in self.active['events']:
            for c,r in enumerate(changed[event['tick']-1]):
                if c != event['cell']:
                    r['y'] = 1-r['y']
                    r['local'] = [1-y for y in r['local']]
        other = run.run_policy('inspector',self.initial,lambda t,c:changed[t-1][c],self.world['schedules'])
        self.assertEqual(without_timing(other),without_timing(self.active))

    def test_future_does_not_change_prefix(self):
        changed = copy.deepcopy(self.world['potential'])
        for table in changed[16:]:
            for r in table:
                r['y'] = 1-r['y']
        other = run.run_policy('inspector',self.initial,lambda t,c:changed[t-1][c],self.world['schedules'])
        self.assertEqual(other['events'][:16],self.active['events'][:16])

    def test_heldout_never_updates_either_learner(self):
        original = copy.deepcopy(self.active)
        a = run.evaluate(self.active,[[0]*256 for _ in range(8)],self.world['truth'])
        b = run.evaluate(self.active,[[1]*256 for _ in range(8)],self.world['truth'])
        self.assertEqual(self.active,original)
        self.assertNotEqual(a['64']['native_loss'],b['64']['native_loss'])
        for t in a:
            self.assertEqual(a[t]['native_probabilities'],b[t]['native_probabilities'])

    def test_native_forecast_not_replaced_by_mixture(self):
        metrics = run.evaluate(self.active,self.world['heldout'],self.world['truth'])
        self.assertNotEqual(metrics['64']['native_probabilities'],metrics['64']['mixture_probabilities'])
        native = run.DirectionStrengthLearner.restore(self.initial)
        for e in self.active['events']:
            native.observe(e['tick'],e['row'])
        self.assertEqual(native.checkpoint(),self.active['snapshots']['64']['native'])

    def test_all_arms_budget_and_independent_reconstruction(self):
        for seed,kind in ((19,'double'),(23,'null')):
            case = run.run_case(run.world(seed,kind))
            audit.case_audit(case)
            self.assertEqual(case['arms']['passive']['spent'],0)
            for arm in run.ARMS:
                self.assertLessEqual(case['arms'][arm]['spent'],64)
                if arm not in ('passive','inspector'):
                    self.assertEqual(case['arms'][arm]['spent'],64)

    def test_auditor_rejects_corrupt_choice_or_evidence(self):
        case = run.run_case(run.world(29,'single'))
        for field,value in (('row',None),('native_sha256','bad')):
            changed = copy.deepcopy(case)
            changed['arms']['fixed']['events'][0][field] = value
            with self.assertRaises(AssertionError):
                audit.case_audit(changed)

    def test_mixture_only_gain_cannot_pass_native_gates(self):
        cases = []
        for kind in run.KINDS:
            for seed in (31,37):
                arms = {}
                for arm in run.ARMS:
                    metrics = {str(t):dict(native_loss=1.,native_expected_loss=1.,native_brier=.25,
                        mixture_loss=0. if arm=='inspector' else 1.,max_posterior=1.,
                        spent=16 if arm=='inspector' else 64) for t in run.TIMES}
                    arms[arm] = dict(metrics=metrics,spent=16 if arm=='inspector' else 64,
                                     choice_seconds=0.,execution_seconds=0.,context_scores=0)
                cases.append(dict(world=dict(seed=seed,kind=kind),arms=arms))
        summary = run.summarize(cases)
        gates = audit.summary_audit(cases,summary)
        self.assertFalse(gates['useful_in_supplied_task'])
        for c in cases:
            c['arms']['inspector']['metrics']['64']['native_loss'] = .8
        summary = run.summarize(cases)
        self.assertTrue(audit.summary_audit(cases,summary)['useful_in_supplied_task'])


if __name__ == '__main__':
    unittest.main()
