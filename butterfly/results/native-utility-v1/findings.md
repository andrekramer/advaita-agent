# Native predictive utility and coverage: follow-up findings

30 November 2026 · Fresh seeds, prospective protocol, frozen sources and independent reconstruction.

**The primary policy passed the bounded native usefulness criteria.**

The supplied hypothesis family also passed the separate added-value criterion.

These are exploratory results on a supplied synthetic task. They do not establish
general agent usefulness, unique value from butterfly coordinates, or automatic adoption.

## What changed and what stayed fixed

The previous [native probe pilot](../native-probe-v1/findings.md) remains unchanged.
This new policy estimates one-step improvement in native predictive log loss,
continues acquiring after hypothesis identification, reserves coverage of every cell,
and compares the closed no/one-fault family with independent Beta cell models.
Model weights follow selected-label predictive likelihoods, starting at equal priors.
Native forecasts never use posterior substitution. Native sources and defaults are unchanged.

There are 32 fresh seed units (75000–75031), four paired conditions and eight arms:
128 worlds, 1,024 trajectories and 65,536 query decisions. Each arm gets the same
128 acquisition rows within a seed, then exactly 64 observations and elapsed ticks.
The held-out target has 256 fresh labels at each of eight equally weighted contexts.
The new graded condition has two .55-probability cells; it is a stress condition in
the same task family, not a separate independent task family.

See the [protocol](../../native_utility_protocol.md), [manifest](manifest.json),
[case records](cases.jsonl.gz), [summary](summary.json) and [audit](audit.json).

## Native held-out loss at tick 64

Bits per composite prediction; lower is better. Every entry uses 64 query units.

| Policy | Single | Double | Null | Graded |
|---|---:|---:|---:|---:|
| fixed | 0.590120 | 0.666927 | 0.501962 | 0.673606 |
| random | 0.594399 | 0.670349 | 0.502671 | 0.670312 |
| native_uncertainty | 0.598954 | 0.762403 | 0.486382 | 0.711991 |
| inspector_spend | 0.522911 | 0.735410 | 0.493843 | 0.694273 |
| utility_closed | 0.519602 | 0.580904 | 0.489896 | 0.686874 |
| utility_open | 0.533845 | 0.586924 | 0.497461 | 0.660963 |
| utility_mixture | 0.519675 | 0.586532 | 0.488668 | 0.668920 |
| utility_no_coverage | 0.514621 | 0.598331 | 0.486499 | 0.668017 |

`utility_mixture` is primary. `utility_closed` and `utility_open` use the same
native objective and coverage with only the closed or flexible model driving selection.
`utility_no_coverage` removes mandatory coverage. The four baseline policies reuse
the original implementations. `inspector_spend` retains its zero-threshold behavior.

## Predeclared criteria and paired comparisons

| Criterion | Outcome |
|---|---|
| integrity | PASS |
| native_gain | PASS |
| robustness | PASS |
| hypothesis_added_value | PASS |
| useful_in_supplied_tasks | PASS |

Positive gain means baseline loss minus primary-policy loss. Paired 95% percentile
bootstrap intervals resample 32 seed units 2,000 times (RNG 98012). Conditions
are separate; intervals are exploratory and unadjusted for multiplicity.

| Condition | Baseline | Native gain | Paired interval |
|---|---|---:|---|
| single | fixed | 0.070446 | [0.063668, 0.078071] |
| single | random | 0.074724 | [0.064899, 0.084596] |
| double | fixed | 0.080395 | [0.070598, 0.091048] |
| double | random | 0.083817 | [0.070294, 0.097970] |
| null | fixed | 0.013294 | [0.009381, 0.017372] |
| null | random | 0.014003 | [0.010351, 0.017682] |
| graded | fixed | 0.004686 | [-0.008604, 0.018272] |
| graded | random | 0.001392 | [-0.009691, 0.013402] |

Native gain requires at least .02 bit with positive lower bounds versus fixed and
random in both single and double. Robustness permits at most .02 bit mean harm
versus fixed in null and graded. Both criteria and integrity are needed for usefulness.

Added value versus `utility_open`, averaging single and double within seed, is **0.007282 bits**
with paired interval **[0.003526, 0.010966]**. Its separate threshold is
.005 bit with a positive lower bound. A useful acquisition policy can fail this
attribution criterion; that would not justify crediting the closed hypothesis family.

The mean gain over the flexible-only control is 0.014170 bits on single faults
and 0.000393 bits on double faults. Inspect these separately:
the aggregate attribution result does not imply equal benefit in both conditions.
No criterion requires the primary policy to outperform every ablation in every condition.

## Model weights and separate observer forecasts

These primary-policy diagnostics are distinct from native prediction scores.

| Condition | Closed model weight | Closed forecast loss | Flexible forecast loss | Averaged forecast loss |
|---|---:|---:|---:|---:|---:|
| single | 0.985360 | 0.472546 | 0.557008 | 0.472769 |
| double | 0.010395 | 0.775997 | 0.541298 | 0.541768 |
| null | 0.997192 | 0.470434 | 0.511865 | 0.470420 |
| graded | 0.120793 | 0.780542 | 0.668409 | 0.671395 |

The inherited `mixture_loss` field in the machine-readable metrics is always the
original closed-family forecast. `mixture_observer_loss` is the new model average.
Neither supplies native predictions. Equal model priors and Beta(1,1) cell priors
are supplied assumptions. The flexible model learns only selected post-change labels.

## Native learning curves

| Condition / policy | Tick 0 | Tick 8 | Tick 16 | Tick 32 | Tick 64 |
|---|---:|---:|---:|---:|---:|
| single / fixed | 0.777566 | 0.731306 | 0.693540 | 0.643915 | 0.590120 |
| single / utility_open | 0.777566 | 0.731306 | 0.693540 | 0.584510 | 0.533845 |
| single / utility_mixture | 0.777566 | 0.731306 | 0.693540 | 0.565552 | 0.519675 |
| single / utility_no_coverage | 0.777566 | 0.682207 | 0.607339 | 0.545396 | 0.514621 |
| double / fixed | 1.029235 | 0.938743 | 0.868336 | 0.774216 | 0.666927 |
| double / utility_open | 1.029235 | 0.938743 | 0.868336 | 0.699682 | 0.586924 |
| double / utility_mixture | 1.029235 | 0.938743 | 0.868336 | 0.711247 | 0.586532 |
| double / utility_no_coverage | 1.029235 | 0.884195 | 0.804353 | 0.713474 | 0.598331 |
| null / fixed | 0.503477 | 0.502160 | 0.502008 | 0.500596 | 0.501962 |
| null / utility_open | 0.503477 | 0.502160 | 0.502008 | 0.502678 | 0.497461 |
| null / utility_mixture | 0.503477 | 0.502160 | 0.502008 | 0.497803 | 0.488668 |
| null / utility_no_coverage | 0.503477 | 0.501364 | 0.499765 | 0.494141 | 0.486499 |
| graded / fixed | 0.799339 | 0.771365 | 0.753923 | 0.712490 | 0.673606 |
| graded / utility_open | 0.799339 | 0.771365 | 0.753923 | 0.709685 | 0.660963 |
| graded / utility_mixture | 0.799339 | 0.771365 | 0.753923 | 0.710336 | 0.668920 |
| graded / utility_no_coverage | 0.799339 | 0.774478 | 0.749982 | 0.716688 | 0.668017 |

## Coverage and computation

The coverage variants reserve 28 of 64 slots and guarantee at least three
observations per cell. Only remaining slots maximise the rounded utility score.
The following minimum cell counts are post-run diagnostics, averaged across all
worlds. Timing includes Python instrumentation and common companion bookkeeping;
it is not a production latency benchmark.

| Policy | Minimum cell count | Choice seconds | Execution seconds |
|---|---:|---:|---:|
| fixed | 8.000 | 0.000021 | 0.386264 |
| random | 4.281 | 0.000024 | 0.390095 |
| native_uncertainty | 0.016 | 0.002768 | 0.391801 |
| inspector_spend | 2.133 | 0.061567 | 0.453852 |
| utility_closed | 3.172 | 0.009704 | 0.399558 |
| utility_open | 4.430 | 0.009743 | 0.402311 |
| utility_mixture | 3.461 | 0.010033 | 0.402933 |
| utility_no_coverage | 2.586 | 0.010113 | 0.402385 |

## Verification and limits

Nine fixtures passed before pilot seeds ran. They validate native lookahead against
actual cloned updates, second-moment effects, model evidence and rejection, coverage,
causal and held-out isolation, all-arm replay, corruption rejection and separate
attribution gates. The independent auditor imports neither runner nor adapter.
It reconstructs model evidence using cumulative likelihoods and Beta normalisers,
utility using joint query/target outcome probabilities, and all metrics and gates.
The unchanged native engine replays all 65,536 actual updates and checkpoints.
The old zero-threshold information arm retains its 1e-11 ranking tolerance; new
utility choices use the predeclared 12-decimal ranking and cell-ID tie-break.
The saved artifact is counted and hash-checked in separate processes.

This is a myopic one-step objective with known native smoothing/decay, fixed raw
representation and a supplied change boundary. It includes no structural reviews,
steering, hypothesis discovery or task-dependent query costs. Four paired conditions
are one task family. Any broader claim needs untouched confirmation seeds and a
second task family; multi-review integration and production compute costs remain open.
No native promotion follows automatically, and the previous negative pilot is retained.

## Reproduction

Run from the repository root with a fresh output directory:

```sh
python3 -m unittest discover -s butterfly -p 'test_native_utility.py' -v
python3 butterfly/run_native_utility.py --out /tmp/native-utility-replay --freeze
python3 butterfly/run_native_utility.py --out /tmp/native-utility-replay
python3 butterfly/audit_native_utility.py --out /tmp/native-utility-replay
python3 butterfly/report_native_utility.py --out /tmp/native-utility-replay
```

The runner refuses to overwrite a started attempt. Timings vary on replay.
