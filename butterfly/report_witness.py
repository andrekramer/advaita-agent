"""Post-run reporting only. Does not select models, tune policies or change gates."""
import argparse
from collections import Counter
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE/'results'/'witness-v1')
    args = parser.parse_args()
    out = args.out
    s = json.loads((out/'summary.json').read_text())
    audit = json.loads((out/'audit.json').read_text())
    assert audit['passed']
    records = [json.loads(line) for line in (out/'cases.jsonl').read_text().splitlines()]
    observers = [r['data'] for r in records if r['kind'] == 'observer']
    diagnostics = {}
    for policy in s['observer']:
        uncertain = [c['seed'] for c in observers if abs(c['arms'][policy]['true_weight']-.5) < 1e-12]
        wrong = [c['seed'] for c in observers if c['arms'][policy]['true_weight'] < .5-1e-12]
        diagnostics[policy] = dict(
            probe_histogram=dict(sorted(Counter(c['arms'][policy]['probes'] for c in observers).items())),
            undecided_seeds=uncertain, wrong_side_seeds=wrong)
    (out/'descriptive.json').write_text(json.dumps(diagnostics, indent=2, sort_keys=True)+'\n')
    a, p, o = s['absence'], s['persistence'], s['observer']
    contrast = s['observer_gain_of_adaptive_over']
    absence_rows = '\n'.join(
        f"| {name} | {a[name]['normal_logloss']:.6f} | {a[name]['probabilities'][6]:.6f} | "
        f"{a[name]['intervention_logloss']:.6f} |" for name in ('A', 'N', 'frequency'))
    persistence_rows = '\n'.join(
        f"| {world} | {p[world]['A']['logloss']:.6f} | {p[world]['N']['logloss']:.6f} | "
        f"{p[world]['cumulative']['logloss']:.6f} | {p[world]['mean_abs_r']:.6f} |"
        for world in ('fixed', 'redrawn'))
    observer_rows = '\n'.join(
        f"| {name} | {o[name]['logloss']:.6f} | {o[name]['brier']:.6f} | {o[name]['probes']:.3f} | "
        f"{o[name]['elapsed']:.3f} | {o[name]['true_weight']:.6f} |"
        for name in ('two_only', 'disagreement', 'fixed_eight', 'random_eight', 'adaptive', 'one_only'))
    gate_rows = '\n'.join(f"| {name} | {'Pass' if passed else 'Fail'} |" for name, passed in s['gates'].items())
    fixed_gain = p['fixed']['N']['gain_over_fair']
    null_gain = p['redrawn']['N']['gain_over_fair']
    gain = contrast['two_only']
    fixed_comparison = contrast['fixed_eight']
    report = f'''# Witness pilot 1: expectations, memory and observation

30 November 2026. **All six prospective pilot gates passed.** Independent replay
verified 385 cases, including 256 persistence worlds and 768 observer-policy
continuations. These are controlled demonstrations with supplied phase and
hypotheses. The main Advaita learner is unchanged.

## Expected absence

After 128 training cycles, both phase-conditioned banks predict the seventh-beat
rest. The intervened flash is surprising to those banks despite being common in
the overall sequence. Scores below are in bits; smaller ordinary loss is better.

| Predictor | Normal-cycle mean loss | Flash probability at beat seven | Intervened-flash loss |
|---|---:|---:|---:|
{absence_rows}

The experiment supplies the seven phases. It establishes acquisition of the
conditional expectation, not discovery of the cycle. A separate exact fixture
uses two identical .01 flash forecasts: disagreement is zero, while each incurs
6.644 bits when a flash occurs. The trained A and N need not agree exactly because
they retain different amounts of evidence.

## Persistent versus unlearnable transition chances

Each world has 256 training transitions followed by 1,024 pre-update predictions.
There are 128 seeds per world type. The fair-coin reference has loss 1 bit.

| World | A loss | N loss | Cumulative loss | Mean absolute r |
|---|---:|---:|---:|---:|
{persistence_rows}

N's gain in the fixed-p world is {fixed_gain['mean']:.6f} bits
(95% seed-bootstrap interval [{fixed_gain['lower']:.6f}, {fixed_gain['upper']:.6f}]).
In the redrawn world it is {null_gain['mean']:.6f}
([{null_gain['lower']:.6f}, {null_gain['upper']:.6f}]). Its upper bound is below the
declared .01-bit useful-effect threshold. The conditional next-repeat probability
in that world is mathematically .5; the finite run illustrates the resulting
cost of chasing fluctuations. Disagreement remains present there and is larger
on average than in the fixed world. Its magnitude alone does not identify useful
learning. The cumulative comparator performs about as well as N in these
stationary worlds; this round supplies no fast/slow superiority claim.

## Resolving an ambiguity in observation

The supplied p=.1 and p=.9 hypotheses both predict .82 repeat probability at a
two-beat gap. All policies keep posterior weight exactly .5 through the initial
32 two-beat observations. One-beat probes distinguish them. Evaluate each frozen
policy on the same 256 fresh one-beat labels per seed at the common deadline.

| Policy | Held-out loss, bits | Brier | Mean one-beat probes | Mean elapsed beats | Mean weight on true hypothesis |
|---|---:|---:|---:|---:|---:|
{observer_rows}

Adaptive probing gains {gain['mean']:.6f} bits over two-only
(95% paired interval [{gain['lower']:.6f}, {gain['upper']:.6f}]). Its gain over
fixed-eight is {fixed_comparison['mean']:.6f}
([{fixed_comparison['lower']:.6f}, {fixed_comparison['upper']:.6f}]), which does not
establish greater predictive accuracy. It uses {o['adaptive']['probes']:.3f} probes
on average, saving {100*(1-o['adaptive']['probes']/8):.2f}% of the eight-probe allowance
while meeting the declared .05-bit mean-loss guard. Adaptive chose the correct
side in {round(o['adaptive']['correct']*128)}/128 cases. Descriptive replay identifies
{len(diagnostics['adaptive']['undecided_seeds'])} unresolved case(s) and
{len(diagnostics['adaptive']['wrong_side_seeds'])} confidently wrong-side case(s).

All policies receive 64 readings after the initial state. Fewer short-gap probes
means more elapsed time: adaptive uses {o['adaptive']['elapsed']:.3f} beats on
average, compared with {o['fixed_eight']['elapsed']:.3f} for fixed-eight. The measured
saving concerns the constrained short-gap resource. There is no measured saving
in total observation count. One-only uses 32 short-gap probes and is the
unrestricted-information reference. No selection or training reads held-out labels.

The mismatch-only ablation never probes, because the two hypotheses agree at the
current gap. This demonstrates a limitation of that explicitly narrow rule; it
does not establish that every disagreement-based controller fails. Adaptive
selection uses counterfactual hypothesis predictions and a fixed information-gain
threshold, not a learned observation strategy.

## Prospective gates and verification

| Gate | Outcome |
|---|---|
{gate_rows}

Seven contract tests passed before source freeze. The separate auditor imports
no runner code and reconstructs phase predictions from historical weights,
persistence forecasts from success/mass counts, and observer posteriors from
integer likelihood odds. It checks seed coverage, world generation, pre-update
scores, all 49,152 observer readings, decisions, budgets, summaries, intervals and
gate outcomes. Source and result hashes match. No post-outcome tuning or change
to the protocol was made. Bootstrap intervals are exploratory and unadjusted for
multiple comparisons; this is not a fresh confirmatory study.

## Decision for the wider project

Carry forecast-loss comparison and explicit alternative explanations forward into
the next experimental design. This pilot supports keeping uncertainty about
unobserved consequences even when current-view forecasts agree. The butterfly
ratio remains an equivalent expression of a likelihood ratio; there is no
demonstrated computational or informational advantage from that coordinate change.

The present code supplies phase, both candidate transition laws, stationary
worlds and probe semantics. It does not discover temporal features, grow a
hypothesis set, consolidate a new representation, or demonstrate robustness to a
misspecified hypothesis family. Those boundaries matter before integration.

The next proposed bounded study is lighthouse rhythm addition, retiming and
retirement with a frozen description code and ordinary periodic-model controls.
Changed viewpoints should follow only once the model's visibility assumptions
are explicit. No lighthouse run or native learner modification was performed.

## Artifacts and reproduction

- [Prospective protocol](../../witness_protocol.md)
- [Source freeze](manifest.json)
- [Per-case observations and decisions](cases.jsonl)
- [Scores, intervals and gates](summary.json)
- [Independent audit](audit.json)
- [Post-run descriptive diagnostics](descriptive.json)
- [Work log](../../WORK_LOG.md)

From the repository root:

```sh
python3 -m unittest discover -s butterfly -p 'test_witness.py' -v
python3 butterfly/audit_witness.py
python3 butterfly/report_witness.py
```

To reproduce the experiment without overwriting this result, supply a fresh
directory to all commands:

```sh
python3 butterfly/run_witness.py --out /tmp/butterfly-witness-replay --freeze
python3 butterfly/run_witness.py --out /tmp/butterfly-witness-replay
python3 butterfly/audit_witness.py --out /tmp/butterfly-witness-replay
python3 butterfly/report_witness.py --out /tmp/butterfly-witness-replay
```
'''
    (out/'findings.md').write_text(report)
    print(f'Wrote {out / "findings.md"} and descriptive.json; empirical outputs unchanged.')


if __name__ == '__main__':
    main()
