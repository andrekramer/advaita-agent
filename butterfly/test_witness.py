"""Contract fixtures only; no pilot seed or empirical outcome is used."""
import math
import unittest

import run_witness as experiment


class WitnessContracts(unittest.TestCase):
    def test_prior_and_preupdate(self):
        bank = experiment.Evidence(64)
        bank.advance()
        self.assertEqual(bank.predict(), .5)
        bank.update(1)
        self.assertAlmostEqual(bank.predict(), 2/3)
        bank.advance()
        d = 2**(-1/64)
        self.assertAlmostEqual(bank.predict(), (1+d)/(2+d))

    def test_unvisited_phase_decays(self):
        bank = experiment.Evidence(64, 7)
        bank.update(1, 6)
        for _ in range(64):
            bank.advance()
        self.assertAlmostEqual(bank.counts[6][1], .5)
        self.assertEqual(bank.predict(0), .5)

    def test_butterfly_and_agreed_surprise(self):
        for a, n in ((.01, .01), (.1, .9), (.8, .2), (.9, .89)):
            r = (a-n)/(a+n)
            self.assertAlmostEqual(math.log2(a/n), math.log2((1+r)/(1-r)))
        self.assertGreater(experiment.loss(.01, 1), 6)

    def test_even_gap_alias(self):
        for gap in (2, 4, 6):
            self.assertEqual(experiment.likelihood(.1, gap), experiment.likelihood(.9, gap))
        self.assertAlmostEqual(experiment.likelihood(.1, 2), .82)
        for q in (.01, .5, .99):
            for y in (0, 1):
                self.assertEqual(experiment.observe_gap(q, 2, y)[1], q)

    def test_probe_updates_and_information(self):
        self.assertAlmostEqual(experiment.observe_gap(.5, 1, 1)[1], .9)
        self.assertAlmostEqual(experiment.observe_gap(.5, 1, 0)[1], .1)
        self.assertAlmostEqual(experiment.information(.5), .5310044064107189)
        self.assertAlmostEqual(experiment.information(1), 0)
        self.assertEqual(experiment.choose_gap('adaptive', 0, .5, 0, []), 1)
        self.assertEqual(experiment.choose_gap('adaptive', 0, .5, 8, []), 2)
        self.assertEqual(experiment.choose_gap('disagreement', 0, .5, 0, []), 2)

    def test_heldout_never_changes_acquisition(self):
        path = ([0, 0, 1, 0, 1, 1, 0]*19)[:129]
        for policy in experiment.POLICIES:
            a = experiment.observer_arm(policy, path, [0]*256, list(range(8)))
            b = experiment.observer_arm(policy, path, [1]*256, list(range(8)))
            self.assertEqual(a['records'], b['records'])
            self.assertEqual(a['q'], b['q'])
            self.assertEqual(len(a['records']), 64)
            self.assertLessEqual(a['elapsed'], 128)
            self.assertLessEqual(a['probes'], 32 if policy == 'one_only' else 8)

    def test_future_path_never_changes_prefix(self):
        path = [i % 2 for i in range(129)]
        modified = path[:90]+[1-x for x in path[90:]]
        for policy in experiment.POLICIES:
            a = experiment.observer_arm(policy, path, [0]*256, list(range(8)))
            b = experiment.observer_arm(policy, modified, [0]*256, list(range(8)))
            prefix_a = [r for r in a['records'] if r['time'] < 90]
            prefix_b = [r for r in b['records'] if r['time'] < 90]
            self.assertEqual(prefix_a, prefix_b)


if __name__ == '__main__':
    unittest.main()
