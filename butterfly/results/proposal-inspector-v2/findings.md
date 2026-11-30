# Optional proposal inspector: engineering verification

30 November 2026. Implementation follows the
[prospective plan](../../proposal_adapter_plan.md) and the three-pilot synthesis.
This is an optional native integration with supplied binary hypotheses, not a
fourth empirical learning pilot.

## Implementation

[`ProposalInspector`](../../../advaita/proposals.py) is a separate companion
to `DirectionStrengthLearner`. It exposes native cell direction/strength alongside
candidate and mixture forecasts, pairwise differences, expected full-hypothesis
information and cost. Callers explicitly select and provide observations. Only
the companion's hypothesis weights change. Held-out assessment scores each
update's frozen before/after predictions without learning from those labels.

Budgets reserve pending costs and account for delivered or cancelled work.
Evidence identities prevent local replay and assessment/training overlap. Native
semantic bindings and review boundaries determine lifetime; stale deliveries are
charged but discarded for updating. Checkpoints bind companion state to exact
native bytes, including a pending request. See the
[API guide](../../../docs/proposal-inspector.md) for the operating contract.

## Contract fixtures

All 16 tests passed before freezing the compatibility run. They cover analytic
information and Bayesian updating, likelihood/butterfly-ratio equivalence,
cost-sensitive recommendations, detached inspection, invalid-input rejection,
budget reservation/cancellation/exhaustion, evidence reuse, meaning changes,
equivalent numeric renaming, review/expiry boundaries, paired restart and
extreme priors. Held-out tests include negative benefit and attribution to an
earlier update after a later reversal.

The [reviewable example](../proposal-inspector-v1/example.json) uses two supplied probabilities, .1 and .9,
with equal priors. Expected information is .531004 bits. Observing outcome 1
gives the high hypothesis posterior weight .9 and mixture probability .82.
A fresh outcome 0 then scores **−1.473931 bits** of predictive gain. Native state
is unchanged. These are deterministic fixtures, illustrating why information
gain must be kept separate from downstream benefit.

## Paired saved-history verification

The sources and saved input data are frozen in [manifest.json](manifest.json).
The declared run uses seed 1900, histories repeated/forms/rare, and three schedules:
ordinary continuation, meaning-bound cell commands, and channel protection with
plasticity. Each trajectory contains 2,048 observations and 32 reviews. One native
twin receives additional companion operations; both receive identical native
calls and saved labels. Checkpoint equality is asserted before and after every
observation and after reviews/commands, along with prediction and review equality.
Paired restarts also exercise pending companion requests.

The first execution passed its live comparisons but failed to preserve the case
records: its compressed case file was empty. That attempt is retained under
[`proposal-inspector-v1`](../proposal-inspector-v1/findings.md). The
[recording correction](../../proposal_recording_correction.md) freezes a wrapper
that reuses all compatibility logic and publishes complete compressed bytes,
then reads back and checks the records. **The corrected run passed all nine
continuations and persisted all case evidence.** A separate process recovered
nine cases and 288 companion segments from the 66,595-byte compressed artifact,
verified their hashes and reconciled saved costs and assessment counts.

Native predictions, review results and full checkpoints matched exactly. The
[verification summary](verification.json) and [case records](cases.jsonl.gz)
contain these counts:

| Check or operation | Count |
|---|---:|
| Observations per native twin | 18,432 |
| Structural reviews per twin | 288 |
| Exact native checkpoint comparisons | 37,152 |
| Companion inspections counted in replay | 36,864 |
| Explicit selections, delivered results and posterior updates | 336 each |
| Held-out update assessments | 333 |
| Paired restores | 54 |
| Restores with a pending request | 45 |
| Cell-command opens per twin | 12 |
| Channel commands per twin | 12 |

All 288 companions became inactive at review: 63 reported changed meanings and
225 reported a review boundary with unchanged current meanings. Each repeated
and forms trajectory recorded 32 updates and 32 assessments; each rare trajectory
recorded 48 updates and 47 assessments. Three updates reached the next review
without a later matching assessment and remain unassessed. No new task labels
were acquired. Aggregate counts match the original live-run summary.

All 111 frozen source/input hashes matched after execution, and all 22 original
native files matched their earlier frozen hashes. The three earlier butterfly
pilots' declared source and artifact hashes also remain intact.
[Artifact hashes](artifact_hashes.json) cover the manifest, case records and
verification summary. Both documented Python examples executed successfully.
The original failed recording remains visible; the correction changed neither
the adapter nor the compatibility criteria.

## Interpretation and limits

This checks engineering non-interference under supplied schedules. It does not
estimate active-policy usefulness: hypotheses are fixed .2/.8 fixtures and the
companion reuses matching saved composite observations. Histories share a seed;
they are not independent replications. Assessment values in those traces are
diagnostics, not an unbiased policy-benefit estimate. The replay assertions and
contract fixtures are not an independent empirical auditor like those used for
the three preceding pilots.

The adapter requires caller-supplied alternatives, binary forecasts, provenance
and cost units. Identity checks do not establish statistical independence. It
does not discover hypotheses, learn geometry, resolve unidentifiable source
counts, automatically obtain observations, or promote hypotheses into native
memory. A new binding needs explicit budget/provenance decisions after every
review. Usefulness on another task family remains untested.

## Reproduction

From the repository root:

```sh
python3 -m unittest discover -s checks -p 'test_proposals.py' -v
python3 butterfly/check_proposal_compatibility_v2.py --out /tmp/proposal-replay --freeze
python3 butterfly/check_proposal_compatibility_v2.py --out /tmp/proposal-replay
```

Use a fresh output directory. The runner refuses to overwrite prior cases and
checks source hashes before and after execution. Sources include the unchanged
native modules, reused acquisition code and saved world file. The check compares
the original 22 native file hashes against the prior cell-duration manifest.
