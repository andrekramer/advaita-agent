# Optional hypothesis inspection and probe proposals

`advaita.proposals.ProposalInspector` is an opt-in companion to
`DirectionStrengthLearner`. It reads native cell inspection and keeps its own
hypotheses, budgets and evidence records. It never calls native learning,
structural review, steering or environment actions. Import it explicitly; native
defaults and existing checkpoint schemas are unchanged.

## Input and output

The caller supplies at least two named hypotheses and their probability of
outcome 1 for every named probe. A probe names a native channel/input/action,
a question, and a positive integer cost. Hypothesis priors must be positive;
probabilities must be in `[1e-12, 1-1e-12]`. Finite integer budgets count caller-
defined cost units. Assumptions and history IDs make the proposal's basis explicit.
This first adapter handles native binary outcomes. Continuous Gaussian models
from the viewpoint experiment are not automatically converted into it.

`inspect()` returns detached native per-bank direction/strength, meaning bindings,
candidate and mixture distributions, pairwise forecast differences, hypothesis
weights, expected information gain, affordability and an optional recommendation.
It maximises expected full-hypothesis information per cost above the supplied
minimum gain, with a deterministic ID tie-break. An abstention reason identifies
pending work, insufficient budget, insufficient information or an inactive binding.
Inspection changes neither native nor companion state.

Hypothesis weight is separate from native evidence strength. The native probability
is a current-state diagnostic before next-tick decay, not a prediction replay of
a later `observe` call. Expected information and posterior KL do not promise a
beneficial downstream prediction change.

## Example: explicit caller-owned observation

```python
from advaita.proposals import ProposalInspector

# learner is an existing DirectionStrengthLearner, normally just after a review.
inspector = ProposalInspector(
    learner,
    probes=[dict(id="local", question="Which outcome does this cell favor?",
                 channel=0, x=[0, 0], action=0, cost=1)],
    hypotheses=[
        dict(id="low", explanation="Outcome zero remains more likely",
             prior=1, probabilities={"local": .1}),
        dict(id="high", explanation="Outcome one is now more likely",
             prior=1, probabilities={"local": .9}),
    ],
    history_ids=[],  # Supply actual evidence identities when fitting candidates.
    assumptions=["These supplied alternatives remain stationary until the next review."],
    budget=4,
    through_tick=learner.tick + 32,
)
packet = inspector.inspect()
if packet["proposal"] is not None:
    inspector.select("probe/1", reason="Caller chooses the recommended observation")
    # Caller obtains the matching binary observation. No action runs automatically.
    outcome = 1  # Example fixture; replace with the actual observed outcome.
    event = inspector.record("probe/1", outcome_id="observation/1", outcome=outcome)

    # A separate, fresh downstream observation scores the recorded update.
    assessment = inspector.assess("probe/1", task="A later observation of the same cell",
        observations=[dict(id="held-out/1", probe_id="local", outcome=0)])
    assert assessment["predictive_gain_bits"] < 0  # Information can hurt this outcome.
```

The example's labels and hypotheses are supplied fixtures, not evidence of useful
learning. The caller remains responsible for matching a result to its selected
probe and deciding separately whether any observation should enter native learning.
The companion does not reconstruct labels from a native inspection or automatically
forward its labels to `learner.observe`.

## Request and evidence lifecycle

`select(request_id, reason=..., probe_id=None)` freezes the current candidate
forecasts, mixture, native diagnostic, hypothesis weights and history identities.
It reserves cost. Without an explicit probe it uses the recommendation; callers
may explicitly choose an affordable control probe even when expected information
is below the recommendation threshold. Only one request can be pending.

`record(request_id, outcome_id=..., outcome=0|1)` scores those frozen forecasts,
charges the delivered observation, and updates only companion weights. Results
include candidate and mixture log loss, pairwise observed butterfly ratios and
likelihood gains, native-snapshot diagnostic loss, and posterior KL. A repeated
request or reused evidence identity is rejected before companion mutation.

`cancel(request_id, cost_incurred=..., reason=...)` releases the reservation;
the caller explicitly reports whether the cost was actually incurred. Request IDs
remain used even after cancellation. `close(reason)` stops new proposals; an
already delivered result can still be accounted for without updating hypotheses.

`assess(request_id, task=..., observations=...)` records one held-out assessment
per delivered, used update. Each observation supplies an ID, probe ID and binary
outcome. It evaluates the exact before/after distributions for that update, not
whatever posterior later happens to be current. Positive gain means lower mean
held-out log loss after updating; negative gain is retained. Assessment labels
do not update hypothesis weights. They cannot subsequently be presented as fresh
update labels, and update/history labels cannot be reused for assessment.

Evidence IDs use the existing `EvidenceLedger`; identity checks are local to this
companion. They cannot establish statistical independence or validate arbitrary
caller provenance. Budget and evidence continuity across a fresh binding are
caller responsibilities. No new binding is created automatically.

## Meaning and lifetime

Bindings use the native canonical cell membership/dependencies and existing
`fingerprint` helper. Numeric group renaming that preserves membership does not
by itself invalidate the binding. Changed cell meanings or output dependencies
do. Expiry is inclusive through `through_tick`; a later tick abstains.

Any new native review ends this companion's usable lifetime, even if its present
bindings happen to match. The review index prevents silently accepting an
unobserved change and reversal between inspections. This is deliberately
conservative. Construct a fresh companion explicitly after reviewing its new
assumptions and provenance. Direct mutation of native internals is outside the
operating contract; tests use it only to isolate semantic edge cases.

If a selected result arrives after a review, expiry or meaning change, recording
it still charges its cost and saves losses, but marks it discarded and leaves
the posterior unchanged. Downstream assessment requires a live binding and a
used update. Invalid operation/input errors are rejected before state mutation.

## Checkpoints and validation

Save the ordinary native checkpoint and `inspector.checkpoint()` together. The
companion checkpoint includes a hash of the exact native bytes, its separate
posterior, pending request, costs, provenance and records. Restore with:

```python
from advaita.direction_strength import DirectionStrengthLearner

native_bytes = learner.checkpoint()
companion_bytes = inspector.checkpoint()
restored = DirectionStrengthLearner.restore(native_bytes)
restored_inspector = ProposalInspector.restore(restored, companion_bytes)
```

A mismatched native state is rejected. Restoring trusted local checkpoints is
supported, including pending and expired requests; malicious checkpoint validation
is outside scope. The companion is synchronous and assumes the native learner
does not mutate concurrently during a call or paired checkpoint capture.

Run `python3 -m unittest discover -s checks -p 'test_proposals.py' -v` for contract
fixtures. The [compatibility plan](../butterfly/proposal_adapter_plan.md) uses saved
histories to check prediction, review, steering and checkpoint equality against
native twins. [Verification findings](../butterfly/results/proposal-inspector-v1/findings.md)
record the executed checks and their limits. Compatibility is not evidence that
the recommended probe policy improves an independent task family; that test and
any automatic native adoption remain separate work.
