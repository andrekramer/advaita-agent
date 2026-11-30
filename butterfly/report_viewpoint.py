"""Post-run viewpoint report and diagnostics; frozen outcomes remain unchanged."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def ci_text(ci):
    return f"{ci['mean']:.6f} [{ci['lower']:.6f}, {ci['upper']:.6f}]"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'results'/'viewpoint-v1')
    args=parser.parse_args()
    out=args.out
    audit=json.loads((out/'audit.json').read_text())
    assert audit['passed']
    for name,digest in audit['verified_artifacts'].items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==digest,name
    manifest=json.loads((out/'manifest.json').read_text())
    for name,digest in manifest['sources'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    summary=json.loads((out/'summary.json').read_text())
    with gzip.open(out/'cases.jsonl.gz','rt') as stream:
        cases=[json.loads(line) for line in stream]
    diagnostics={}
    for stratum in ('overlap','disjoint'):
        selected=[c for c in cases if c['stratum']==stratum]
        diagnostics[stratum]={}
        for name in selected[0]['worlds']['single']['arms']:
            arms=[c['worlds'][kind]['arms'][name] for c in selected for kind in ('single','separated')]
            diagnostics[stratum][name]=dict(
                probe_histogram=dict(sorted(Counter(a['probes'] for a in arms).items())),
                view_histogram=dict(sorted(Counter(r['view'] for a in arms for r in a['records']).items())),
                failed_identifications=[dict(seed=c['seed'],kind=kind,probability_separated=c['worlds'][kind]['arms'][name]['probability_separated'])
                                        for c in selected for kind in ('single','separated')
                                        if not c['worlds'][kind]['arms'][name]['test']['identified']],
                by_world={kind:dict(side_mse=mean(c['worlds'][kind]['arms'][name]['test']['side_mse'] for c in selected),
                                    side_logloss=mean(c['worlds'][kind]['arms'][name]['test']['side_logloss'] for c in selected),
                                    identified=sum(c['worlds'][kind]['arms'][name]['test']['identified'] for c in selected))
                          for kind in ('single','separated')})
    example=next(c for c in cases if c['seed']==63100)
    example_queries=[r for r in example['worlds']['separated']['arms']['adaptive_joint']['records'] if r['view']]
    descriptive=dict(strata=diagnostics,example=dict(seed=63100,atoms=example['atoms'],learned=example['learned'],
                                                    queries=example_queries))
    (out/'descriptive.json').write_text(json.dumps(descriptive,indent=2,sort_keys=True)+'\n')
    groups=summary['strata']
    names=('base_only','fixed_eight','random_eight','adaptive_joint','adaptive_class','alternating_all')
    tables={}
    for stratum in ('overlap','disjoint'):
        tables[stratum]='\n'.join(
            f"| {name} | {groups[stratum]['arms'][name]['probes']:.3f} | "
            f"{groups[stratum]['arms'][name]['identified']}/48 | {groups[stratum]['arms'][name]['side_logloss']:.6f} | "
            f"{groups[stratum]['arms'][name]['side_mse']:.6f} |"
            for name in names)
    comparisons='\n'.join(f"| {name} | {ci_text(summary['gain_of_joint_over']['overlap'][name])} | "
                            f"{ci_text(summary['gain_of_joint_over']['disjoint'][name])} |"
                            for name in ('base_only','fixed_eight','random_eight','adaptive_class','alternating_all'))
    example_rows='\n'.join(f"| {r['tick']} | {r['view']} | {r['information'][r['view']-1]:.6f} | "
                             f"{r['reading']:.6f} | {r['class_before']:.6f} | {r['class_after']:.6f} |"
                             for r in example_queries)
    gate_rows='\n'.join(f"| {key} | {'Pass' if value else 'Fail'} |" for key,value in summary['gates'].items())
    report=f'''# Viewpoint pilot 1: rhythms, visibility and useful questions

30 November 2026. **All six prospective gates passed.** The first frozen run
completed 48 seed cases, 144 physical worlds and 864 policy trajectories. An
independent auditor replayed all 1,440 temporal admission decisions and 221,184
viewpoint choices. No native Advaita learner code changed.

## What the learner received

The unchanged lighthouse learner first acquired two rhythms from 2,048 noisy
base-view readings. It recovered the exact two atoms on all 24 seeds in each
stratum. The temporal model was then frozen; it was not supplied from the true
generator. There were no acquisition exclusions or fallback cases.

Next, the learner could choose base, left-open or right-open views. The supplied
geometry made the side views complementary masks. It knew that rule but did not
know which rhythm belonged to which visible region, or whether the whole summed
programme came from one region. Four equally weighted hypotheses represented
those possibilities. Readings updated their probabilities after each forecast.

Every policy received 256 further observations, one per physical beat. The main
policies could use at most eight side-view observations. `fixed_eight` committed
to the first eight predicted nonzero beats, so it had the same learned timing
information as the adaptive policies. `alternating_all` used 256 side readings
and is the unrestricted-information reference. All were scored on the same fresh
256-beat table, with both side views equally weighted and no further updating.

## Results on the common prediction task

Identification means at least .95 posterior on the correct **visibility class**:
common versus separated masking. Each table contains 24 paired seeds, with one
single and one separated world per seed. Co-located worlds are identity controls,
not additional independent evidence. Lower predictive loss/MSE is better.
Gaussian densities can exceed one, so these log losses in bits can be negative.

### Rhythms that sometimes overlap

| Policy | Mean side readings | Confident correct class | Held-out side log loss | Held-out side MSE |
|---|---:|---:|---:|---:|
{tables['overlap']}

### Rhythms that never overlap

| Policy | Mean side readings | Confident correct class | Held-out side log loss | Held-out side MSE |
|---|---:|---:|---:|---:|
{tables['disjoint']}

The joint-hypothesis policy reached the correct visibility class in all 96
primary worlds, using 2.333 side readings on average in overlap and 2.375 in
disjoint. It used two to four probes in every primary world. This saved about
70% of the eight-probe allowance. The fixed policy also identified all 96 worlds
and had slightly lower mean held-out log loss. The practical result is economical
probing within the declared .05-bit loss guard, not greater accuracy than that
strong fixed schedule. Total observation count and elapsed beats were equal.

Paired differences below are **control loss minus joint-policy loss**, with 95%
seed-bootstrap intervals. Positive means favor the joint policy. Each seed's
two primary-world differences were averaged before resampling; the unit of
replication is the seed, not the reading or duplicated physical control.

| Control | Overlap gain, bits/reading | Disjoint gain, bits/reading |
|---|---:|---:|
{comparisons}

## A useful first question can have zero immediate class information

With non-overlapping rhythms and initially unknown assignment, a single side
reading has the same class-conditional distribution under common and separated
visibility. The myopic class-information policy therefore asks no side-view
questions, and its class weight stays .5 on every disjoint world. Its unchanged
base-view predictions can nevertheless be accurate.

The joint policy values information about assignment as well as class. A first
query can reveal which rhythm is visible; a later query at another rhythm then
distinguishes common from separated masking. This is a limitation of the supplied
one-step class objective. A planning policy or another prediction-oriented
objective could also overcome it; neither was tested here.

The first declared disjoint seed, 63100, illustrates the process. It learned the
period/phase pairs {example['learned']}. Its separated world has the first rhythm
visible at view 1. All queries below were forecast and chosen before the reading.
This example is descriptive and does not add an independent replicate.

| Beat | View | Expected joint information, bits | Observed brightness | P(separated), before | P(separated), after |
|---|---:|---:|---:|---:|---:|
{example_rows}

The first query left the class probability exactly .5 while changing assignment
weights. The second made that earlier information useful for class discrimination.
The final query reduced remaining uncertainty. It was not necessary to reveal
the class label or future observations to the policy.

## Correct classification is not a complete predictive model

In overlap worlds, the class-only policy correctly identified all 48 primary
cases using only 1.354 side readings on average. Yet for separated worlds its
held-out side MSE was {diagnostics['overlap']['adaptive_class']['by_world']['separated']['side_mse']:.6f},
compared with {diagnostics['overlap']['adaptive_joint']['by_world']['separated']['side_mse']:.6f}
for the joint policy. A simultaneous flash distinguishes common from separated
masking, but does not distinguish which of the two rhythms belongs to each side.
Stopping once class information was small left that predictive uncertainty intact.

This is why the common held-out task matters. Evaluating only source-class
confidence or the observations a policy happened to select would miss the
remaining failure to predict which rhythm survives a mask. The successful joint
policy retains the explanatory alternatives needed for those predictions.

## What interventions can and cannot establish

Single and separated worlds had identical base-view observations. The passive
policy retained class weight exactly .5 throughout. Under the supplied masks,
side observations distinguished those visibility structures.

Single and co-located worlds were identical under **every** available view,
including noise, forecasts and decisions for all six policies. The experiment
therefore cannot distinguish one physical emitter from two co-located emitters.
Its result concerns independently masked components under a specified observation
model. It does not establish unrestricted physical source counting.

The mask relation was supplied. The unknown assignment was learned. The two side
views have equal theoretical information because of their symmetry; the adaptive
policy's deterministic tie-break selects view 1. Its predictions for view 2 use
the supplied complement relation. This demonstrates useful timing and stopping
of changed-view observations, not discovery of arbitrary geometry or navigation.
Sources were assumed not to change their programme in response to observation.

## Gates and verification

| Prospective gate | Outcome |
|---|---|
{gate_rows}

Nine deterministic contract fixtures passed before freezing. They checked
Gaussian-mixture scoring rather than a Gaussian at the mean, quadrature against
a finer grid, visibility identities, probe budgets, the acquisition fallback,
unchosen-view isolation, future-prefix causality and held-out immutability.
Independent end-to-end fixtures used no declared pilot seed.

The auditor imports neither runner. It reuses the earlier independent temporal
selector, rebuilds visibility weights from cumulative hypothesis errors, and
checks expected information through posterior entropy rather than the runner's
expected-KL expression. It regenerates all observations, decisions, scores,
paired intervals and gate outcomes. Source and outcome hashes match. No empirical
rerun, post-outcome correction or threshold tuning was needed.

These are exploratory, unadjusted intervals on strong signals, correct candidate
families, known noise and supplied geometry. Unknown masks, partial attenuation,
changed emission programmes, model misspecification, predictable occlusion and
larger hypothesis sets remain untested. Information scores and source-class
posteriors should not be treated as generally calibrated outside those assumptions.

## Decision for the larger project

The three butterfly pilots now support a concrete experimental direction:
retain competing explanations, record their predictions under possible
observations, and test the value of chosen observations on a common downstream
task. Their algebra does not provide additional information beyond the forecast
and likelihood comparisons already represented.

The next bounded integration candidate is an optional inspection/proposal
interface exposing hypothesis predictions, meaning dependencies, expected probe
gain and actual probe cost alongside the native learner's evidence. Hypothesis
uncertainty and per-bank direction/strength are different quantities and should
remain explicit. Integrating that interface would need native compatibility and
usefulness checks; these side-world successes alone do not promote a new core.

See the [three-pilot synthesis](../../research_synthesis.md) for the evidence,
remaining limits and proposed integration boundary. No integration or additional
experimental round was executed as part of this pilot.

## Artifacts and reproduction

- [Prospective protocol](../../viewpoint_protocol.md)
- [Source freeze and reused dependencies](manifest.json)
- [Training, potential observations and policy traces](cases.jsonl.gz)
- [Summary, intervals and gates](summary.json)
- [Independent audit](audit.json)
- [Post-run diagnostics and example](descriptive.json)
- [Running work log](../../WORK_LOG.md)

From the repository root:

```sh
python3 -m unittest discover -s butterfly -p 'test_viewpoint.py' -v
python3 butterfly/audit_viewpoint.py
python3 butterfly/report_viewpoint.py
```

To reproduce without overwriting the recorded outcomes:

```sh
python3 butterfly/run_viewpoint.py --out /tmp/butterfly-viewpoint-replay --freeze
python3 butterfly/run_viewpoint.py --out /tmp/butterfly-viewpoint-replay
python3 butterfly/audit_viewpoint.py --out /tmp/butterfly-viewpoint-replay
python3 butterfly/report_viewpoint.py --out /tmp/butterfly-viewpoint-replay
```
'''
    (out/'findings.md').write_text(report)
    print(f'Wrote {out / "findings.md"} and descriptive.json; frozen outcomes unchanged.')


if __name__=='__main__':
    main()
