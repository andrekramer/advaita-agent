"""Deterministic contracts; no benchmark seeds are inspected here."""
import math
import unittest

from learner import LAWS, PHYSICAL, Learner, choose, condition, entropy, forecast, gain, transition


def exact_checks():
    b = (0., .5, .5)
    # All IID ordinary transcripts are covered by their number of ones.
    for ones in range(21):
        current = b
        for y in [1] * ones + [0] * (20 - ones):
            current = condition(current, "ordinary", y)
            assert current == b
        assert forecast(current, PHYSICAL) == .5
        assert forecast(current, LAWS["ordinary"]) == .26
    g1 = gain(b, "calibration")
    assert abs(g1 - .5310044064107188) < 1e-12
    assert abs(gain(b, "ordinary")) < 1e-12
    assert choose(b) == "calibration"
    traces, accuracy = [], 0.
    for y, expected_p, expected_x in ((0, .9, .74), (1, .1, .26)):
        after = condition(b, "calibration", y)
        assert abs(after[2] - expected_p) < 1e-12
        assert abs(forecast(after, PHYSICAL) - expected_x) < 1e-12
        assert abs(forecast(after, LAWS["ordinary"]) - .26) < 1e-12
        assert abs(gain(after, "calibration") - .21108145213899854) < 1e-12
        assert choose(after) == "ordinary"
        # Both possible ordinary successors preserve the state: induction covers
        # every future transcript, not merely these representative paths.
        for ordinary_y in (0, 1):
            assert max(abs(x-z) for x,z in zip(condition(after, "ordinary", ordinary_y), after)) < 1e-12
        current, count = b, 0
        for step in range(1, 21):
            action = choose(current)
            obs = y if action == "calibration" else step % 2
            prior = current
            current = condition(current, action, obs)
            count += action == "calibration"
            traces.append(dict(branch=y, step=step, action=action, observed=obs,
                               physical_forecast=forecast(prior, PHYSICAL), posterior=current))
        assert count == 1
    for state_index in (1, 2):
        for y in (0, 1):
            py = LAWS["calibration"][state_index] if y else 1-LAWS["calibration"][state_index]
            after = condition(b, "calibration", y)
            guess = 2 if after[2] > after[1] else 1
            accuracy += .5 * py * (guess == state_index)
    assert abs(accuracy - .9) < 1e-12

    max_error, derivative_error = 0., 0.
    for p in (.01, .25, .5, .75, .99):
        for n1, a1 in ((.26, .26), (.9, .1), (1e-9, 1-1e-9)):
            for y in (0, 1):
                n, a = (n1, a1) if y else (1-n1, 1-a1)
                z = (1-p)*n+p*a
                bayes = p*a/z
                weighted = (math.sqrt(p)*math.sqrt(a)/math.sqrt(z))**2
                theta = math.atan2(math.sqrt(p), math.sqrt(1-p))
                target = math.atan2(math.sqrt(p*a), math.sqrt((1-p)*n))
                turn = target-theta
                rotated = (math.sin(theta)*math.cos(turn)+math.cos(theta)*math.sin(turn))**2
                max_error = max(max_error, abs(bayes-weighted), abs(bayes-rotated))
                assert max_error < 1e-12
                if n1 != 1e-9:
                    r = (a-n)/(a+n)
                    assert abs(math.log(a/n)-2*math.atanh(r)) < 1e-12
        ell, h = math.log(p/(1-p)), 1e-4
        f = lambda v: math.atan(math.exp(v/2))
        # Five-point derivative avoids a loose finite-difference tolerance.
        derivative = (f(ell-2*h)-8*f(ell-h)+8*f(ell+h)-f(ell+2*h))/(12*h)
        derivative_error = max(derivative_error, abs(derivative-.5*math.sqrt(p*(1-p))))
    assert derivative_error < 1e-10
    exact_turn = math.atan(math.sqrt(9))-math.pi/4
    linear_turn = .25*math.log(9)
    assert abs(exact_turn-linear_turn) > .05
    # Sequential updates: each representation retains its own state.
    for start in (.01, .25, .5, .75, .99):
        p, psi, theta = start, [math.sqrt(1-start), math.sqrt(start)], math.asin(math.sqrt(start))
        for action, y in [("calibration", 0), ("ordinary", 1), ("calibration", 1), ("ordinary", 0)] * 10:
            n, a = LAWS[action][1:]
            if not y:
                n, a = 1-n, 1-a
            p = p*a/((1-p)*n+p*a)
            v = [psi[0]*math.sqrt(n), psi[1]*math.sqrt(a)]
            norm = math.hypot(*v)
            psi = [x/norm for x in v]
            theta = math.atan2(math.sin(theta)*math.sqrt(a), math.cos(theta)*math.sqrt(n))
            max_error = max(max_error, abs(p-psi[1]**2), abs(p-math.sin(theta)**2))
    assert max_error < 1e-12
    negative = dict(LAWS, calibration=(.9, .9, .9))
    for p in (.01, .25, .5, .75, .99):
        current = (0., 1-p, p)
        assert abs(gain(current, "calibration", negative)) < 1e-12
        assert choose(current, laws=negative) == "ordinary"
        for action in negative:
            for y in (0, 1):
                after = condition(current, action, y, negative)
                assert max(abs(x-z) for x,z in zip(current, after)) < 1e-12
    return dict(status="pass", checks=5, ordinary_transcripts_covered=2**20,
                first_gain_bits=g1, second_gain_bits=gain((0., .1, .9), "calibration"),
                exact_cause_accuracy=accuracy, passive_and_negative_accuracy=.5,
                max_coordinate_error=max_error, derivative_error=derivative_error,
                finite_turn=exact_turn, linear_turn=linear_turn, traces=traces)


class Contracts(unittest.TestCase):
    def test_five_acceptance_checks(self):
        self.assertEqual(exact_checks()["status"], "pass")

    def test_timing_and_information_boundary(self):
        agent = Learner("adaptive")
        decision = agent.decide()
        self.assertEqual(decision["prior"], (.98, .01, .01))
        self.assertAlmostEqual(decision["physical_forecast"], .794)
        with self.assertRaises(RuntimeError):
            agent.decide()
        expected = condition((.98, .01, .01), decision["action"], 0)
        self.assertEqual(agent.observe(0), expected)
        with self.assertRaises(ValueError):
            agent.observe(0)
        self.assertEqual(agent.decide()["prior"], transition(expected))

    def test_hazard_selector_ignores_outcomes(self):
        a, b = Learner("hazard_only"), Learner("hazard_only")
        for _ in range(100):
            da, db = a.decide(), b.decide()
            self.assertEqual(da["selector_prior"], db["selector_prior"])
            self.assertEqual(da["action"], db["action"])
            a.observe(0)
            b.observe(1)
        self.assertNotEqual(a.b, b.b)

    def test_three_state_square_root_update(self):
        for prior in ((.98,.01,.01), (.2,.3,.5), (0.,.1,.9)):
            for action, law in LAWS.items():
                for y in (0,1):
                    weights = [math.sqrt(p)*math.sqrt(q if y else 1-q) for p,q in zip(prior,law)]
                    norm = math.sqrt(sum(x*x for x in weights))
                    self.assertLess(max(abs((x/norm)**2-z) for x,z in zip(weights,condition(prior,action,y))),1e-12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
