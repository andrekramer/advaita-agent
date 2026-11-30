"""Optional companion contracts, using self-contained deterministic native fixtures."""
import copy
import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from advaita.direction_strength import DirectionStrengthLearner
from advaita.memory_control import fit_local
from advaita.proposals import ProposalInspector
from advaita.structural import StructuralLearner

ROW = dict(x=[0, 0], a=0, local=[0, 1], y=1)


def native():
    core = StructuralLearner([3, 5], 7)
    core.train_upper([], [])
    return DirectionStrengthLearner(core)


def config():
    return dict(hypotheses=[
        dict(id='low', explanation='Outcome zero favored', prior=1., probabilities={'signal': .1, 'uninformative': .5}),
        dict(id='high', explanation='Outcome one favored', prior=1., probabilities={'signal': .9, 'uninformative': .5})],
        probes=[dict(id='signal', question='Which pole is favored?', channel=0, x=[0, 0], action=0, cost=1),
                dict(id='uninformative', question='Shared forecast control', channel=2, x=[0, 0], action=0, cost=1)],
        history_ids=['training/0'], assumptions=['Supplied alternatives remain valid until the next review.'],
        budget=3, through_tick=64)


class ProposalContracts(unittest.TestCase):
    def setUp(self):
        self.native = native()
        self.inspector = ProposalInspector(self.native, **config())

    def test_analytic_information_update_and_ratio(self):
        view = self.inspector.inspect()
        self.assertEqual(view['proposal']['probe_id'], 'signal')
        self.assertAlmostEqual(view['proposal']['expected_information_bits'], .5310044064107189)
        saved = self.native.checkpoint()
        self.inspector.select('request/1', reason='fixture')
        record = self.inspector.record('request/1', outcome_id='new/1', outcome=1)
        weights = {h['id']: h['posterior_weight'] for h in self.inspector.inspect()['hypotheses']}
        self.assertAlmostEqual(weights['high'], .9)
        self.assertAlmostEqual(record['mixture_logloss_bits'], 1.)
        self.assertAlmostEqual(record['posterior_kl_bits'], .5310044064107189)
        pair = record['pairwise_observed_comparisons'][0]
        r = pair['ratio']
        self.assertAlmostEqual(pair['log_likelihood_gain_bits'], math.log2((1+r)/(1-r)))
        self.assertEqual(self.native.checkpoint(), saved)

    def test_inspection_and_returned_data_are_detached(self):
        before_native, before = self.native.checkpoint(), self.inspector.checkpoint()
        for _ in range(3):
            view = self.inspector.inspect()
            view['hypotheses'][0]['probabilities']['signal'] = .8
            view['forecasts'][0]['native']['binding']['members'].clear()
            view['assumptions'].clear()
        self.assertEqual(before, self.inspector.checkpoint())
        self.assertEqual(before_native, self.native.checkpoint())
        cfg = config()
        other = ProposalInspector(self.native, **cfg)
        cfg['hypotheses'][0]['probabilities']['signal'] = .8
        cfg['probes'][0]['x'][0] = 3
        self.assertEqual(before, other.checkpoint())

    def test_invalid_inputs_reject_without_mutation(self):
        for mutate in (
            lambda c: c.update(budget=True), lambda c: c.update(through_tick=-1),
            lambda c: c.update(minimum_gain_bits=float('nan')),
            lambda c: c['probes'][0].update(cost=0),
            lambda c: c['hypotheses'][0].update(prior=0),
            lambda c: c['hypotheses'][0]['probabilities'].update(signal=1.),
            lambda c: c['hypotheses'][0]['probabilities'].update(signal=float('nan')),
            lambda c: c['hypotheses'][0]['probabilities'].pop('signal'),
            lambda c: c.update(history_ids=['repeat', 'repeat']),
        ):
            cfg = config()
            mutate(cfg)
            before = self.native.checkpoint()
            with self.assertRaises(ValueError):
                ProposalInspector(self.native, **cfg)
            self.assertEqual(before, self.native.checkpoint())
        for call in (
            lambda: self.inspector.select('bad', reason='x', probe_id='missing'),
            lambda: self.inspector.record('missing', outcome_id='new', outcome=0),
            lambda: self.inspector.cancel('missing', cost_incurred=False, reason='x'),
        ):
            before = self.inspector.checkpoint()
            with self.assertRaises(ValueError):
                call()
            self.assertEqual(before, self.inspector.checkpoint())

    def test_budget_reservation_cancellation_and_exhaustion(self):
        cfg = config()
        cfg['budget'] = 1
        side = ProposalInspector(self.native, **cfg)
        event = side.select('a', reason='fixture')
        event['cost'] = 99
        self.assertEqual(side.inspect()['budget'], dict(total=1, spent=0, reserved=1, remaining=0))
        self.assertIsNone(side.inspect()['proposal'])
        with self.assertRaises(ValueError):
            side.select('b', reason='still pending')
        side.cancel('a', cost_incurred=False, reason='Not performed')
        self.assertEqual(side.inspect()['budget']['remaining'], 1)
        side.select('b', reason='fixture')
        side.cancel('b', cost_incurred=True, reason='Reading unavailable after execution')
        self.assertEqual(side.inspect()['budget']['spent'], 1)
        with self.assertRaises(ValueError):
            side.select('c', reason='over budget', probe_id='signal')

    def test_duplicate_evidence_and_deliveries_are_atomic(self):
        side = self.inspector
        side.select('a', reason='fixture')
        before = side.checkpoint()
        for identity, outcome in (('training/0', 0), ('fresh', True), ('fresh', 2)):
            with self.assertRaises(ValueError):
                side.record('a', outcome_id=identity, outcome=outcome)
            self.assertEqual(before, side.checkpoint())
        side.record('a', outcome_id='fresh', outcome=1)
        before = side.checkpoint()
        with self.assertRaises(ValueError):
            side.record('a', outcome_id='again', outcome=1)
        self.assertEqual(before, side.checkpoint())
        side.select('b', reason='fixture')
        before = side.checkpoint()
        with self.assertRaises(ValueError):
            side.record('b', outcome_id='fresh', outcome=0)
        self.assertEqual(before, side.checkpoint())

    def test_meaning_change_discards_result_but_accounts_cost(self):
        side = self.inspector
        side.select('a', reason='fixture')
        before_weights = side.inspect()['hypotheses']
        engine = self.native._engine
        engine.locals[0] = fit_local([0, 0, 1, 1], engine.combined(0))
        self.assertEqual(side.inspect()['status'], 'meaning_changed')
        frozen = self.native.checkpoint()
        record = side.record('a', outcome_id='late', outcome=1)
        self.assertFalse(record['used_for_update'])
        self.assertEqual(side.inspect()['hypotheses'], before_weights)
        self.assertEqual(side.inspect()['budget']['spent'], 1)
        self.assertEqual(frozen, self.native.checkpoint())

    def test_equivalent_numeric_group_renaming_keeps_binding(self):
        engine = self.native._engine
        engine.locals[0] = fit_local([0, 0, 1, 1], engine.combined(0))
        cfg = config()
        side = ProposalInspector(self.native, **cfg)
        engine.locals[0] = fit_local([7, 7, 3, 3], engine.combined(0))
        self.assertEqual(side.inspect()['status'], 'ready')

    def test_review_boundary_requires_explicit_rebinding(self):
        self.native.observe(1, ROW)
        self.native.review(1, [copy.deepcopy(ROW) for _ in range(8)])
        self.assertNotEqual(self.inspector.inspect()['status'], 'ready')
        with self.assertRaises(ValueError):
            self.inspector.select('a', reason='stale')
        fresh = ProposalInspector(self.native, **config())
        self.assertEqual(fresh.inspect()['status'], 'ready')
        self.native.observe(2, ROW)
        self.native.review(2, [copy.deepcopy(ROW) for _ in range(8)])
        self.assertNotEqual(fresh.inspect()['status'], 'ready')
        self.assertNotEqual(self.inspector.inspect()['status'], 'ready')

    def test_expiry_and_explicit_close(self):
        cfg = config()
        cfg['through_tick'] = 0
        side = ProposalInspector(self.native, **cfg)
        side.select('a', reason='fixture')
        self.native.observe(1, None)
        self.assertEqual(side.inspect()['status'], 'expired')
        self.assertFalse(side.record('a', outcome_id='late', outcome=1)['used_for_update'])
        self.inspector.close('Caller retires hypotheses')
        self.assertEqual(self.inspector.inspect()['status'], 'closed')

    def test_assessment_is_separate_and_can_be_negative(self):
        side = self.inspector
        side.select('a', reason='fixture')
        side.record('a', outcome_id='new', outcome=1)
        weights = side.inspect()['hypotheses']
        native_state = self.native.checkpoint()
        result = side.assess('a', task='Opposite held-out outcome', observations=[
            dict(id='test/0', probe_id='signal', outcome=0)])
        self.assertLess(result['predictive_gain_bits'], 0)
        self.assertEqual(weights, side.inspect()['hypotheses'])
        self.assertEqual(native_state, self.native.checkpoint())
        with self.assertRaises(ValueError):
            side.assess('a', task='Repeated assessment', observations=[dict(id='test/1', probe_id='signal', outcome=1)])
        side.select('b', reason='fixture')
        before = side.checkpoint()
        with self.assertRaises(ValueError):
            side.record('b', outcome_id='test/0', outcome=0)
        self.assertEqual(before, side.checkpoint())

    def test_assessment_cannot_reuse_training_or_update_labels(self):
        side = self.inspector
        side.select('a', reason='fixture')
        side.record('a', outcome_id='new', outcome=1)
        for ids in (['training/0'], ['new'], ['held', 'held']):
            before = side.checkpoint()
            with self.assertRaises(ValueError):
                side.assess('a', task='Must be held out', observations=[
                    dict(id=i, probe_id='signal', outcome=1) for i in ids])
            self.assertEqual(before, side.checkpoint())

    def test_restart_with_pending_request_and_exact_native_pair(self):
        side = self.inspector
        side.select('pending', reason='fixture')
        native_bytes, companion_bytes = self.native.checkpoint(), side.checkpoint()
        twin = DirectionStrengthLearner.restore(native_bytes)
        other = ProposalInspector.restore(twin, companion_bytes)
        self.assertEqual(other.checkpoint(), companion_bytes)
        self.assertEqual(side.record('pending', outcome_id='new', outcome=1),
                         other.record('pending', outcome_id='new', outcome=1))
        self.assertEqual(side.checkpoint(), other.checkpoint())
        self.native.observe(1, ROW)
        with self.assertRaises(ValueError):
            ProposalInspector.restore(self.native, companion_bytes)

    def test_abstention_and_explicit_uninformative_choice(self):
        cfg = config()
        cfg['minimum_gain_bits'] = 1
        side = ProposalInspector(self.native, **cfg)
        self.assertIsNone(side.inspect()['proposal'])
        with self.assertRaises(ValueError):
            side.select('a', reason='No recommendation')
        side.select('a', reason='Caller control observation', probe_id='uninformative')
        event = side.record('a', outcome_id='control', outcome=1)
        self.assertAlmostEqual(event['posterior_kl_bits'], 0)

    def test_extreme_priors_remain_serializable(self):
        cfg = config()
        cfg['hypotheses'][0]['prior'] = 1e-300
        cfg['hypotheses'][1]['prior'] = 1e300
        side = ProposalInspector(self.native, **cfg)
        side.select('a', probe_id='signal', reason='Explicit query')
        side.record('a', outcome_id='contrary', outcome=0)
        serialized = side.checkpoint()
        self.assertEqual(ProposalInspector.restore(self.native, serialized).checkpoint(), serialized)

    def test_recommendation_accounts_for_cost(self):
        cfg = config()
        cfg['probes'][0]['cost'] = 3
        cfg['hypotheses'][0]['probabilities']['uninformative'] = .2
        cfg['hypotheses'][1]['probabilities']['uninformative'] = .8
        side = ProposalInspector(self.native, **cfg)
        view = side.inspect()
        by_id = {f['probe']['id']: f for f in view['forecasts']}
        self.assertGreater(by_id['signal']['expected_information_bits'],
                           by_id['uninformative']['expected_information_bits'])
        self.assertEqual(view['proposal']['probe_id'], 'uninformative')

    def test_assessment_attributes_the_requested_update(self):
        side = self.inspector
        side.select('first', reason='fixture')
        side.record('first', outcome_id='new/1', outcome=1)
        side.select('second', reason='fixture')
        side.record('second', outcome_id='new/2', outcome=0)
        weights = side.inspect()['hypotheses']
        result = side.assess('first', task='Score the first update after a later reversal',
                            observations=[dict(id='held/1', probe_id='signal', outcome=1)])
        self.assertAlmostEqual(result['observations'][0]['before_probability'], .5)
        self.assertAlmostEqual(result['observations'][0]['after_probability'], .82)
        self.assertEqual(weights, side.inspect()['hypotheses'])


if __name__ == '__main__':
    unittest.main()
