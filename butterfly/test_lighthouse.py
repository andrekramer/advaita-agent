"""Deterministic contracts; no protocol seeds or pilot outcomes."""
import copy
import math
import unittest
from unittest.mock import patch

import run_lighthouse as run
import audit_lighthouse as audit


class LighthouseContracts(unittest.TestCase):
    def test_dictionary_code_and_inactive_slots(self):
        self.assertEqual(len(run.ATOMS), 65)
        self.assertEqual(run.code((), 'signed'), 3)
        self.assertEqual(run.code((1,2,3,4), 'signed'), 31)
        self.assertEqual(run.code((), 'fixed_four'), 31)
        self.assertEqual(run.predict((), 21), 0)
        self.assertTrue(all(len(m) <= 1 for m in run.menu((1,), 1)))
        self.assertIn((), run.menu((1,), 1))
        for m in run.menu((1,2,3,4)):
            self.assertEqual(tuple(sorted(set(m))), m)
            self.assertLessEqual(len(m), 4)
            self.assertLessEqual(len(set(m)-{1,2,3,4}), 1)
            self.assertLessEqual(len({1,2,3,4}-set(m)), 1)

    def test_fresh_admission_threshold(self):
        gain, net, accepted = run.admit(20*run.FACTOR, 0, 7)
        self.assertAlmostEqual(net, 13)
        self.assertTrue(accepted)
        self.assertFalse(run.admit(0, 0, -7)[2])
        self.assertFalse(run.admit(0, 100, -7)[2])

    def test_signed_and_direct_rank_equivalence(self):
        for end in (128, 192, 256):
            ys = [int(t % 3 == 1)+int(t % 7 == 2)+.1*math.sin(t*1.17)
                  for t in range(end-127, end+1)]
            for m in ((), (0,), (5,16), (1,8,15,30)):
                a = run.propose('signed', m, ys, end, 7)
                b = run.propose('ordinary', m, ys, end, 7)
                self.assertEqual(a[:2], b[:2])

    def test_deletion_and_retiming_candidates(self):
        old = run.ATOMS.index((5, 0))
        new = run.ATOMS.index((5, 1))
        candidate, _, _ = run.propose('signed', (old,), [0.]*128, 128, 7)
        self.assertEqual(candidate, ())
        ys = [int(t % 5 == 1) for t in range(1,129)]
        self.assertEqual(run.propose('signed', (old,), ys, 128, 7)[0], (new,))
        # Nonnegative residuals cannot support the same deletion.
        self.assertNotEqual(run.propose('unsigned', (old,), [0.]*128, 128, 7)[0], ())

    def test_no_candidate_is_deployed_before_validation(self):
        ys = [int(t % 3 == 0) for t in range(1,2049)]
        result = run.trajectory('signed', ys, 7)
        self.assertEqual(result['predictions'][:192], '0'*192)
        self.assertEqual(len(result['events']), 30)
        self.assertEqual(result['events'][0]['decided_at'], 192)
        self.assertTrue(result['events'][0]['accepted'])

    def test_prefix_causality_and_matched_worlds(self):
        worlds = [run.make_world(7, h) for h in ('growth_retire', 'occlusion')]
        self.assertEqual(worlds[0]['observations'][:1664], worlds[1]['observations'][:1664])
        a, b = [run.trajectory('signed', w['observations'], 7) for w in worlds]
        self.assertEqual(a['predictions'][:1664], b['predictions'][:1664])
        self.assertEqual([e for e in a['events'] if e['decided_at'] <= 1664],
                         [e for e in b['events'] if e['decided_at'] <= 1664])

    def test_heldout_isolation(self):
        world = run.make_world(9, 'growth_retire')
        changed = copy.deepcopy(world)
        changed['heldout'] = [y+20 for y in changed['heldout']]
        with patch.object(run, 'make_world', return_value=world):
            a = run.run_case(9, 'growth_retire')
        with patch.object(run, 'make_world', return_value=changed):
            b = run.run_case(9, 'growth_retire')
        for name in run.ARMS:
            for key in ('events', 'terminal', 'predictions', 'windows', 'structure'):
                self.assertEqual(a['arms'][name][key], b['arms'][name][key])
            self.assertNotEqual(a['arms'][name]['test'], b['arms'][name]['test'])

    def test_independent_replay_fixture(self):
        case = run.run_case(11, 'occlusion')
        audit.check(case['world'], audit.world(11, 'occlusion'))
        for name in run.ARMS:
            audit.audit_arm(name, case['arms'][name], case)


if __name__ == '__main__':
    unittest.main()
