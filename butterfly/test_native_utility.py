"""Prospective utility fixtures; none uses a declared evaluation seed."""
import copy
import math
import unittest

import run_native_utility as run
import audit_native_utility as audit


def untimed(value):
    value = copy.deepcopy(value)
    value.pop('choice_seconds',None)
    value.pop('execution_seconds',None)
    return value


class UtilityContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = run.world(43,'double')
        cls.initial = run.base.acquire(cls.world['acquisition'])
        cls.trace = run.run_policy('utility_mixture',cls.initial,
            lambda t,c:cls.world['potential'][t-1][c],cls.world['schedules'])

    def test_projection_matches_cloned_native_updates(self):
        for t in ('0','16','64'):
            checkpoint = self.trace['snapshots'][t]['native']
            native = run.base.DirectionStrengthLearner.restore(checkpoint)
            for c in range(8):
                ps = run.projection(native.inspect_cell(2,[c//2,0],c%2))
                for i,y in enumerate((None,0,1)):
                    twin = run.base.DirectionStrengthLearner.restore(checkpoint)
                    twin.observe(twin.tick+1,None if y is None else run.base.row(c,[0,0],y))
                    self.assertAlmostEqual(ps[i],twin.predict([c//2,0],c%2)['active'][2],places=13)
            self.assertEqual(native.checkpoint(),checkpoint)

    def test_second_moment_changes_value_of_learning(self):
        projection = [.5,1/3,2/3]
        self.assertLess(run.utility(projection,(.5,.25)),0)
        self.assertGreater(run.utility(projection,(.5,1/3)),0)

    def test_model_evidence_and_rejection_of_wrong_family(self):
        observer = run.Observer()
        scores = [0.]*9
        for c in [0,1]*10:
            observer.update(c,1,audit.old.weights(scores))
            for h in range(9):
                scores[h] += math.log(.9 if h==c+1 else .1)
            audit.old.close(observer.state(),audit.state(observer.counts,scores))
            for model in ('closed','open','mixture'):
                audit.old.close(observer.moments(audit.old.weights(scores),model),
                                audit.moments(observer.counts,scores,model))
        self.assertLess(observer.closed_weight(),.01)
        self.assertEqual(observer.counts[2:],[ [0,0] for _ in range(6)])

    def test_coverage_floor_and_fixed_budget(self):
        order = self.world['schedules']['fixed'][:8]
        cover = [run.coverage_cell(t,order) for t in range(1,65)]
        self.assertEqual(sum(c is not None for c in cover),28)
        self.assertTrue(all(cover.count(c)>=3 for c in range(8)))
        self.assertEqual(self.trace['spent'],64)
        self.assertTrue(all(n>=3 for s,n in self.trace['snapshots']['64']['observer']['counts']))

    def test_unchosen_and_future_labels_do_not_leak(self):
        altered = copy.deepcopy(self.world['potential'])
        for e in self.trace['events']:
            for c,row in enumerate(altered[e['tick']-1]):
                if c!=e['cell']:
                    row['y'] = 1-row['y']
        other = run.run_policy('utility_mixture',self.initial,lambda t,c:altered[t-1][c],self.world['schedules'])
        self.assertEqual(untimed(other),untimed(self.trace))
        for batch in altered[16:]:
            for row in batch:
                row['y'] = 1-row['y']
        later = run.run_policy('utility_mixture',self.initial,lambda t,c:altered[t-1][c],self.world['schedules'])
        self.assertEqual(later['events'][:16],self.trace['events'][:16])

    def test_heldout_and_observer_do_not_replace_native_predictions(self):
        frozen = copy.deepcopy(self.trace)
        a = run.evaluate(self.trace,[[0]*256 for _ in range(8)],self.world['truth'])
        b = run.evaluate(self.trace,[[1]*256 for _ in range(8)],self.world['truth'])
        self.assertEqual(self.trace,frozen)
        self.assertNotEqual(a['64']['native_loss'],b['64']['native_loss'])
        self.assertEqual(a['64']['native_probabilities'],b['64']['native_probabilities'])
        self.assertNotEqual(a['64']['native_probabilities'],a['64']['mixture_probabilities'])

    def test_independent_all_arm_replay_and_graded_world(self):
        for seed,kind in ((47,'graded'),(53,'single')):
            case = run.run_case(run.world(seed,kind))
            audit.case_audit(case)
            self.assertTrue(all(t['spent']==64 for t in case['arms'].values()))
            if kind=='graded':
                self.assertEqual(case['world']['truth'].count(.55),2)

    def test_auditor_rejects_changed_model_or_utility(self):
        case = run.run_case(run.world(59,'null'))
        for key in ('observer','decision'):
            changed = copy.deepcopy(case)
            changed['arms']['utility_mixture']['events'][0][key]['closed_weight'] = .123
            with self.assertRaises(AssertionError):
                audit.case_audit(changed)

    def test_attribution_is_separate_from_native_usefulness(self):
        cases = []
        for kind in run.KINDS:
            for seed in (61,67):
                arms = {}
                for arm in run.ARMS:
                    loss = .8 if arm.startswith('utility') else 1.
                    metrics = {str(t):dict(native_loss=loss,native_expected_loss=loss,native_brier=.25,
                        mixture_loss=1.,max_posterior=1.,spent=64,closed_model_weight=.5,
                        open_observer_loss=1.,mixture_observer_loss=1.) for t in run.base.TIMES}
                    arms[arm] = dict(metrics=metrics,choice_seconds=0.,execution_seconds=0.)
                cases.append(dict(world=dict(seed=seed,kind=kind),arms=arms))
        summary = run.summarize(cases)
        gates = audit.summary_audit(cases,summary)
        self.assertTrue(gates['useful_in_supplied_tasks'])
        self.assertFalse(gates['hypothesis_added_value'])
        for case in cases:
            case['arms']['utility_open']['metrics']['64']['native_loss'] = .82
        self.assertTrue(audit.summary_audit(cases,run.summarize(cases))['hypothesis_added_value'])


if __name__=='__main__':
    unittest.main()
