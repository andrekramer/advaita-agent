"""Post-run lighthouse report; no fitting, selection or changes to frozen gates."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def interval_text(result):
    return f"{result['mean']:.6f} [{result['lower']:.6f}, {result['upper']:.6f}]"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'results'/'lighthouse-v1')
    args = parser.parse_args()
    out = args.out
    summary = json.loads((out/'summary.json').read_text())
    audit = json.loads((out/'audit.json').read_text())
    assert audit['passed']
    for name,digest in audit['verified_artifacts'].items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest() == digest,name
    with gzip.open(out/'cases.jsonl.gz','rt') as stream:
        cases = [json.loads(line) for line in stream]
    diagnostics = {}
    for history in ('growth_retire','retime','occlusion','stable'):
        selected = [c for c in cases if c['history']==history]
        diagnostics[history] = {}
        for name in selected[0]['arms']:
            arms = [c['arms'][name] for c in selected]
            def histogram(field):
                return dict(sorted(Counter('unobserved_or_not_applicable' if a['structure'][field] is None
                                           else str(a['structure'][field]) for a in arms).items()))
            diagnostics[history][name] = dict(
                acquisition_delays=[dict(sorted(Counter('unobserved' if a['structure']['acquisition_delays'][i] is None
                                                        else str(a['structure']['acquisition_delays'][i])
                                                        for a in arms).items()))
                                    for i in range(1 if history=='stable' else 3)],
                retirement_delay=histogram('retirement_delay'),retiming_delay=histogram('retiming_delay'),
                reacquisition_delay=histogram('reacquisition_delay'),
                retirement_eligible=sum(a['structure']['retirement_eligible'] for a in arms),
                retained_at_return=sum(a['structure']['retained_at_return'] is True for a in arms),
                mean_additions=mean(a['structure']['additions'] for a in arms),
                mean_deletions=mean(a['structure']['deletions'] for a in arms),
                mean_replacements=mean(a['structure']['replacements'] for a in arms),
                nonmatching_terminal_seeds=[c['seed'] for c in selected if not c['arms'][name]['structure']['terminal_match']])
    (out/'descriptive.json').write_text(json.dumps(diagnostics,indent=2,sort_keys=True)+'\n')
    histories,contrasts = summary['histories'],summary['gain_of_signed_over']
    terminal_rows = '\n'.join(
        f"| {h} | {histories[h]['signed']['terminal_matches']}/24 | {histories[h]['signed']['terminal_k']:.0f} | "
        f"{histories[h]['signed']['test']['mse']:.6f} | {histories[h]['signed']['test']['excess_bits']:.6f} |"
        for h in ('growth_retire','retime','occlusion','stable'))
    comparisons = '\n'.join(
        f"| {a} | {interval_text(contrasts['growth_retire'][a]['growth'])} | "
        f"{interval_text(contrasts['growth_retire'][a]['return'])} | "
        f"{interval_text(contrasts['occlusion'][a]['return'])} |"
        for a in ('ordinary','unsigned','shuffled','amount','fixed_one','fixed_four'))
    mse_rows = '\n'.join(
        f"| {a} | "+' | '.join(f"{histories[h][a]['test']['mse']:.6f}"
                                for h in ('growth_retire','retime','occlusion','stable'))+' |'
        for a in ('signed','ordinary','unsigned','shuffled','amount','fixed_one','fixed_four'))
    gate_rows = '\n'.join(f"| {name} | {'Pass' if value else 'Fail'} |" for name,value in summary['gates'].items())
    work = histories['growth_retire']
    work_rows = '\n'.join(f"| {a} | {work[a]['work']['ranked_models']:.1f} | "
                          f"{work[a]['work']['projection_terms']:.0f} | {work[a]['work']['quadratic_terms']:.1f} | "
                          f"{work[a]['windows']['online']['model_bits']:.3f} |"
                          for a in ('signed','ordinary','fixed_four','amount'))
    report = f'''# Lighthouse pilot 1: learning and revising rhythms

30 November 2026. **All five prospective gates passed.** The first frozen run
completed 24 seeds, four histories and seven learner variants: 96 world cases
and 672 trajectories. An independent auditor reconstructed all 20,160 admission
decisions and 1,376,256 online predictions. The Advaita runtime remains unchanged.

## What was learned

The learner received a brightness reading and time on each beat. It searched
65 supplied period/phase combinations, starting from no pulses and using at most
four. It learned which rhythms to retain from their superposition, without
receiving source labels, switch times or history names. The fast proposal A was
one candidate edit; the slow reference N was the currently retained model.

Each proposal was fitted/ranked on the previous 128 observations and then tested
on the next 64. Admission required more than 12 bits of predictive gain after the
change in model-code length. Code length was three bits for the active count plus
seven per retained rhythm. Amplitudes were fixed at one, the baseline at zero and
sensor standard deviation at .2. Those are supplied modeling assumptions.

Terminal performance after 2,048 training beats is below. Each model was frozen
for 256 fresh held-out beats. Expected excess loss compares its noiseless mean
with the true mean; zero means the terminal forecasts matched the generator.

| History | Exact terminal rhythm matches | Active k | Held-out MSE | Expected excess bits/beat |
|---|---:|---:|---:|---:|
{terminal_rows}

The shared noise variance is .04. Identical held-out MSEs for correct models
reflect paired noise draws, not separate confirmations across histories. These
are matches inside the supplied pulse family, not proof of the number of physical
lighthouses: one programmable emitter can reproduce the same aggregate signal.

## What the controls establish

**Signed residuals and ordinary least squares produced identical candidate,
admission and retained-model decisions on every seed and history.** Their online
predictions and losses matched exactly. The residual form is a useful way to
implement and inspect the same criterion; it has no demonstrated learning
advantage over this ordinary selector.

Retaining residual timing helped substantially compared with shuffled residuals
or error magnitude alone. Sign had a more specific role. The unsigned arm learned
new pulses faster on average in the growth window, but failed to remove stale
pulses after permanent silence and failed to replace the old phase after retiming.
It therefore remained useful through temporary darkness, where those same
unchanged pulses returned.

The following entries are **control loss minus signed loss**, in bits per beat,
with 95% paired seed-bootstrap intervals. Positive values favor signed. Growth is
1025–1536; both late columns are 1665–2048. The corresponding acquisition windows
are shared across changing histories, so their repeated evidence is counted once.

| Control | Growth | Late permanent silence | After temporary silence |
|---|---:|---:|---:|
{comparisons}

Terminal held-out MSE includes every control, including the strong fixed-capacity
selector. Fixed-four permits inactive slots and attained the correct terminal
model in all histories. This experiment does not show a general predictive
advantage over allocating four slots in advance.

| Arm | Permanent silence | Retiming | Temporary silence | Stable |
|---|---:|---:|---:|---:|
{mse_rows}

## Retirement has a return cost

All 24 signed runs acquired the first pulse at decision beat 192. The second
pulse was acquired 127 beats after introduction in five cases and 191 beats after
in 19. The third needed 127 beats in seven cases and 191 in 17. These delays
include the fixed review schedule and prospective validation; they are not
intrinsic lower bounds on temporal learning.

After permanent silence, 13/24 runs retired the second pulse with delay 127 and
11/24 with delay 191. After a phase change, eight retimed with delay 127 and 16
with delay 191. Every stable signed run stayed at one active pulse after beat 512.

Temporary silence and permanent silence share the same observations through beat
1664. Exactly the same 13 runs retired the second pulse at that boundary, one
beat before it returned in the temporary history. Eleven retained it. Of the 13
that retired, three reacquired it after 127 beats and ten after 191. All eventually
recovered the correct three-pulse model. The unsigned arm, which retained all
three pulses, had lower loss immediately after their return.

That is the central limitation of this round. An uncued 128-beat absence gives
no advance information about whether it will last. More conservative retention
could change the tradeoff, but this experiment did not test an archive or a
visibility model. Passing the declared gates does not erase this return cost.

## Resource accounting

Mean work per growth_retire trajectory:

| Arm | Ranked candidate models | Projection terms | Quadratic terms | Mean encoded model bits |
|---|---:|---:|---:|---:|
{work_rows}

All arms retain 128 brightness readings, use the same observation stream and
validate at most one candidate per opportunity. The amount-only selector sees
only residual mean square when proposing, but the implementation retains the
same buffer for controlled comparison. The signed delta calculation uses fewer
quadratic terms than the direct scorer in this implementation; these partial
operation counts are not a wall-clock performance benchmark. Cached features,
candidate enumeration and prediction work also consume resources.

Encoded bits are the declared model code, not measured Python memory or a claim
that deleting a pulse frees the entire observation history. A fixed-four model
uses a constant 31-bit code even when some slots are inactive. Any comparison of
physical memory would require implementing and measuring the representations.

## Gates, audit and limits

| Prospective gate | Outcome |
|---|---|
{gate_rows}

Eight contract fixtures passed before source freeze. The independent auditor
imports no runner code. It regenerates all world observations and held-out noise,
reconstructs proposals via quadratic sufficient statistics, rescores fresh
validation windows, rebuilds model trajectories, and checks structural metrics,
paired bootstrap intervals, gates and matching history prefixes. Source and
artifact hashes match; no post-outcome correction, rerun or tuning was needed.

The worlds have strong unit pulses, a small correct dictionary, known noise,
stationary periods between announced-to-the-scorer changes and a four-pulse cap.
This is a bounded pilot with exploratory, unadjusted intervals. It does not test
unknown amplitudes, drifting periods, out-of-dictionary rhythms, correlated noise,
learned proposal languages or scaling. It also does not test choosing a viewpoint.

## Implication for Advaita and the next boundary

The reusable mechanism is concrete: retain temporal residual structure, propose
a local representation edit, validate it prospectively, and keep an inspectable
record of the prediction gain and description cost. Adding, replacing and retiring
a pulse are useful operations within the supplied language. The ordinary control
shows that their effectiveness does not require a special butterfly algebra.

Keep this implementation experimental. A future bridge to the main learner should
preserve candidate meaning, observation provenance and fresh admission, with
native compatibility checks. The supplied fixed-amplitude pulse model is not a
drop-in replacement for the direction/strength evidence banks.

The next proposed study is viewpoint-based discrimination between several emitters
and one emitter reproducing their combined rhythm. It needs explicit, learnable
visibility assumptions: a temporal decomposition alone cannot forecast which
rhythm an unseen headland will obscure. Retention through predictable occlusion
is a related later test once visibility is represented. No viewpoint run or native
integration was performed in this round.

## Artifacts and reproduction

- [Prospective protocol](../../lighthouse_protocol.md)
- [Source freeze](manifest.json)
- [All observations, proposals and decisions](cases.jsonl.gz)
- [Summary, intervals and gates](summary.json)
- [Independent audit](audit.json)
- [Descriptive delay and failure diagnostics](descriptive.json)
- [Work log](../../WORK_LOG.md)

From the repository root:

```sh
python3 -m unittest discover -s butterfly -p 'test_lighthouse.py' -v
python3 butterfly/audit_lighthouse.py
python3 butterfly/report_lighthouse.py
```

To reproduce without overwriting the recorded result:

```sh
python3 butterfly/run_lighthouse.py --out /tmp/butterfly-lighthouse-replay --freeze
python3 butterfly/run_lighthouse.py --out /tmp/butterfly-lighthouse-replay
python3 butterfly/audit_lighthouse.py --out /tmp/butterfly-lighthouse-replay
python3 butterfly/report_lighthouse.py --out /tmp/butterfly-lighthouse-replay
```
'''
    (out/'findings.md').write_text(report)
    print(f'Wrote {out / "findings.md"} and descriptive.json. Frozen outcomes unchanged.')


if __name__ == '__main__':
    main()
