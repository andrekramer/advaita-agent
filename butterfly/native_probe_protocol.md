# Native observation selection: bounded usefulness pilot

Prospective protocol · 30 November 2026 · Written before implementation/outcomes.

## Question and scope

Does the optional proposal inspector choose observations that improve the native
Advaita learner's predictions, accounting for observation cost? Hypothesis
certainty alone does not count as native learning. Use the frozen
`ProposalInspector` and `DirectionStrengthLearner`, with no posterior injection,
native code edits or steering. This is a new binary cell-fault task, independent
of the temporal/viewpoint pilots, but deliberately bounded and synthetic.

## Task, acquisition and candidate family

Use 32 seed units, 74000–74031. Each seed supplies eight equally weighted target
contexts: x=[0..3,0], action=0..1. The target is the native composite output.
Acquire 16 Bernoulli(.1) outcomes per context (128 rows), independently sampled.
Use `StructuralLearner([3,5],7,variant='raw')` and public `train_upper`, then wrap
in `DirectionStrengthLearner`. The raw composite representation is supplied,
not discovered. Local labels are independent Bernoulli(.5) distractors and have
no predictive information about faults. Native observation still receives its
ordinary complete three-output row. Acquisition and its cost are common to arms.

For each seed pair three conditions with identical acquisition and random numbers:

- `single`: one uniformly selected cell changes from probability .1 to .9.
- `double`: two distinct uniformly selected cells change; no candidate is correct.
- `null`: no cell changes.

Supply the same nine hypotheses and uniform prior in every condition: no fault,
or exactly one fault at each of eight cells. Forecasts are .1 for healthy and .9
for faulty cells. This model language and noise rates are supplied; no truth,
condition label or fault identity reaches a selector. `double` deliberately
tests misspecification. `null` is the no-change control. Candidates depend only
on the declared task language and common acquisition history, not test labels.

## Policies, costs and native updates

Give every arm 64 elapsed ticks and a ceiling of 64 observations, each costing
one unit. Each chosen query reveals only its current context's potential row.
Generate a common 64-by-eight potential-outcome table per condition, independent
across time/context and shared across policies. Local distractors and random
query schedules are shared across conditions. Take no structural reviews during
this short episode: the inspector's semantic lifetime is one fixed-meaning
episode. Review/rebinding compatibility was tested separately, not here.

Compare six arms:

1. `passive`: no new labels; call native observe with None on every tick so its
   memory ages normally. This is a zero-cost reference, not a matched-count arm.
2. `fixed`: balanced round-robin over all eight cells, with a seed-specific
   shuffled order committed before outcomes. Given the uniform task/prior this
   is a strong response-independent coverage baseline.
3. `random`: uniform sampling with replacement, schedule committed beforehand.
4. `native_uncertainty`: choose maximum entropy of the current native composite
   prediction, with cell-ID tie-breaking. No hypothesis truth is supplied.
5. `inspector`: existing recommendation, full-hypothesis information per cost,
   minimum information .01 bit. On abstention obtain no label and age native
   memory with None. This is the primary proposed policy.
6. `inspector_spend`: diagnostic ablation with minimum information zero. If the
   inspector nevertheless abstains numerically, use the fixed schedule at that
   tick. It spends all 64 units. It cannot rescue a failed primary-policy claim.

All queries are selected before revealing their label. For a selected query,
explicitly record its binary composite outcome in a companion and pass the same
complete row to native observe exactly once. Every non-passive control has the
same companion hypotheses and posterior bookkeeping, but explicitly chooses
its own probe. Native outputs always come from native predict, never the
companion mixture. Provenance IDs distinguish acquisition, query and held-out
data. Probe costs exclude the common initial acquisition and evaluation labels.

Capture native checkpoints and companion weights at ticks 0,8,16,32,64.
Run all 64 ticks even if a policy abstains, so decay/time are comparable.
Record query choices, revealed rows, pre-query expected information, weights,
spent budget, native checkpoint hashes, and choice/execution timing. Wall times
include Python instrumentation and shared companion bookkeeping; they are
descriptive, not a production latency benchmark. Report deterministic numbers
of context scores used by each policy as an additional overhead measure.

## Common held-out task and analysis

After trajectories are complete, evaluate all saved checkpoints on the same
fresh 256 outcomes per context (2,048 labels per condition). No held-out label
enters either learner or selection. Primary metric: mean native composite
log loss in bits across all eight contexts at tick 64. Secondary metrics:
native expected log loss under the simulator probabilities, Brier score,
per-context losses, learning curves, companion mixture loss, actual probe cost,
and maximum candidate posterior. Save both learners' forecasts separately.
Report every condition and seed; no exclusions or replacement seeds.

For paired intervals, resample the 32 seed units 2,000 times, RNG seed 98011,
percentile indices 49 and 1949. Keep conditions separate. Fixed/random gains
are baseline loss minus inspector loss, positive favoring inspector. All gates
are exploratory; the two success routes below are predeclared alternatives,
not multiplicity-adjusted confirmatory tests.

## Prospective decision gates

- `integrity`: all budgets, causal-choice/unchosen-label isolation, held-out
  separation, saved-record counts and native replay checks pass.
- `native_superiority`: on single faults, inspector gains at least .02 bit
  versus both fixed and random, with positive lower paired bounds for each.
- `native_economy`: alternatively, on single faults inspector uses at most 48
  queries on average, loses no more than .01 bit against fixed at tick 64, and
  improves over passive by at least .02 bit with a positive lower paired bound.
- `robustness`: inspector loss is no more than .02 bit above fixed in each of
  double and null conditions. These are mean-loss guards, not confidence bounds.

Call the primary policy useful in this supplied task only if integrity and
robustness pass and either native superiority or native economy passes.
Report diagnostic arms even if they win. Failed gates are results, not grounds
for retuning or extending seeds. Companion-only improvement does not satisfy
any native usefulness gate. No automatic native adoption follows this pilot.

## Freeze, execution and independent reconstruction

Before declared seeds run, implement deterministic fixtures using other seeds,
including hidden/future/held-out isolation and wrong-family cases. Freeze this
protocol, runner, auditor, tests, and all reused native modules. Generate/save
all world tables, acquisition, schedules and held-out labels, plus trajectories,
checkpoints, metrics and artifact hashes. Buffer complete compressed artifacts
and verify nonempty record counts after writing and in a separate process.

The auditor must not import the runner or proposal adapter. It may import the
unchanged native learner to replay chosen rows. Independently reconstruct
candidate weights from accumulated likelihoods, entropy-based information,
choices, native checkpoints/forecasts, costs, held-out scores and gates.
Use supplied models as an explicit limitation. Confirmation on new seeds and a
second task family, broader candidate generation and multi-review operation
remain later work.
