"""Synthetic checks only; these tests do not inspect the experiment seed."""
import math
import unittest

from model import Planner, FinalLearner, exact_value, binary_entropy
from learner import Learner
from metrics import score


class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner=Planner()

    def test_interpolation_preserves_affine_functions(self):
        p=self.planner
        table=[3*b[0]+5*b[1]-2*b[2] for b in p.beliefs]
        for b in ((1.,0.,0.),(0.,1.,0.),(0.,0.,1.),(.19,.331,.479),(.001,.4991,.4999),(0.,.333,.667)):
            stencil=p.stencil(b)
            self.assertAlmostEqual(sum(w for _,w in stencil),1.)
            self.assertTrue(all(w>=0 for _,w in stencil))
            self.assertAlmostEqual(sum(w*table[i] for i,w in stencil),3*b[0]+5*b[1]-2*b[2],places=12)

    def test_terminal_cost_and_known_world(self):
        for b in ((1.,0.,0.),(0.,.5,.5),(0.,.1,.9)):
            ordinary,calibration=self.planner.action_values(b,1)
            self.assertEqual(ordinary,0.)
            self.assertEqual(calibration,.25)
        for b in ((0.,1.,0.),(0.,0.,1.)):
            for horizon in (1,4,10):
                self.assertAlmostEqual(self.planner.continuation(b,horizon),horizon*binary_entropy(.2),places=11)
                a,c=self.planner.action_values(b,horizon)
                self.assertAlmostEqual(c-a,.25,places=11)

    def test_exact_small_horizons(self):
        errors=[]
        for b in ((.98,.01,.01),(.2,.3,.5),(0.,.5,.5),(0.,.1,.9),(.003,.073,.924)):
            for horizon in (1,2,3,4):
                exact=exact_value(b,horizon)
                approx=binary_entropy(.8-.6*b[1])+min(self.planner.action_values(b,horizon))
                errors.append(abs(exact-approx))
        self.assertLess(max(errors),.002)
        print(f"Maximum small-horizon error against exhaustive planning: {max(errors):.8f}")

    def test_baseline_matches_original_and_gap(self):
        old=Learner("adaptive")
        new=FinalLearner("adaptive",self.planner)
        recheck=FinalLearner("adaptive_recheck",self.planner)
        for step in range(1,101):
            a,b=old.decide(),new.decide()
            self.assertEqual(a["action"],b["action"])
            self.assertEqual(a["prior"],b["prior"])
            y=int(step%7!=0)
            self.assertEqual(old.observe(y),new.observe(y))
            d=recheck.decide()
            if step-d["last_calibration"]>=10:
                self.assertEqual(d["action"],"calibration")
            recheck.observe(y)

    def test_snapshot_and_pending_observation(self):
        a=FinalLearner("adaptive",self.planner,belief=(.003,.073,.924),step=50,last_calibration=45)
        d=a.decide()
        self.assertEqual(d["step"],51)
        with self.assertRaises(RuntimeError):a.decide()
        a.observe(1)
        with self.assertRaises(ValueError):a.observe(1)
        end=FinalLearner("future_value",self.planner,step=99,belief=(0.,.5,.5))
        self.assertEqual(end.decide()["action"],"ordinary")

    def test_recovery_requires_three_consecutive_steps(self):
        probabilities=[.95,.8,.91,.92,.93]
        traces=[dict(physical_forecast=.5,action="ordinary",posterior=(0.,p,1-p)) for p in probabilities]
        world=[dict(held_out=1,state="W")]*5
        result=score(traces,world,recovery=True)
        self.assertEqual(result["recovered"],1.)
        self.assertEqual(result["recovery_latency_capped"],5)
        self.assertEqual(score(traces[:-1],world[:-1],recovery=True)["recovered"],0.)


if __name__=="__main__":
    unittest.main(verbosity=2)
