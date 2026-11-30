# Native predictive utility with coverage: prospective follow-up

30 November 2026 · Written after the negative native-probe-v1 pilot, before this
follow-up's implementation or outcomes. This is a new policy, not a revision of
the previous results. Keep all previous sources/artifacts unchanged.

## Question and task

Can selecting observations for native predictive improvement, with continuing
coverage and an alternative to the supplied candidate family, improve native
prediction at a fixed budget? Does the supplied hypothesis family add value over
a simpler flexible model? Do not inject either posterior into native predictions.

Use fresh seeds 75000–75031, never used in native-probe-v1. Retain the previous
generator's eight equally weighted composite contexts, 128 healthy acquisition
rows (16/cell), supplied raw representation, independent local distractors,
64 elapsed query ticks, 64-unit ceiling and common fresh held-out labels
(256/cell). Use the same generator streams and frozen acquisition/native code.
Retain `single`, `double` and `null`; add `graded`, the same two selected cells
as double but with true probability .55 instead of .9. Healthy cells remain .1.
The graded condition is a new probability-misspecification stress test, not a
second independent task family. Pair all four conditions within seed.

## Observer models, distinct from native evidence

Every new policy tracks two supplied statistical models from selected query
labels only. The common acquisition stays in native memory, but is not treated
as fresh post-change evidence. The possible change boundary is supplied to all.

- Closed family C: unchanged ProposalInspector with nine equal-prior hypotheses
  (no fault or one .9-probability fault); all other probabilities .1.
- Flexible family O: independent Beta(1,1) probability at each cell. Update only
  the selected cell's counts. This permits multiple faults and intermediate rates.

For C use its posterior mean mC and second moment vC of the cell's Bernoulli
parameter. For O with a=1+successes and b=1+failures, mO=a/(a+b) and
vO=a(a+1)/((a+b)(a+b+1)). Here v denotes the second moment, not variance.
Give C and O equal model prior probability. Update their relative model weight
by each chosen label's pre-label predictive likelihood (Bayesian model averaging).
The mixture mean and second moment are weighted averages of these moments.
No unchosen, future, held-out or simulator-truth value enters either model.

## Native one-step utility

Read native public cell inspection only. Apply the exposed fast/slow half-life
decays to its success and mass totals to predict next-tick evidence S,N. With
native Beta(1,1) smoothing, pNone=(S+1)/(N+2), p0=(S+1)/(N+3), p1=(S+2)/(N+3).
Verify these against cloned native observe calls in fixtures. No hypothetical
label is added to the live native learner.

For the chosen observer model's m=E(theta), v=E(theta²), define q1=v/m and
q0=(m-v)/(1-m). Score the cell by

    U = [CE(m,pNone) - m*CE(q1,p1) - (1-m)*CE(q0,p0)] / 8

where CE is binary cross entropy in bits. This integrates a future independent
target label and the potential training label under the same uncertain theta.
The second moment is necessary; plugging in the mean alone discards uncertainty.
Other cells experience the same decay whether this cell is queried or not.
This is a one-step myopic native prediction objective, not an oracle or a
long-horizon planner. Known native smoothing/decay and fixed raw semantics are
explicit assumptions. Score all eight cells, round to 12 decimals for ranking,
then break ties by cell ID. Spend the full budget, even if all scores are negative.

## Coverage and arms

Coverage uses the seed-specific shuffled order already supplied to fixed sampling.
For the first 16 ticks, take two complete round-robin passes. Thereafter ticks
20,24,...,64 are coverage slots, continuing that same order with a separate
cursor. The remaining 36 ticks use the utility score. Thus every cell receives
at least three observations, without using truth. Keep all native update rules
and the inspector module unchanged. Explicitly record the chosen composite label
and pass its complete row to native observe once.

Eight arms, each with 64 observations and elapsed ticks:

1. `fixed`: unchanged balanced coverage schedule.
2. `random`: unchanged precommitted uniform schedule.
3. `native_uncertainty`: unchanged native entropy selector.
4. `inspector_spend`: unchanged full-budget information selector from v1.
5. `utility_closed`: native utility under C plus coverage.
6. `utility_open`: native utility under O plus coverage; simple-model control.
7. `utility_mixture`: primary policy, native utility under model averaging plus coverage.
8. `utility_no_coverage`: same model-averaged utility without mandatory coverage.

New arms track both models for audit regardless of which one drives selection.
Baseline arms retain their original bookkeeping. Native predictions always come
from the native learner. Keep checkpoint curves at ticks 0,8,16,32,64; no reviews
or native steering during the episode. Save per-cell counts, model weights,
predicted utility, observer moments, coverage choices, costs and timings.

## Analysis and predeclared decision

Primary outcome: native held-out composite log loss at tick 64. Reuse v1 scoring
and report native expected loss, Brier score, per-cell losses, learning curves,
costs and descriptive compute overhead. Label the original inspector mixture
metric as the *closed-family* forecast, even for new policies. Additionally
score flexible and model-averaged forecasts, separately from native predictions.

Use paired seed bootstrap intervals: 2,000 resamples, RNG 98012, sorted indices
49 and 1949, separate by condition. Positive gain means baseline loss minus
primary-policy loss. No exclusions, threshold changes, extra seeds or reruns to
rescue failed criteria. This remains an exploratory follow-up, not confirmation.

- `integrity`: fixture isolation, exact native replay, independently reconstructed
  models/utilities/choices/metrics, 64-unit budgets, coverage and saved counts pass.
- `native_gain`: utility_mixture improves by at least .02 bit versus both fixed
  and random in each of single and double, with positive lower paired bounds.
- `robustness`: mean harm versus fixed is at most .02 bit in each of null and graded.
- `hypothesis_added_value`: average utility_open loss minus utility_mixture loss,
  averaging single and double within each seed, is at least .005 bit with a
  positive lower paired bound. This is a separate attribution gate.

Call the primary policy useful in these supplied tasks only if integrity,
native_gain and robustness pass. Claim added value from the supplied hypothesis
family only if hypothesis_added_value also passes. If the simpler open model
matches or wins, report that; predictive utility is not unique to butterfly
coordinates. Report all ablations, including coverage failures or costs.

## Freeze, audit and limits

Use non-pilot fixtures, then freeze protocol, new runner/auditor/tests, reused v1
runner/auditor and all native modules before any declared seed runs. Save complete
buffered artifacts, verify counts after write and in a separate process. The
auditor imports neither runner nor adapter. Reuse the prior independent world
and score helpers where appropriate; reconstruct model evidence from cumulative
likelihoods and Beta normalisers, and derive expected loss from joint outcome
probabilities. Replay native states with the unchanged native engine. Retain the
1e-11 information-ranking tolerance for the old zero-threshold diagnostic.

Test no hidden/future/held-out access, model-moment correctness, model rejection
under conflicting cells, utility versus exact cloned updates, coverage, restarts
of native snapshots, rejection of corrupted records, and attribution gates.
Correct implementation defects before freezing; preserve any failed full attempt.
This round does not promote code into native learning, discover representations,
validate multi-review operation or establish benefit on a second task family.
