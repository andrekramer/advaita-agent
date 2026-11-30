"""Deterministic viewpoint fixtures; no declared pilot seeds are used."""
import copy
import math
import unittest

import run_viewpoint as run
import audit_viewpoint as audit


class ViewpointContracts(unittest.TestCase):
    atoms = [(4,0),(6,1)]

    def observations(self,kind='separated'):
        noise=[[.03*math.sin(i*1.31+v) for v in range(3)] for i in range(256)]
        return run.potential_world(self.atoms,kind,0,noise,2049)[0]

    def test_base_and_colocation_identity(self):
        for t in range(2049,2305):
            common=run.physical_means(self.atoms,'single',0,t)
            separate=run.physical_means(self.atoms,'separated',0,t)
            self.assertEqual(common[0],separate[0])
            self.assertEqual(common,run.physical_means(self.atoms,'colocated',0,t))
            mus=run.means_for(self.atoms,t,0)
            self.assertEqual(run.update(run.PRIOR,mus,123.4),run.PRIOR)

    def test_information_quadrature_and_side_symmetry(self):
        for logw in (run.PRIOR,tuple(math.log(x) for x in (.01,.19,.3,.5))):
            for mus in ((2,0,1,1),(1,0,1,0),(0,0,0,0)):
                for target in ('joint','class'):
                    coarse=run.information(logw,mus,target)
                    fine=run.information(logw,mus,target,.0125)
                    self.assertAlmostEqual(coarse,fine,places=7)
                    self.assertAlmostEqual(coarse,audit.info(logw,mus,target),places=7)
                    self.assertGreaterEqual(coarse,0)
        logw=tuple(math.log(x) for x in (.01,.19,.3,.5))
        for t in range(2049,2073):
            for target in ('joint','class'):
                a=run.information(logw,run.means_for(self.atoms,t,1),target)
                b=run.information(logw,run.means_for(self.atoms,t,2),target)
                self.assertAlmostEqual(a,b,places=10)

    def test_assignment_information_precedes_class_information(self):
        first=(1,0,1,0)
        self.assertGreater(run.information(run.PRIOR,first,'joint'),.9)
        self.assertAlmostEqual(run.information(run.PRIOR,first,'class'),0)
        posterior=run.update(run.PRIOR,first,1.)
        self.assertAlmostEqual(run.class_probability(posterior),.5)
        second=(1,0,0,1)
        self.assertGreater(run.information(posterior,second,'class'),.9)
        final=run.update(posterior,second,0.)
        self.assertGreater(run.class_probability(final),.99)

    def test_mixture_scoring_not_mean_gaussian(self):
        mu,nll=run.forecast(run.PRIOR,(2,0,1,1),1.)
        self.assertEqual(mu,1.)
        naive=-run.LOG_NORMALIZER/run.LN2
        self.assertGreater(nll-naive,.8)

    def test_query_budgets_and_myopic_trap(self):
        observed=self.observations()
        random={i:1+i%2 for i in range(8)}
        for name in run.ARMS:
            result=run.policy_run(name,self.atoms,observed,random)
            self.assertEqual(len(result['records']),256)
            self.assertLessEqual(result['probes'],256 if name=='alternating_all' else 8)
            if name=='adaptive_class':
                self.assertEqual(result['probes'],0)
                self.assertEqual(result['probability_separated'],.5)
            if name=='adaptive_joint':
                self.assertGreater(result['probability_separated'],.99)
                self.assertLess(result['probes'],8)

    def test_hidden_view_isolation(self):
        observed=self.observations()
        first=run.policy_run('adaptive_joint',self.atoms,observed,{})
        modified=copy.deepcopy(observed)
        for i,row in enumerate(first['records']):
            for v in range(3):
                if v!=row['view']:
                    modified[i][v]+=100
        second=run.policy_run('adaptive_joint',self.atoms,modified,{})
        self.assertEqual(first,second)

    def test_future_and_heldout_isolation(self):
        observed=self.observations()
        a=run.policy_run('adaptive_joint',self.atoms,observed,{})
        modified=copy.deepcopy(observed)
        modified[100:]=[[y+10 for y in row] for row in modified[100:]]
        b=run.policy_run('adaptive_joint',self.atoms,modified,{})
        self.assertEqual(a['records'][:100],b['records'][:100])
        before=copy.deepcopy(a)
        zeros=[[0.]*3 for _ in range(256)]
        ones=[[1.]*3 for _ in range(256)]
        run.evaluate(a,self.atoms,zeros,zeros,'separated')
        run.evaluate(a,self.atoms,ones,ones,'separated')
        self.assertEqual(a,before)

    def test_failed_acquisition_fallback(self):
        result=run.policy_run('adaptive_joint',self.atoms[:1],self.observations(),{})
        self.assertFalse(result['valid_acquisition'])
        self.assertEqual(result['probability_separated'],.5)
        self.assertEqual(result['probes'],0)
        self.assertTrue(all(math.isfinite(r['logloss']) for r in result['records']))

    def test_independent_end_to_end_fixture(self):
        for seed,stratum in ((17,'overlap'),(19,'disjoint')):
            case=run.run_case(seed,stratum)
            audit.case_audit(case)


if __name__=='__main__':
    unittest.main()
