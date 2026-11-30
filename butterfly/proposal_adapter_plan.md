# Optional proposal inspector: implementation and compatibility plan

30 November 2026 · Engineering integration following the three butterfly pilots.

Implement an optional companion for `DirectionStrengthLearner`. Native observe,
review, prediction, steering and checkpoint methods remain untouched. The new
module must not import experiment code or execute probes. Callers supply named
hypotheses, Bernoulli forecasts for named native prediction cells, explanatory
assumptions and evidence identities. Binary outcomes match the current native
interface; continuous visibility models are not silently converted into it.

## Contract

- Inspection is detached and read-only for both native and companion state.
  Return native per-bank direction/strength separately from hypothesis weights,
  individual forecast distributions, mixture predictions and expected full-
  hypothesis information gain. Recommend an affordable probe by gain per cost,
  with explicit abstention, minimum gain and a finite integer cost budget.
- Selecting a probe records the caller's choice and freezes pre-outcome forecasts.
  It reserves cost but makes no environment call or native command. Record its
  result once, account for actual cost, and update only companion hypothesis
  weights. Keep individual and mixture log losses separate from posterior KL.
- Assess recorded updates on caller-supplied, separately identified held-out
  outcomes using frozen before/after forecasts. Do not learn from assessment
  labels. Report signed predictive gain, including negative results; information
  gain is not a promise of task improvement.
- Bind meanings with the existing canonical cell bindings and semantic
  fingerprint helper. Require a new companion after any native review, even if
  current meanings match. This conservative lifetime prevents unnoticed changes
  and reversions between inspections. Also abstain on changed meanings, expiry
  or clock rewind. Stale delivered results still incur cost but do not update.
- Persist the companion separately, with an exact hash of the paired native
  checkpoint. Restore only against that native state. Preserve pending requests,
  weights, budgets, evidence identities and event history. No native promotion,
  automatic rebinding or hidden posterior injection.

Evidence IDs support provenance and prevent replay/double counting within a
companion; they do not prove that caller-provided labels were independently
sampled. The caller owns task meaning, candidate adequacy and real probe costs.

## Verification before claiming compatibility

Use deterministic contract fixtures for analytic Bayesian updates/information,
detached inspection, rejection without mutation, duplicate evidence, cost
reservation/cancellation/exhaustion, stale meanings and review expiry, negative
held-out benefit, and exact paired restart including a pending request.

Then run paired native continuations on the first saved memory-lifecycle seed
(1900), using its repeated, forms and rare histories, each for 2,048 observations.
Compare no-command, meaning-bound cell-command and channel protection/plasticity
schedules. One twin gets ordinary native calls; the other gets the same calls
plus companion inspection, explicit recording and paired restarts. Compare emitted
predictions, structural reviews, commands and full native checkpoints throughout.
Use saved observations and acquisition data, not new task labels. Record sidecar
closures and evidence updates separately from native equality.

This verifies non-interference and engineering contracts. It does not evaluate
an active probe policy's usefulness in a new task family. That remains a later
bounded study before automatic selection or native architecture promotion.
