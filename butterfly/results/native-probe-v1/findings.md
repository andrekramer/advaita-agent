# Native observation selection: first usefulness pilot

30 November 2026 · Prospective protocol, frozen sources and independently reconstructed outcomes.

**The primary inspector policy did not meet the bounded native usefulness criteria.**

This tests whether selecting observations helps native prediction. Companion hypothesis
confidence and mixture predictions are scored separately and never replace native outputs.

## Design and evidence

Thirty-two paired seed units each supply single-fault, two-fault and no-change conditions:
96 worlds and 576 policy trajectories. Each begins with the same 128 acquisition rows
within its seed, then receives 64 elapsed ticks and at most 64 new observations.
The common held-out target has 256 fresh labels at each of eight composite contexts.
Queries cost one unit; passive has zero cost and is a reference, not a matched-count arm.

The native raw composite representation and nine candidate hypotheses are supplied.
No native code or default changed. There are no structural reviews during this short
fixed-meaning episode. The two-fault condition deliberately omits the truth from the
candidate family. Only the selected context outcome enters either learner.

See the [protocol](../../native_probe_protocol.md), [source manifest](manifest.json),
[case records](cases.jsonl.gz), [summary](summary.json), and [independent audit](audit.json).

## Native and companion predictions at tick 64

All losses are mean held-out bits per composite prediction; lower is better.
Queries are actual mean usage. Conditions share seed units and are analysed separately.

### single

| Policy | Native loss | Companion loss | Queries |
|---|---:|---:|---:|
| passive | 0.750939 | 0.719960 | 0.00 |
| fixed | 0.583110 | 0.463502 | 64.00 |
| random | 0.589343 | 0.463512 | 64.00 |
| native_uncertainty | 0.634111 | 0.558499 | 64.00 |
| inspector | 0.644066 | 0.463509 | 8.62 |
| inspector_spend | 0.518279 | 0.463501 | 64.00 |

### double

| Policy | Native loss | Companion loss | Queries |
|---|---:|---:|---:|
| passive | 0.987164 | 0.930305 | 0.00 |
| fixed | 0.665504 | 0.707973 | 64.00 |
| random | 0.679580 | 0.741222 | 64.00 |
| native_uncertainty | 0.807840 | 0.792429 | 64.00 |
| inspector | 0.880127 | 0.779034 | 6.41 |
| inspector_spend | 0.752219 | 0.779207 | 64.00 |

### null

| Policy | Native loss | Companion loss | Queries |
|---|---:|---:|---:|
| passive | 0.514494 | 0.508524 | 0.00 |
| fixed | 0.495891 | 0.463383 | 64.00 |
| random | 0.495989 | 0.468451 | 64.00 |
| native_uncertainty | 0.484036 | 0.523644 | 64.00 |
| inspector | 0.500660 | 0.463396 | 29.50 |
| inspector_spend | 0.491475 | 0.463356 | 64.00 |

## Predeclared decision

| Gate | Outcome |
|---|---|
| integrity | PASS |
| native_superiority | FAIL |
| native_economy | FAIL |
| robustness | FAIL |
| useful_in_supplied_task | FAIL |

Single-fault native gain is baseline loss minus inspector loss, so positive favors
the primary inspector. Intervals are paired 95% bootstrap intervals over the 32 seed
units (2,000 resamples). They are exploratory and unadjusted for multiplicity.

| Baseline | Inspector gain (bits) | Paired interval |
|---|---:|---|
| fixed | -0.060957 | [-0.067404, -0.054271] |
| native_uncertainty | -0.009956 | [-0.049059, 0.028002] |
| passive | 0.106873 | [0.096237, 0.117906] |
| random | -0.054723 | [-0.064332, -0.044825] |

The superiority gate requires at least .02 bit gain with positive lower bounds versus
both fixed and random. The alternative economy gate requires at most 48 queries,
no more than .01 bit loss versus fixed, and at least .02 bit gain over passive with
a positive lower bound. Robustness permits at most .02 bit mean harm versus fixed
in each of double and null. A diagnostic arm cannot rescue a failed primary policy.

## Learning curves and post-run diagnostics

Single-fault native losses at common elapsed ticks (budgets have the same ceiling):

| Policy | Tick 0 | Tick 8 | Tick 16 | Tick 32 | Tick 64 |
|---|---:|---:|---:|---:|---:|
| passive | 0.785919 | 0.780704 | 0.775672 | 0.766265 | 0.750939 |
| fixed | 0.785919 | 0.734186 | 0.690473 | 0.641223 | 0.583110 |
| random | 0.785919 | 0.744976 | 0.703223 | 0.647330 | 0.589343 |
| native_uncertainty | 0.785919 | 0.761434 | 0.738933 | 0.688661 | 0.634111 |
| inspector | 0.785919 | 0.662887 | 0.647925 | 0.645407 | 0.644066 |
| inspector_spend | 0.785919 | 0.647222 | 0.581842 | 0.539723 | 0.518279 |

The following fault-query counts use scorer-only truth after execution. They are
descriptive diagnostics, not inputs to policies or additional success gates.

| Policy | Queries at faulty cell | Maximum candidate posterior |
|---|---:|---:|
| passive | 0.000 | 0.111111 |
| fixed | 8.000 | 0.999952 |
| random | 7.531 | 0.999042 |
| native_uncertainty | 22.469 | 0.633925 |
| inspector | 4.562 | 0.998912 |
| inspector_spend | 59.906 | 1.000000 |

The inspector optimises uncertainty over explanations. Native probability estimates
retain their own outcome evidence and require observations to change. Stopping after
identification therefore need not provide enough evidence for native adaptation.
The zero-threshold spend arm separates that stopping rule from the default policy;
native uncertainty is a candidate-free adaptive control.

On single faults, the spend-all arm takes 43.844 queries on average
with expected information below 1e-11 bit. It deliberately keeps collecting after
near-certainty. The independent policy check cannot distinguish rankings below that
numerical tolerance, although native replay of the recorded choices is exact.
This diagnostic is not a validated stopping or robustness policy.

## Computation and verification

Mean per-trajectory timings across all worlds are descriptive seconds on this run.
Execution includes shared companion bookkeeping, checkpoint serialization and Python
instrumentation; choice timing excludes that shared work. These are not production
latency measurements. A context information score costs more than a native entropy score.

| Policy | Choice seconds | Execution seconds | Context scores |
|---|---:|---:|---:|
| passive | 0.000015 | 0.163617 | 0 |
| fixed | 0.000025 | 0.537229 | 0 |
| random | 0.000031 | 0.539063 | 0 |
| native_uncertainty | 0.003882 | 0.540440 | 512 |
| inspector | 0.082836 | 0.302039 | 512 |
| inspector_spend | 0.084093 | 0.622760 | 512 |

Nine contract fixtures passed before pilot seeds ran. The independent auditor imports
neither runner nor adapter: it reconstructs world tables, cumulative likelihoods,
information through entropy differences, policy optimality, costs, metrics and gates.
It reuses the frozen native engine to replay all 36,864 choices and native checkpoints.
Information ties are accepted within 1e-11 bit across the independent entropy and KL
calculations; the recorded tie choice is replayed exactly for native-state checks.

The complete compressed artifact is read back and counted. Sources and artifact hashes
are checked again by the auditor and this reporter. Held-out labels never update
either learner. No seed is excluded or replaced, and failed gates are retained.

## Limits and next decision

This result does not support adopting the default inspector as a useful native observation policy.
It does not negate the engineering compatibility result. Supplied representation,
known .1/.9 noise, supplied candidates, eight equally weighted cells, one short
episode and no structural reviews restrict the claim. The two-fault stress condition
is only one form of misspecification. This is an exploratory pilot, not confirmation.

Any follow-up should retain fixed, random and native-uncertainty controls and target
downstream native prediction, including the evidence needed after identification.
Freeze a new policy and protocol before new outcomes; do not retune this result.
Confirmation on unseen seeds and a second task family remains separate work.

## Reproduction

From the repository root, using a fresh output directory:

```sh
python3 -m unittest discover -s butterfly -p 'test_native_probe.py' -v
python3 butterfly/run_native_probe.py --out /tmp/native-probe-replay --freeze
python3 butterfly/run_native_probe.py --out /tmp/native-probe-replay
python3 butterfly/audit_native_probe.py --out /tmp/native-probe-replay
python3 butterfly/report_native_probe.py --out /tmp/native-probe-replay
```

The runner refuses to overwrite a started attempt. Timings vary across replays.
