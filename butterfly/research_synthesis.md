# What the butterfly studies establish

30 November 2026 · Three isolated pilots and two native observation-selection studies, with
prospective protocols, frozen sources and independently reconstructed outcomes.
The first three passed their declared gates. The first native study failed its
usefulness criteria; the predictive-utility follow-up passed its bounded criteria.
These studies concern different
supplied worlds and are not independent confirmations of a general method.

## Evidence carried forward

| Pilot | Demonstrated result | Important control or limitation |
|---|---|---|
| [Witness](results/witness-v1/findings.md) | Memory acquired conditional expectations; probing resolved an ambiguity hidden by the current observation schedule. | Disagreement also persisted without learnable signal. Phase and candidate transition laws were supplied. |
| [Lighthouse](results/lighthouse-v1/findings.md) | A learner acquired, retimed and retired periodic components from aggregate brightness, validating edits on fresh observations. | Signed residual selection matched ordinary least squares exactly. Temporary silence caused 13/24 premature retirements and later reacquisition costs. |
| [Viewpoint](results/viewpoint-v1/findings.md) | Learned temporal components plus supplied mask geometry supported efficient discrimination and prediction of changed views. | Co-located emitters remained indistinguishable from one. Class confidence alone sometimes left the crucial visibility assignment unresolved. |
| [Native probe selection](results/native-probe-v1/findings.md) | The inspector efficiently identified supplied explanations, and continued sampling could improve native predictions in the correct family. | The default stopping rule left native forecasts worse than balanced fixed sampling; an omitted true explanation defeated robustness. No primary usefulness gate passed. |
| [Native predictive utility](results/native-utility-v1/findings.md) | At equal query budgets, native-risk selection with coverage and model averaging improved native prediction on fresh single/double-fault seeds and passed stress guards. | Supplied representation and candidate family, one task family, short fixed-meaning episodes. Added value over the flexible-only model was modest and mainly on single faults. |

The strongest new observation is that a useful question can reduce uncertainty
about an intermediate explanation without immediately answering the final class
question. In disjoint-rhythm worlds, the one-step class-information policy never
probed. Full-hypothesis information enabled a short sequence of observations
that resolved visibility. In overlapping worlds the class-only policy identified
the class but predicted the separated side views poorly because it had not
learned which rhythm belonged where.

The joint policy identified all 96 primary viewpoint worlds with confidence at
least .95, using 2.33–2.38 changed-view readings on average versus eight for the
strong fixed schedule. Their held-out predictive losses were very close, with
the fixed schedule slightly better on average. This is a bounded benefit in
probe economy. All policies used the same total observation count and time.

## What the algebra contributes

Sum/difference coordinates preserve the two forecasts, and the butterfly ratio
is an invertible transformation of their likelihood ratio. The work demonstrates
no additional predictive information or unique learning advantage from that
change of coordinates. It supplies a way to describe and inspect comparisons.
Useful behavior comes from candidate representations, remembered temporal
structure, external validation and the choice of what to observe.

## Relationship to the native Advaita learner

The native direction/strength banks retain outcome evidence under named meanings.
The side experiments add finite-window temporal proposals and explicit
alternative explanations of possible observations. Those have different state
and uncertainty semantics. A high posterior on one supplied hypothesis is not
the same thing as strong retained evidence, and neither guarantees that the
candidate family contains a suitable explanation.

The viewpoint pilot already reused the frozen lighthouse learner for temporal
acquisition. That is a demonstrated connection between the two side experiments,
not an integration with the native continuing learner. Native prediction,
inspection, semantic binding and steering remain unchanged.

## Optional integration boundary

The authorised follow-up implements a small optional inspection/proposal adapter
in [`advaita.proposals`](../advaita/proposals.py). Its reviewable output includes:

1. Candidate explanations and the meanings and observation history they depend on.
2. Forecast distributions for each available observation, with ordinary losses
   retained separately from pairwise disagreement.
3. An optional probe proposal, its expected information or predictive benefit,
   cost, budget and the assumptions under which that estimate holds.
4. The selected observation and its result, followed by an attributable update
   and a record of whether the proposed benefit occurred on the downstream task.

The companion exposes explicitly supplied binary alternatives alongside native
inspection. It recommends observations but never executes them or calls native
learning or steering. Outcomes update its separate posterior; fresh held-out
outcomes assess the attributable predictive change, including negative results.
It uses existing semantic fingerprints and requires explicit reconstruction after
every native review. Its checkpoint is paired with exact native state.

The [engineering plan](proposal_adapter_plan.md) checks predictions, memory
updates, structural decisions, command bindings and checkpoint continuations
against native twins on saved histories. The [API guide](../docs/proposal-inspector.md)
documents use, and the [verification findings](results/proposal-inspector-v2/findings.md)
record outcomes and limits. Existing native sources and defaults remain unchanged.

The first compatibility run passed all nine paired continuations: exact native
equality across 18,432 observations, 288 reviews and 54 paired restores. All 16
contract fixtures passed, including negative held-out benefit. The sidecar
reported 336 updates and 333 assessments on reused saved labels. Final artifact
inspection found an empty case file, so that attempt is preserved as incomplete.
A corrected recording run passed the same comparisons, and separate-process
readback verified all nine saved cases and 288 companion records. The adapter
and native sources were unchanged. This supports the optional engineering
boundary, not a new empirical learning advantage.

The first native probe-policy comparison with fixed/random schedules is now
complete, using a common held-out target and explicit costs. It does not support
automatic native adoption, as detailed below. Engineering compatibility alone
does not establish usefulness.

## Native usefulness follow-up

The fault-localisation pilot compared six policies on 32 paired seed units, each
with one fault, two faults outside the candidate family, and no change. Native
predictions remained separate from the companion mixture. Each policy had 64
elapsed ticks and an observation ceiling of 64; representation and candidates
were supplied. No structural reviews occurred in this short episode.

On single faults the default inspector used 8.625 observations and reached
companion loss .463509 bits, nearly identical to fixed sampling's .463502.
Its native loss, however, was .644066 versus fixed's .583110: a .060957-bit
disadvantage, with paired interval [.054271,.067404]. It averaged only 4.5625
observations at the faulty cell. Hypothesis identification stopped before the
native evidence banks had adapted sufficiently. Cost savings failed the
predeclared predictive-loss guard.

The zero-threshold full-budget diagnostic reached native loss .518279 on single
faults, showing a conditional opportunity for observation selection. Much of
that sampling pursued vanishing hypothesis information after near-certainty;
it is not a validated stopping policy. On two faults it lost to fixed sampling
(.752219 versus .665504), while the default inspector was worse still (.880127).
The candidate family could confidently explain only part of the changed world.
The no-change harm guard passed, but overall robustness failed.

The independent auditor reconstructed all 576 trajectories and 36,864 native
checkpoints. No outcome-driven policy change or seed replacement occurred.
The next question is how to select observations for native predictive benefit,
retain evidence collection after identifying an explanation, and preserve
coverage when explanations are incomplete. Any follow-up needs a new frozen
protocol and fresh seeds, retaining fixed, random and native-uncertainty controls.

## Predictive-utility follow-up and review boundary

The subsequent frozen study completed 128 worlds and 1,024 trajectories using
fresh seeds 75000–75031. The primary policy targets expected native predictive
improvement, integrating uncertainty in the outcome rate through its first and
second moments. It reserves 28 of 64 query slots for coverage and compares the
original closed hypothesis family with independent Beta cell models through
predictive model evidence. Native predictions retain their own ordinary evidence
updates; no hypothesis posterior is substituted into native state.

All predeclared criteria passed, including independent reconstruction of 65,536
choices/native checkpoints. At 64 observations per policy, native loss improved
from fixed sampling's .590120 to .519675 bits on single faults and from .666927
to .586532 on double faults. Paired gain intervals were [.063668,.078071] and
[.070598,.091048], respectively. Null and graded (.55-probability fault) harm
guards passed; the graded comparison's gain interval includes zero, so it is
not evidence of superiority in that condition.

The supplied family added .007282 bits over flexible-only utility on the
predeclared single/double seed average, interval [.003526,.010966]. That gain was
.014170 on single faults and only .000393 on double faults. This supports a
modest conditional benefit from supplied structure, not unique information in
butterfly coordinates. Closed-only utility slightly outperformed the primary
policy on double faults, and flexible-only utility did better on graded faults.
The full comparison does not identify a universally best variant.

The primary policy's mean posterior weight on the closed model was .9854 on
single faults, .0104 on double, .9972 on null and .1208 on graded. These are
separate observer diagnostics, not native evidence strength or a guarantee of
correctness. Coverage guarantees at least three readings per cell; it also
spends budget on cells that a well-specified model might safely ignore.

**Paused for review at the user's request.** The current evidence supports an
optional observation-selection use case in this bounded task. Before extending
the claim, review whether the modest supplied-family gain justifies its extra
complexity, how much the result depends on the raw representation and known
change boundary, and what an independent second task should test. Confirmation
on untouched seeds, multi-review lifecycle behavior and production resource costs
remain open. No new experiment or native integration is underway.

## Remaining questions

The current studies supply a small model language, strong signals, known noise
and, in the viewpoint stage, complementary masks. They leave open learning the
geometry, handling incorrect candidate families, partial visibility, changing
programmes, economical archives and predictable occlusion. The lighthouse
retirement/return tradeoff remains unresolved. The viewpoint result does not
license recovering distinctions that observations cannot identify.

Keep the protocols, first-run outcomes, strong controls and failures visible.
Future work should preserve the separation between correct command execution,
useful prediction, resource cost, interpretability and a philosophical reading.
