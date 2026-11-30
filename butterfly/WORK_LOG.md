# Butterfly experiment work log

## 2026-11-30 — Scope and prospective design

User authorised starting the experiment and documenting progress. Begin with
the three witness probes recommended in the earlier assessment. Read the source
notes and current managed-growth protocol and audit conventions. No main learner
changes are planned for this round.

Wrote `witness_protocol.md` before implementation or outcomes. Included supplied
phase, a nonlearnable control, explicit competing hypotheses, matched observation
budgets, fixed/random probe controls, and a more informative unrestricted
reference. Distinguish fast/slow evidence from competing explanation uncertainty.
The .01-bit acquisition threshold is an explicit fixed policy; it is not learned.

Next: implement runner and independent replay, freeze files, execute once, and
record results against the declared gates.

## 2026-11-30 — Implementation and pre-run checks

Implemented `run_witness.py`, a separate `audit_witness.py` that does not import
the runner, and seven deterministic contract tests. Tests passed before any pilot
world was run. They cover priors, decay in unvisited phase cells, butterfly
identity, even-gap ambiguity, probe updates and budgets, held-out isolation and
causal prefix invariance. The auditor uses closed-form historical phase weights,
success/mass counts and integer likelihood odds to avoid merely invoking the
same implementations twice.

Before freezing, expanded the persistence generator into an explicit draw of p
followed by a draw of the outcome; no outcomes had been examined. No protocol
or empirical gate changed. Next action is the source freeze, followed by one
full run on the declared seeds and independent replay.

## 2026-11-30 — First run and independent audit

Froze protocol, runner, auditor and fixture tests in
`results/witness-v1/manifest.json` before running the declared worlds. The first
full run produced 385 cases: one deterministic absence case, 256 persistence
worlds and 128 observer worlds with six policy continuations each. All six
prospective gates passed. Independent replay then passed, including reconstruction
of 327,680 persistence transitions and 49,152 observer readings. No implementation
correction or empirical rerun was needed after freezing.

The adaptive observation policy used 3.8203125 one-beat probes on average versus
eight for fixed-eight, with mean held-out losses .473823 and .473861 bits. The
gain over two-only was .526177 bits. This is a saving of constrained short-gap
probes, with all policies using the same total number of observations and the
adaptive policy taking more elapsed beats than fixed-eight. It does not show
greater predictive accuracy than the fixed schedule. All policies received the
two hypotheses; the inference mechanism did not discover them.

N gained .267388 bits over the fair coin in fixed-p worlds and lost .001151 bits
in redrawn-p worlds. Mean absolute butterfly disagreement was .018560 and .022858
respectively. Disagreement therefore persisted without useful predictive gain.

Added a post-run reporting script to create `findings.md` and `descriptive.json`.
It is reporting code outside the frozen experiment, and does not change scores,
gates or sources. The descriptive tie classification uses tolerance 1e-12 to
handle roundoff around posterior .5. The prospective correct-side counts and
scores remain unchanged. Adaptive had one unresolved case and no wrong-side
cases under that descriptive classification.

The README now links the completed findings, protocol, log and reproduction
instructions. No lighthouse study, architecture integration or changes outside
`butterfly` were made. The next design question is temporal feature and hypothesis
discovery, followed by intervention-aware source discrimination.

## 2026-11-30 — Lighthouse pilot authorised and designed

User requested proceeding to the next experiment. Wrote `lighthouse_protocol.md`
before implementation or outcomes. This round learns periods and phases of unit
brightness pulses from their sum. It separates growth, retirement, phase change,
transient silence and stable noise. Temporary and permanent silence share their
observable prefix; neither history is supplied to the learner.

The main controls are an ordinary least-squares selector expected to match the
signed-residual algorithm, sign/time/amount ablations, and fixed one-/four-slot
models that permit inactive slots. This avoids forcing the maximum-capacity
control to hallucinate four sources. Code length, computational work and buffer
size are separate quantities. The one-step edit menu and fresh validation window
are fixed. Viewpoint experiments and native integration remain later questions.

## 2026-11-30 — Lighthouse implementation and pre-run validation

Implemented `run_lighthouse.py`, `audit_lighthouse.py` and eight contract tests.
All tests passed, including independent replay of a non-pilot fixture through
all seven arms. The auditor imports no runner code and reconstructs selection
with a full quadratic model score rather than residual edit deltas. Unit tests
also verify that candidate forecasts remain undeployed until fresh validation,
future/held-out labels cannot change earlier decisions, and matched darkness
prefixes produce matched decisions.

Before freezing, clarified that the stable-noise guard counts any excess active
capacity after beat 512, including capacity acquired earlier and still carried.
No pilot outcomes had been generated. No empirical tuning was performed.
Next: hash the protocol and sources, then run and audit all 96 world cases.

## 2026-11-30 — Lighthouse first run and independent replay

Froze the protocol, runner, auditor and eight tests, then executed the 24 declared
seeds across four histories and seven arms. All five prospective gates passed.
Independent replay reconstructed 96 world cases, 672 trajectories, 20,160
admission decisions and 1,376,256 online predictions. It also reconstructed all
reported scores, paired bootstrap intervals and matching history prefixes. The
frozen sources and empirical artifacts remained unchanged; no correction or
second empirical attempt was needed.

Signed residual and ordinary least-squares selection were exactly equivalent in
decisions and predictions. Signed reached all 24 correct terminal models in each
history. It recovered two active pulses after permanent silence, three after
phase change and transient silence, and one in stable conditions. Held-out MSE
was .040069 in each of those matched-noise tests, near the supplied .04 variance.

Retirement/revision incurred visible costs. Thirteen temporary-silence runs
retired the second pulse at beat 1664, sharing the permanent-silence decision;
the source returned at 1665. Three reacquired after 127 beats and ten after 191.
Unsigned residuals learned additions faster in the growth window and preserved
the pulse through temporary darkness, but failed to retire it permanently or
replace the old phase. Fixed-four with inactive slots was a strong successful
control, reaching the correct terminal models too. No general predictive
advantage over this comparator or the ordinary selector is claimed.

Added post-run `report_lighthouse.py` and generated findings and descriptive
diagnostics. Reporting code is outside the frozen experimental sources; it
checks the audited artifact hashes before reporting. The README links both
completed pilots. No learner changes outside `butterfly`, native integration,
new empirical seeds or viewpoint experiment were included.

## 2026-11-30 — Viewpoint study authorised and designed

User authorised the next viewpoint experiment. Wrote `viewpoint_protocol.md`
before implementation or outcomes. It reuses the frozen temporal learner, then
tests unknown visibility assignments under supplied complementary headland masks.
Single and separated emitters have identical base observations. Co-located
emitters are a stronger identity control: every available view matches the
single-emitter world, so physical count is explicitly separated from the
identifiable visibility class.

Included overlapping and non-overlapping rhythm strata. For non-overlapping
rhythms, a first observation can teach visibility assignment without immediate
class information. Compare full-hypothesis information with myopic class-only
information, strong fixed timing, random probes, passive observation and an
unrestricted-information reference. Source assignments and true world labels
never reach the selectors. All results will use common held-out side views.

## 2026-11-30 — Viewpoint implementation and fixtures

Implemented `run_viewpoint.py`, `audit_viewpoint.py` and nine contract fixtures.
All passed before any declared pilot seed was run. Checks cover identity at the
base view, co-location equivalence, query budgets, the non-overlap information
trap, Gaussian-mixture scoring, failed-acquisition fallback, unchosen-view and
future-label isolation, and held-out evaluation without weight updates.

The numerical information calculation agreed with a finer grid and the separate
auditor's posterior-entropy calculation. Independent end-to-end fixtures replayed
both strata with non-pilot seeds. The auditor reconstructs posteriors from
cumulative hypothesis errors, rather than invoking the runner's update rule, and
uses the previous independent auditor for temporal candidate selection. Reused
lighthouse sources remain untouched. Next: freeze and execute all 48 seed cases.

## 2026-11-30 — Viewpoint first run and independent audit

Froze the viewpoint protocol, runner, auditor, nine tests and reused lighthouse
dependencies. The first full run passed all six prospective gates. Independent
replay then reconstructed 48 seed cases, 144 physical worlds, 864 policy
trajectories, 1,440 temporal admission decisions and 221,184 viewpoint choices.
No failed acquisitions, empirical reruns, post-outcome corrections or tuning
were needed. Existing lighthouse and witness sources and outcomes were preserved.

The joint-hypothesis policy identified the correct visibility class in all 96
primary worlds. It used 2.333 probes on average for overlapping rhythms and
2.375 for disjoint rhythms, versus eight for the strong fixed schedule. The
fixed schedule had slightly better mean held-out log loss; joint probing met
the .05-bit guard while conserving about 70% of that probe allowance.

Class-only information never triggered a probe on disjoint rhythms. On overlap
it identified the class in all 48 primary worlds, yet its separated-world
side-view MSE was .104103 versus .040324 for the joint policy: class certainty
did not resolve visibility assignment. Single and co-located worlds remained
identical under every policy and available view, as required by the identity
control. Inferring visibility structure is distinct from counting physical sources.

Added a post-run report, diagnostics and a three-pilot synthesis describing the
evidence and a proposed optional inspection/proposal integration boundary. The
report verifies source and audited artifact hashes before generating prose.
All implementation remains inside `butterfly`; native integration, new geometry
learning and another experimental round were not included.

## 2026-11-30 — Optional proposal inspector authorised

User requested the optional proposal integration. Wrote
`proposal_adapter_plan.md` before implementation. The first adapter is a separate
companion to `DirectionStrengthLearner`, using explicit Bernoulli hypotheses for
native binary cells. It provides read-only forecasts/proposals, explicit outcome
accounting and independent downstream assessment, without invoking native
learning or steering. Native review boundaries conservatively end a binding.
Existing frozen learner files and empirical studies will remain unchanged.

## 2026-11-30 — Optional inspector implementation and source freeze

Added `advaita/proposals.py` as an explicitly imported companion, without editing
the existing native learner. It exposes supplied binary hypotheses, native cell
diagnostics, full-hypothesis information per cost, explicit selection and outcome
accounting, and separately held-out before/after predictive assessment. It keeps
budgets, evidence IDs and posterior weights separate from native banks. Paired
checkpoints bind to the exact native bytes; stale results incur cost without
updating hypotheses.

All 16 deterministic contract tests passed before the compatibility run. Besides
analytic information and Bayesian updates, these cover cost-sensitive choice,
attribution to an earlier update after a later posterior reversal, negative
held-out benefit, budget/cancellation, evidence reuse rejection, detached data,
meaning/review expiry and restart with a pending request. Added API documentation
with a caller-owned observation example.

Froze the adapter, tests, documentation, compatibility harness, reused native
and acquisition sources, and saved input data in
`results/proposal-inspector-v1/manifest.json`. Started nine paired continuations:
three saved histories and ordinary, cell-command and channel-command schedules.
This is an engineering non-interference check, not a fourth learning experiment.

## 2026-11-30 — Optional inspector live comparisons and recording failure

The first full saved-history run passed all nine paired continuations. Exact
native predictions and review results matched, with 37,152 full checkpoint
comparisons across 18,432 observations and 288 reviews. All 54 paired restores
passed, including 45 with pending companion requests. Both twins executed 12
cell-command opens and 12 channel commands across the corresponding schedules.

Live aggregate counts reported 336 delivered updates and 333 separately
identified held-out assessments. All 288 bindings ended at review: 63 with changed
meanings, 225 with a review-boundary status. No new task labels were used. All 109
frozen source/input hashes matched at completion.
All 22 original native files and the three earlier pilots' declared sources and
artifacts retain their frozen hashes.

Added findings, a reviewable deterministic packet and links from the butterfly
index and synthesis. The example deliberately demonstrates positive information
gain (.531004 bits) followed by negative held-out predictive gain (−1.473931 bits)
without changing native state. Both API-guide examples execute, local links
resolve, and whitespace checks pass. Corrected a relative link in the unfrozen
findings during documentation verification; frozen sources were not changed.

Final artifact validation then found that the compressed case file was zero
bytes; its recorded hash also described an empty file. An initial reconciliation
loop over the empty file was vacuous, so its success did not verify any records.
The findings were corrected immediately: the live comparisons passed, but this
attempt is incomplete as a documented verification result. Original artifacts
and the original runner are retained. The cause of the empty artifact is not
established.

Wrote `proposal_recording_correction.md` and added a separate v2 wrapper. It
reuses the original paired-run implementation, saved inputs and schedules, but
buffers the complete payload and verifies nine recovered cases and 288 companion
segments before certifying the output. Empty raw and valid-empty gzip fixtures
are rejected by the count check; a nine-case serialization fixture round-trips.
Froze the wrapper and correction in `results/proposal-inspector-v2` and started
the complete rerun. The native sources, adapter and 16 contract tests are unchanged.

## 2026-11-30 — Corrected recording and final verification completed

The v2 run completed all nine paired continuations with the same aggregate
comparison counts as v1. Its saved compressed artifact contains 66,595 bytes.
A separate process read back exactly nine cases and 288 companion segments,
checked artifact and all 111 source/input hashes, and reconciled each case's
recorded costs and assessments. Each repeated/forms trajectory has 32 updates
and 32 assessments; each rare trajectory has 48 updates and 47 assessments.
The three remaining updates have no matching later assessment before review.

Exact native predictions and review results matched, with 37,152 checkpoint
comparisons over 18,432 observations, 288 reviews and 54 paired restores (45
pending). All 22 original native files and all three previous pilots' declared
source and artifact hashes remain intact. No new task labels were used. The
nonempty recording fixture also survived separate-process readback.

Updated findings, index and synthesis to distinguish the retained failed
recording from the accepted v2 evidence. The optional inspector is implemented
and verified for engineering compatibility. Supplied binary hypotheses,
caller-owned observation execution and separate assessment remain its scope;
usefulness on an independent native task family remains untested.

## 2026-11-30 — Native usefulness comparison authorised and designed

User authorised proceeding towards the controlled comparison. Wrote
`native_probe_protocol.md` before implementation or pilot outcomes. The new task
is binary fault localisation across eight native composite contexts, with common
initial acquisition, known supplied candidate forecasts and no native code edits.
Compare passive, balanced fixed, random, native uncertainty, the existing .01-bit
inspector and a forced-spend diagnostic. All have 64 elapsed ticks and the same
observation ceiling; record actual usage separately. Include one fault, two faults
outside the candidate family, and no-change controls on 32 paired seed units.

Primary scores are native held-out predictions, never companion predictions.
Predeclared usefulness routes require native superiority or native cost economy,
plus wrong-family/no-change harm guards and integrity. The raw native composite
representation and candidate language are supplied. This short fixed-meaning
episode makes no claim about structure discovery or multi-review use.

Implemented the runner, an auditor that imports neither runner nor adapter, and
causal/numerical fixtures using only non-pilot seeds. The auditor independently
rebuilds world tables, posterior likelihoods, information by entropy difference,
policy choices, metrics and decision gates; it reuses the frozen native engine
only for native replay. Artifact writing follows the corrected buffered/readback
procedure from the preceding integration round.

## 2026-11-30 — Native probe fixtures passed; pilot frozen

All nine contract fixtures passed before any declared pilot seed ran. They cover
paired-world construction, omitted truth in the two-fault family, independent
information calculations, unchosen/future/held-out isolation, native/companion
forecast separation, costs and native replay, corrupted-record rejection, and
the rule that companion-only gains cannot pass native usefulness gates.

Verified both earlier integration source manifests remained intact. Froze the
protocol, runner, independent auditor, tests and reused native modules in
`results/native-probe-v1/manifest.json`, then started all 96 world cases (32
seeds × three conditions), each with six policy trajectories. No pilot outcome
has been used to choose thresholds or alter policies.

## 2026-11-30 — Native probe first run completed; reconstruction underway

All 96 worlds and 576 trajectories completed. Separate-process readback recovered
every case from the 13,190,110-byte compressed artifact and verified all 27 frozen
source hashes and declared artifact hashes. The runner reports failure of native
superiority, native economy and robustness for the primary .01-bit inspector.
Its single-fault native loss is .644066 bits with 8.625 queries, versus .583110
for fixed sampling with 64 queries. Two-fault native loss is .880127 versus
.665504 for fixed. These are initial runner results pending independent replay.

The spend-all diagnostic improves the single-fault native score but is worse than
fixed on the omitted-truth condition. No thresholds or policies will be changed
in response. Started independent reconstruction of all world tables, posterior
updates, choices, native checkpoints, metrics and gates. Added a post-run reporter
that verifies source/artifact hashes and requires a successful audit.

## 2026-11-30 — Native usefulness audit completed; negative result retained

Independent reconstruction passed for all 96 worlds, 576 trajectories and 36,864
choices/native checkpoints. It confirmed all metrics, paired intervals and gates.
Integrity passes; native superiority, native economy and robustness fail for the
primary inspector. No source correction, outcome-driven tuning, excluded seed
or replacement full run was needed.

On single faults the inspector's native disadvantage versus fixed is .060957
bits, paired 95% interval [.054271,.067404], despite using only 8.625 observations.
Its companion mixture nearly matches fixed (.463509 versus .463502 bits), while
native loss remains .644066 versus .583110. Post-run fault-query counts show it
collected only 4.5625 labels at the faulty cell on average. Explanation certainty
and native evidence accumulation are different objectives.

The full-budget diagnostic improves single-fault native loss to .518279 but loses
on omitted-truth two-fault worlds (.752219 versus fixed's .665504). It takes
43.84375 single-fault queries with expected information below 1e-11 bit on
average, so it is explicitly a continued-sampling diagnostic, not a validated
stopping policy. Independent ranking checks use 1e-11 tolerance at numerical
ties; native checkpoint replay of the recorded choices remains exact. The
default inspector's two-fault native loss is .880127, failing the harm guard.
The no-change guard passes but does not rescue overall robustness.

Generated hash-verified findings, full policy/condition tables, paired intervals,
learning curves, cost/timing records and explicitly post-run diagnostics. Updated
the index and synthesis to incorporate the negative native result. Adoption is
not justified by this pilot. A next policy would need to target native predictive
benefit, continue collecting useful evidence and retain coverage against omitted
explanations; that requires a new protocol and fresh outcomes.

## 2026-11-30 — Predictive-utility follow-up authorised and designed

User requested continuation after the negative native usefulness result. Wrote
`native_utility_protocol.md` before implementation/outcomes. The new primary
policy uses expected one-step reduction in native predictive log loss, model
averaging between the unchanged supplied hypotheses and independent Beta cell
models, and mandatory coverage (two initial passes, then one slot in four).
It spends the full 64-observation budget. No posterior is injected into native
predictions, and no existing source or result is changed.

The utility integrates the joint distribution of a query label and a fresh target
label, requiring the first and second moments of the uncertain outcome rate.
Public fast/slow cell inspection supplies the exact next-step native count update
for the fixed raw representation. Cloned native updates validate this projection.
The flexible model is scored against the closed family with pre-label predictive
likelihoods; its model weight is not a truth or residual-threshold switch.

Use fresh seeds 75000–75031 and four paired conditions: single, double, null and
new graded (.55-probability faults). Eight full-budget arms retain fixed, random,
native entropy and the previous full-budget information policy, plus utility
under closed-only, flexible-only, model-averaged, and no-coverage variants.
Predeclared usefulness requires native gains and robustness; a separate gate
asks whether the supplied family adds value over the flexible-only model.

## 2026-11-30 — Utility fixtures passed before source freeze

All nine new fixtures passed using non-pilot seeds. They cover exact cloned native
updates, the role of second moments, independently reconstructed model evidence,
rejection of a conflicting closed family, coverage/budgets, unchosen/future and
held-out isolation, native/observer separation, all-arm replay including graded
worlds, corrupted-record rejection and separation of usefulness from attribution.
Previous integration and native-pilot source manifests remain intact. The
independent auditor imports neither runner nor adapter; it reconstructs model
evidence from cumulative likelihoods and Beta normalisers and utility from the
four joint outcome probabilities.

## 2026-11-30 — Utility follow-up frozen and started

Froze 31 source files (new protocol/runner/auditor/tests and unchanged native/v1
dependencies) in `results/native-utility-v1/manifest.json`. Started all 128 worlds
and 1,024 trajectories on fresh seeds. All eight arms spend 64 query units, so
this round tests predictive benefit at a matched observation count rather than
stopping-related savings. The old default inspector is preserved in the earlier
pilot; this run retains its stronger full-budget information control.

Added a post-run reporter that requires a successful independent audit and
verifies source and artifact hashes before producing findings. It reports the
primary policy, all ablations, model weights, separate observer forecasts,
native learning curves and descriptive compute/coverage records. Native
usefulness and added value from the closed hypothesis family remain separate
predeclared decisions.

## 2026-11-30 — Utility run and independent audit completed

The first full run completed all 128 worlds and 1,024 trajectories. A separate
process recovered all 65,536 decisions from the 39,099,360-byte compressed
artifact and verified all 31 source hashes and declared artifact hashes. The
independent auditor then reconstructed every model, utility choice, native
checkpoint, score and gate. All gates passed: integrity, native gain, robustness
and the separate hypothesis-added-value criterion. No full-attempt correction,
retuning or seed replacement was needed.

At a matched 64 observations, primary native loss is .519675 versus fixed's
.590120 on single faults and .586532 versus .666927 on double faults. Paired
gain intervals are [.063668,.078071] and [.070598,.091048]. The no-change and
graded stress guards pass; graded superiority is not established by its interval.
The model-averaged policy gains .007282 bits over flexible-only utility on the
predeclared single/double average, interval [.003526,.010966], mostly driven by
single faults (.014170 versus .000393 on double). Closed-only and flexible-only
variants remain competitive and outperform the primary in some conditions.

Generated hash-verified findings with all policies, criteria, intervals, separate
observer forecasts, model weights, curves and coverage/compute diagnostics.
Native sources and the earlier negative pilot remain unchanged.

## 2026-11-30 — Paused for user review

User asked whether this is a good place to pause and review. Agreed, completed
the already-running verification and documented the review boundary. No further
experiment or native integration has been started. This is the first positive
bounded native-usefulness result, not a general agent claim. Review should weigh
the supplied-family benefit against complexity, inspect dependence on the supplied
representation/change boundary, and choose a genuinely independent confirmation
task before further work. All work remains local and uncommitted.
