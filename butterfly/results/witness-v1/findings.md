# Witness pilot 1: expectations, memory and observation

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
| A | 0.097811 | 0.063711 | 3.972310 |
| N | 0.014796 | 0.010183 | 6.617648 |
| frequency | 0.591676 | 0.856347 | 0.223732 |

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
| fixed | 0.735336 | 0.732612 | 0.732593 | 0.018560 |
| redrawn | 1.003737 | 1.001151 | 1.001127 | 0.022858 |

N's gain in the fixed-p world is 0.267388 bits
(95% seed-bootstrap interval [0.221489, 0.311030]).
In the redrawn world it is -0.001151
([-0.001337, -0.000971]). Its upper bound is below the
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
| two_only | 1.000000 | 0.250000 | 0.000 | 128.000 | 0.500000 |
| disagreement | 1.000000 | 0.250000 | 0.000 | 128.000 | 0.500000 |
| fixed_eight | 0.473861 | 0.091424 | 8.000 | 120.000 | 0.995311 |
| random_eight | 0.473651 | 0.091385 | 8.000 | 120.000 | 0.995402 |
| adaptive | 0.473823 | 0.091419 | 3.820 | 124.180 | 0.994227 |
| one_only | 0.469305 | 0.090078 | 32.000 | 96.000 | 1.000000 |

Adaptive probing gains 0.526177 bits over two-only
(95% paired interval [0.512651, 0.537779]). Its gain over
fixed-eight is 0.000038
([-0.000039, 0.000131]), which does not
establish greater predictive accuracy. It uses 3.820 probes
on average, saving 52.25% of the eight-probe allowance
while meeting the declared .05-bit mean-loss guard. Adaptive chose the correct
side in 127/128 cases. Descriptive replay identifies
1 unresolved case(s) and
0 confidently wrong-side case(s).

All policies receive 64 readings after the initial state. Fewer short-gap probes
means more elapsed time: adaptive uses 124.180 beats on
average, compared with 120.000 for fixed-eight. The measured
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
| absence | Pass |
| observer_economy | Pass |
| observer_gain | Pass |
| observer_identification | Pass |
| persistence_fixed | Pass |
| persistence_redrawn | Pass |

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
