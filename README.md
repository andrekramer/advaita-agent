# advaita-agent

# STATUS: PAUSED

The project asks whether a system **can learn, can be interpreted and can be
steered**. It combines learning from experience with construction and revision
by humans and AI agents.

**Research pivot, 13 November 2026.** For the next bounded research round we
have adopted direction and strength as the organising pair for each learned
distinction. In fast and slow memory separately, direction records which outcome
the evidence favours and strength records how much evidence is retained. A
steering command increases plasticity for one selected distinction. It has no
mass cap and closes when the distinction changes meaning or after 256 observations.
[Working architecture](docs/direction-strength-architecture.md) · [Implementation](advaita/direction_strength.py)

The mathematical specification gives the evidence update, the transfer from fast
to slow memory, and the effect of steering one distinction. It identifies which
decisions depend on the structural review policy. [Direction and strength maths](maths-direction-strength.md)

The decision rests on all three aims. Across 12 fresh simulated environments
the learner acquired distinctions that transferred, a script anticipated 187
of 222 material intervention effects in the correct direction, and selective
steering improved mean target Brier loss by 0.00164 over abstention while meeting
every preservation limit. Recovery is a diagnostic across timescales. We track
when predictions recover and when earlier forms reappear as separate observations.
[Confirmation and scoring audit](results/cell-duration-confirmation-v1/findings.md)

There's a series of posts on Substack: 
[andrekramermsc.substack.com](https://andrekramermsc.substack.com/p/advaita-agent).

**Earlier steering work.** The first steering round (031–037) and its architecture
consolidation (038) are complete. The round establishes explicit, inspectable
controls with useful effects in small constructed tasks. It does not establish
generally reliable steering. The [round synthesis](results/steering-round-one-synthesis.md)
separates command execution, usefulness and limitations.

- **Inspect:** examine forms, supporting evidence, dependencies and prediction
  sources. Inspection exposed local improvements that could not affect the
  downstream output, and motivated coherent post-review snapshots.
- **Protect and adapt:** hold a local partition fixed while predictions continue
  learning, or make selected evidence stores more plastic. Local gains did not
  guarantee better combined predictions; incorrect protection obstructed learning.
- **Retain and recall:** preserve a predictor separately from active learning.
  Compatible input meanings are needed to use it, and ending a plasticity boost
  does not restore forgotten knowledge.
- **Block and release:** prevent recalled predictions from supplying output.
  Release permits fresh admission rather than reviving old authorization.

The [final steering study](results/recall-withdrawal-v1/findings.md) completed
240 independently audited comparisons. All 60 explicit block/release runs obeyed
their commands. Evidence-triggered withdrawal reduced stale-recall loss in ten
paired comparisons and tied in ten, while passing the declared useful-recall and
collateral-cost guards. **Its full empirical criterion failed:** it required
14 improving pairs. The ten ties had no recall active in that window; this
explains the pattern without changing the criterion. Detection lag and withdrawals
in stable conditions remain limitations.

The optional [consolidated API](docs/controlled-learner.md), `ControlledLearner`,
now brings the compatible memory, inspection and steering mechanisms behind one
interface. [038 verification](results/control-consolidation-v1/findings.md)
reproduced all 240 saved trajectories exactly, including 960 checkpoint
restorations, and passed six interaction tests. This is engineering compatibility
evidence, not a new learning advantage. Recall is shadowed by default in this API;
the original reference learner remains the project default. Automatic policies
remain experimental, and human/LLM interpretation, meta-learning and any safety
advantage remain unestablished. No further experiment starts automatically.

**Inertial Variation, Selection, and Retention (IVSR)** is the organizing
learning pattern. Existing structure constrains variation; differences between
fast adaptation and slower retained responses identify candidates for change;
selection determines what should persist. The
[fast/slow consolidation proposal](maths-v1-consolidation.md) defines this
response differential and how selected fast learning can enter slow memory.

V1 learns from external input/output discrepancies using predictive-error
updates. The proposed extension adds a distinct driver for consolidation: the
measured difference between fast and slow predictions across contexts and time.
That internal difference determines when to consider retention; external
consequences determine whether the proposed retained change is useful. Targets
may be later observations from an isolated simulator, rather than human labels.
Disagreement alone is not evidence of improvement, and agreement alone is not
evidence of correctness.

A research system for exploring differences that matter by changing, creating,
and collapsing distinctions. Non-dualism is the overarching philosophy behind
the name advaita-agent. Distinctions are revisable ways of representing experience;
opposites and dualities are possible representations, not the aim of the system.
The research combines adaptive capabilities with explicit logic, named
structures, and controlled evaluation and modification in simulation.

The immediate mathematical focus is the space of opposites and the fast/slow
learning rule: how current activity, traces, and retained relations influence
one another across timescales. Exploring this representation is compatible with
the broader aim of revising distinctions within a non-dual philosophy.

Experiments are small scale and carefully limited in scope. All AI risks and
safety concerns remain applicable. Whether this approach offers greater safety
or controllability is an open question. Scaling or applying the method or any
resulting system requires a separate, deliberate risk and safety assessment;
successful experiments alone do not justify that step.

- [Initial research brief](initial-spec)
- [Mathematics v1: oppositions, traces, and fast/slow learning](maths-v1.md)
- [Proposed extension: fast/slow IVSR with consolidation](maths-v1-consolidation.md)
- [Example input/action/target pairs](examples/input-output-v1.json)
- [First learning experiment: protocol](experiments/tiny_mapping_protocol.md)
- [First learning experiment: results and plots](results/tiny-mapping-v1/report.md)
- [Small four-state reversal experiment: protocol](experiments/small_reversal_protocol.md)
- [Small four-state reversal experiment: results and plots](results/small-reversal-v1/report.md)
- [Round 2: retention, transient errors, and consolidation protocol](experiments/round2_protocol.md)
- [Round 2: findings, limitations, and full results](results/round2-v1/findings.md)
- [Next enquiry: discovering, retaining, and revising forms](experiments/forms_research_plan.md)
- [Form acquisition: fixed protocol](experiments/forms_protocol.md)
- [Form acquisition: findings, learned rules, and results](results/forms-v1/findings.md)
- [Follow-on design: complementary situated and retained learning](experiments/complementary_roles_design.md)
- [Complementary roles: fixed protocol](experiments/complementary_roles_protocol.md)
- [Complementary roles: findings, curves, and verification](results/complementary-roles-v1/findings.md)
- [Collapsing distinctions: fixed protocol](experiments/collapse_protocol.md)
- [Collapsing distinctions: findings and all-seed results](results/collapse-v1/findings.md)
- [Reversible distinctions: fixed protocol](experiments/reversibility_protocol.md)
- [Reversible distinctions: findings and transition costs](results/reversibility-v1/findings.md)
- [Research consolidation: evidence, limits, and no meta-learning claim](results/research-synthesis.md)
- [Four influences: Grossberg, Friston, QBism, and Kelso](roadmap.md#four-influences-for-consolidation)
- [Future roadmap: evolving distinctions and relations](roadmap.md)
- [Next round: relationships, interfaces, and learning how to learn](experiments/next_round_plan.md)
- [Experiment 010: stochastic minimal bundles, fixed protocol](experiments/bundles_protocol.md)
- [Experiment 010: findings, failure modes, and verification](results/bundles-v1/findings.md)
- [Experiment 011: proposal coverage and corroboration protocol](experiments/bundle_retention_protocol.md)
- [Experiment 011: findings and adaptation tradeoffs](results/bundle-retention-v1/findings.md)
- [Experiment 012: retained and deleted interface detail, fixed protocol](experiments/interfaces_protocol.md)
- [Experiment 012: findings, retrieval benefits, and limits](results/interfaces-v1/findings.md)
- [Experiment 013: learned abstractions and nesting, fixed protocol](experiments/nested_abstractions_protocol.md)
- [Experiment 013: transfer, local repair, reopening, and failure modes](results/nested-abstractions-v1/findings.md)
- [Experiment 014: returning to abstraction, fixed protocol](experiments/reclosure_protocol.md)
- [Experiment 014: reclosure, evidence limits, and verification](results/reclosure-v1/findings.md)
- [Experiment 015: earned protection for forms, fixed protocol](experiments/form_retention_protocol.md)
- [Experiment 015: protection benefits and adaptation costs](results/form-retention-v1/findings.md)
- [Capability consolidation: relationships, abstractions, interfaces and limits](results/relationships-interfaces-synthesis.md)
- [Consolidation round plan: one learner for revisable generalisations](experiments/consolidation_round_plan.md)
- [Consolidation C0 / 016: shared-core specification](experiments/consolidation_core_spec.md)
- [Consolidation C0 / 016: compatibility, state contracts and remaining work](results/consolidation-core-v1/findings.md)
- [Consolidation C1 / 017: protection and interface interaction protocol](experiments/protection_interfaces_protocol.md)
- [Consolidation C1 / 017: benefits, adaptation costs and progression gate](results/protection-interfaces-v1/findings.md)
- [Consolidation C2 / 018: structural integration protocol](experiments/structural_consolidation_protocol.md)
- [Consolidation C2 / 018: simplification, retained memory and limits](results/structural-consolidation-v1/findings.md)
- [Completed consolidation round: evidence and next questions](results/consolidation-round-synthesis.md)
- [Experiment 019: fresh-world replication and extended recovery protocol](experiments/consolidated_recovery_protocol.md)
- [Experiment 019: stable prediction, abstraction regression and memory limits](results/consolidated-recovery-v1/findings.md)
- [Experiment 020: corroborating established forms, fixed protocol](experiments/consolidated_protection_protocol.md)
- [Experiment 020: stability benefits and genuine-change costs](results/consolidated-protection-v1/findings.md)
- [Experiment 021: prospective memory preservation, fixed protocol](experiments/prospective_memory_protocol.md)
- [Experiment 021: earlier capture, inconsistent benefit and selection effects](results/prospective-memory-v1/findings.md)
- [Experiment 022: archive competition versus reinstatement, fixed protocol](experiments/memory_selection_protocol.md)
- [Experiment 022: independent admission, useful recall and remaining failures](results/memory-selection-v1/findings.md)
- [Closed test round 019–022: synthesis, baseline and next boundary](results/consolidated-learner-test-round-synthesis.md)
- [Current evidence map: capabilities, supplied assumptions and limits](results/evidence-map.md)
- [Explicit-role comparison plan](experiments/explicit_roles_test_plan.md)
- [Experiment 023: compatibility and role contracts](results/explicit-roles-r0/findings.md)
- [Experiment 024: 300-run comparison of roles, timing, updating and history](results/explicit-roles-v1/findings.md)
- [Architecture decision: retain the original reference before steering](results/explicit-roles-architecture-decision.md)
- [Experiment 026: memory-control protocol](experiments/memory_control_protocol.md)
- [Experiment 026: retention, selective migration and blocked revision](results/memory-control-v2/findings.md)
- [Experiment 027: slow-memory revision protocol](experiments/memory_revision_protocol.md)
- [Experiment 027: selective weakening, later recovery and a timing limitation](results/memory-revision-v1/findings.md)
- [Experiment 028: fresh memory-revision confirmation protocol](experiments/memory_confirmation_protocol.md)
- [Experiment 028: confirmed benefit and retention/adaptation tradeoffs](results/memory-confirmation-v1/findings.md)
- [Optional continuing runtime: inspection, memory choices and control API](docs/memory-runtime.md)
- [029–031: integration, lifecycle tests and bounded steering](results/memory-integration-round-synthesis.md)
- [Experiment 030: repeated changes and rare distinctions](results/memory-lifecycle-v1/findings.md)
- [Experiment 031: scripted steering and downstream effects](results/memory-steering-v1/findings.md)
- [Experiment 032: introspection, effect forecasts and control limits](results/introspection-v1/findings.md)
- [Inspection packets and state-consistency limits](docs/introspection.md)
- [Experiment 033: selective protection and plasticity results](results/selective-steering-v1/findings.md)
- [Selective steering controls and their limits](docs/selective-steering.md)
- [Experiment 034: local versus downstream plasticity](results/coordinated-steering-v1/findings.md)
- [Coordinated plasticity experiment and API](docs/coordinated-steering.md)
- [Next-round plan: temporary downstream plasticity and retention](experiments/downstream_retention_plan.md)
- [Experiment 035: temporary downstream plasticity and recovery](results/temporary-plasticity-v1/findings.md)
- [Temporary-plasticity controller and limits](docs/temporary-plasticity.md)
- [Experiment 036: preserved prediction, recall delay and stale authorization](results/preserved-prediction-v1/findings.md)
- [One preserved predictor: behavior and limits](docs/preserved-prediction.md)
- [First steering round: completed synthesis and decisions](results/steering-round-one-synthesis.md)
- [Experiment 037: recall withdrawal and explicit block/release](results/recall-withdrawal-v1/findings.md)
- [Recall permission API and limits](docs/recall-withdrawal.md)
- [First steering round: original closure plan](experiments/steering_round_one_plan.md)
- [038: memory, inspection and steering consolidation protocol](experiments/control_consolidation_protocol.md)
- [038: exact replay, control interactions and limitations](results/control-consolidation-v1/findings.md)
- [Consolidated learner: architecture and control API](docs/controlled-learner.md)
- [Heaviside side quest: direction/strength review and comparison design](experiments/heaviside_review.md)
- [Heaviside Stage 1: fixed-row comparison protocol](experiments/heaviside_prediction_protocol.md)
- [Heaviside Stage 1: confirmed trade-offs, exact scalar equivalence and plots](results/heaviside-prediction-v1/findings.md)
- [Heaviside Stage 2: native contextual-output comparison protocol](experiments/heaviside_native_protocol.md)
- [Heaviside Stage 2: reversal gains, streak costs and selective weakening](results/heaviside-native-v1/findings.md)
- [Strength inspection: direction, retained mass and fast/slow allocation](docs/strength-inspection.md)
- [Strength inspection and steering: frozen comparison protocol](experiments/strength_inspection_protocol.md)
- [Strength inspection results: better effect forecasts and control choices, with retention costs](results/strength-inspection-v1/findings.md)
- [Direction and strength working architecture and decision record](docs/direction-strength-architecture.md)
- [Direction and strength trial of targeted plasticity and a slow-evidence budget](results/direction-strength-v1/findings.md)

The earlier consolidated-learner follow-on test round, 019–022,
closed with all 320 runs independently audited. It establishes useful
mechanisms and explicit limits, not a consistently superior combined policy.
The original integrated learner remains the reference; later protection and
memory policies remain experimental alternatives. See the
[closure synthesis](results/consolidated-learner-test-round-synthesis.md) and
[evidence map](results/evidence-map.md). No additional benchmark is scheduled
by this closure.

The explicit-role comparison completed on 2026-10-28: R0 reproduced 30 saved
traces exactly, and all 300 new runs passed independent audit. Stable meaning
ownership produced no reduction in the primary representation errors (113
versus 113; no improving pairs). History-guided proposals improved average
adaptation loss, but failed the full cost safeguards. The original reference
is retained; conditional confirmation was not opened. See the
[findings](results/explicit-roles-v1/findings.md) and
[architecture decision](results/explicit-roles-architecture-decision.md).
The current post describes the existing architecture.

The memory-control round completed on 2026-10-30 with **350 independently
audited runs**. Selective slow memory improved familiar-return loss against
fast-only by .070879 nats (10/10 pairs), and transfer selection improved the
declared adaptation average against unconditional transfer by .023749 (9/10).
The full criteria failed: retained evidence hindered reversal and none of the
ten selective reversal runs reached full predictive validity by the horizon.
Audited traces show that the adequacy gate rejected all 80 improving upper
transfer proposals after reversal. The original reference remains unchanged.
See the [findings](results/memory-control-v2/findings.md), including the preserved
engineering restart. This motivated the subsequent revision experiment.

The memory-revision follow-up also completed on 2026-10-30 with **350
independently audited runs**. Adding selective weakening to relaxed admission
improved late reversal loss in all ten pairs and final full validity from 5/10
to 8/10. Stable, brief-reversal and familiar-return histories triggered no
selective weakening. The primary early-gain criterion failed: its window ended
before the two-review rule could affect a prediction, a protocol design error
documented without retrospectively changing the criterion. Later benefits are
secondary evidence; two pairs still ended with incorrect forms despite accurate
output. See the [findings and timing limitation](results/memory-revision-v1/findings.md).
The original reference remains unchanged. This led to a properly timed fresh
confirmation; steerability remains a separate study.

The confirmation completed on 2026-10-30 with **350 independently audited runs
and all primary criteria passed**. With unchanged learning rules and fresh seeds,
selective weakening improved post-intervention loss over relaxed admission alone
by .033904 nats, positive in 10/10 paired runs and all five environment means.
The benefit was larger for lasting reversal than category remapping. Final
reversal full validity rose from 3/10 to 10/10; the combined policy reached
10/10 final validity in every history and 9/10 familiar-gap validity. No selective
weakening occurred in stable, brief-reversal or familiar-return histories.
Simpler controls still adapted more quickly. This confirms a benefit of revising
slow memory within these tasks, not general superiority or a learned memory
controller. See the [confirmation findings](results/memory-confirmation-v1/findings.md).

On 2026-11-02, **optional memory integration passed exact replay of all 350 saved
runs**, including midway restart. The common runtime defaults to the original
learner. Subsequent independent audits covered 120 lifecycle runs and 60 bounded
steering runs. Later prediction and rare-information retention improved in the
lifecycle test, but full criteria failed on repeated-change recovery and early
costs. Scripted steering improved the intended composite outcome in only 4/10
changing-history pairs. Six other interventions improved a local prediction
without changing the composite output. The original remains the default;
inspection and control APIs are available, but reliable interpretation and
steering are not established. See the [round synthesis](results/memory-integration-round-synthesis.md).

On 2026-11-03, [the introspection comparison](results/introspection-v1/findings.md)
completed 30 decision trajectories and 120 independently audited continuations.
Interface-informed future-effect forecasts were correct for 28/29 eligible
interventions, versus 17/29 for disagreement alone. The full gate failed: control
gains were inconsistent, repeated-history final validity was 7/10, and five
immediate-effect predictions exposed a stale upper table after local form
changes. A saved-state diagnostic reproduced those five changes by refitting
alone. This motivated the coherent post-review snapshots tested in 033 below;
the original default remains unchanged.

On 2026-11-05, [selective steering](results/selective-steering-v1/findings.md)
completed **180 independently audited runs**. An experimental subclass can lock a
local category boundary while its estimates continue learning, and independently
shorten another channel's slow-memory half-life. Protection held the intended
form through every burst check; plasticity improved local loss in all 20 changing
pairs. The full usefulness gate failed: composite loss worsened on average and
some costs persisted after release. A separate refresh-only comparison preserved
all baseline online predictions and ordinary review decisions. These are tested
local controls, not reliable global steering; the original default is unchanged.

Also on 2026-11-05, [the factorial comparison](results/coordinated-steering-v1/findings.md)
completed **150 independently audited runs**. With protection fixed, downstream
plasticity improved active composite loss over protection alone by .096068 nats
in all 20 changing pairs. Adding local plasticity supplied no further primary
benefit: 16 ties and four small losses, mean gain −.001692 nats. Coordinated control
beat local-only and unsteered controls, but failed the decisive downstream-only
comparison and preservation guards. Faster downstream adaptation increased the
cost of recovering returning knowledge. The evidence favors a downstream
adaptation bottleneck in these tasks, without establishing a reliable default
or ruling out coordination under other conditions.

Consolidation started on 2026-10-22. **C0 passed:** the new `advaita` core
reproduced all 380 complete saved traces from Experiments 012–015 exactly,
including predictions, structural decisions and costs. Thirteen correctness
tests and an independent artifact audit passed. A continuing nested learner now
has explicit evidence identities, semantic dependency checks and resumable
checkpoints. This preserves the earlier results; it supplies no new evidence
of improved learning. See the
[completion record](results/consolidation-core-v1/findings.md) for scope and
reproduction commands.

C1 completed on 2026-10-23 with all 120 runs independently audited. **Its
combined success criterion failed:** earned protection reduced misleading-burst
local errors from 12 to 2 checkpoints, but increased lasting-change local loss
by .069240 nats and delayed confirmed recovery by 76.8 records, beyond the
declared allowances. Reclosure restored coarse interfaces after recovery;
correct composite output could still conceal an incorrect lower form. The
separate C2 gate passed: the preselected immediate/reclosure reference achieved
10/10 transfer and 9/10 final full validity in each condition. The fixed run
used 399,360 labelled presentations without tuning or rerunning. See the
[C1 findings](results/protection-interfaces-v1/findings.md).

C2 completed on 2026-10-23 with all 120 runs independently audited. **Its
combined success criterion also failed:** complete integrated trajectories
were 0/10 for form return and 3/10 for each detail history, below the required
8/10. Predictions often recovered while unnecessary distinctions or raw
exposure remained. Retaining an archive produced no prediction benefit over
deleting it; no archive was accepted. The bounded round is complete and
provides a reproducible foundation for further tests, while reliable combined
learning remains unestablished. See the
[C2 findings](results/structural-consolidation-v1/findings.md) and
[round synthesis](results/consolidation-round-synthesis.md).

Experiment 019 completed on 2026-10-26: all 120 fresh-world runs of the
unchanged learner passed independent audit. With a longer recovery period,
integrated prediction remained valid across five late reviews in 10/10 runs
per history. Stable forms and interfaces passed in 6/10 form-return runs and
9/10 in each detail history, so the all-history representation criterion
failed. Some abstractions recovered and later regressed. Memory produced no
benefit in the designated detail-return comparison; the fixed-form control
also performed well. See the [findings](results/consolidated-recovery-v1/findings.md)
for the separate prediction, representation and retention claims.

Experiment 020 completed on 2026-10-26 with 60 independently audited runs.
Requiring a second witness before replacing an established form reduced
affected-form error checkpoints from 9 to 1 under ordinary noise and from
23 to 4 during a misleading burst. Its combined criterion nevertheless failed:
after genuine change, mean confirmed recovery was 89.6 records slower (limit 64)
and composite loss costs exceeded .05 nats. Stable late full validity improved,
but appropriate interfaces remained unreliable. The baseline and upper rules
were preserved; see the [findings](results/consolidated-protection-v1/findings.md)
for the measured trade-off.

Experiment 021 completed on 2026-10-26 with 60 independently audited runs.
Prospective preservation confirmed an early snapshot in 7/10 pairs per history
and reduced mean early-return loss by .028616 nats against both controls.
**Its primary criterion failed:** only 3/10 pairs improved, requiring 8/10.
Pre-return costs stayed within their allowances; all policies reached stable
late prediction and appropriate structure in every run in this batch.
An archive could also block a fresh update without being retrieved, so the
mean improvement does not establish reliable reinstatement of earlier knowledge.
The baseline remains unchanged. See the [findings](results/prospective-memory-v1/findings.md)
for preservation, retrieval and candidate-selection effects separately.

Experiment 022 completed on 2026-10-26 with 80 independently audited runs.
Testing the best fresh candidate and memory separately reduced mean early-return
loss by .045996 nats versus ignoring stored memory and by .052323 versus the
previous joint ranking. **The primary criterion failed:** 4/10 pairs improved
versus the required eight. Those four had preserved snapshots before
simplification; predictions matched the memory-ignoring control until retrieval.
Competition without retrieval offered no early-return benefit on these worlds.
Reversal costs passed the mean allowance but included one .131837-nat individual
setback. All policies reached stable late validity and appropriate structure.
The [findings](results/memory-selection-v1/findings.md) support useful memory
access in some cases, while leaving capture quality and recall reliability open.

The form-learning enquiry moves from supplied associations to reusable groups
of contexts that share action consequences. In the first small simulator, both
the single structural learner and provisional/retained learner discovered the
relevant feature and passed all acquisition criteria in all five seeds: 100%
accuracy on withheld combinations, log loss 0.0202, and exact learned grouping.
Their final results were identical, so this does not establish a need for two
timescales. A fixed-feature predictor also achieved 100% accuracy. Fast/slow
disagreement was zero before the first useful split, which was discovered by
scheduled search. Retention, revision, collapse, and deliberate exploration
were separated from acquisition. The acquisition run used exactly 4,880
outcome-bearing presentations, without tuning or follow-on experiments.

The subsequent complementary-roles experiment learned a smooth action-response
relationship in a continuous world, but **failed its declared complementarity
criterion**. Learned feedback reduced pooled motion error by about 16% compared
with cutting that feedback path, while noisy-position tracking improved only
1.84% (required 10%). State teaching improved the retained curve inconsistently:
only one of five seeds met its criterion. Cutting state teaching left deployed
motion prediction almost unchanged. The fixed run used 23,040 transitions; nine
correctness tests and an independent full-trace audit passed, without tuning
or expansion of that run.

The subsequent collapse point test passed in all five seeds. Both learners
first acquired two forms; when their action consequences became equivalent,
the merge-enabled learner reduced them to one at the first post-change review
(48 new main observations plus 12 selection observations), preserving 100%
withheld accuracy. It kept both forms when the world was unchanged. The no-merge
control also predicted correctly but retained two redundant forms. All conditions
used the same rolling 48-observation window, with no change-point reset. Six
correctness tests and an independent audit passed; the fixed run used 4,960
outcome-bearing presentations. This supports selective simplification within
the supplied rule language, not a general rule for when distinctions are safe
to discard.

The acquire–collapse–reacquire follow-up also passed in all five seeds, using
the unchanged learner with no reset and world changes between scheduled reviews.
It split back into two forms before its predictions fully recovered: 50%
withheld accuracy at review 240, then 100% at reviews 288 and 336. The no-merge
control recovered by the same review. During the first 48 main observations
after the distinction returned, the merged learner had approximately 16% higher
mean log loss (0.594797 versus 0.512499). Reversible simplification therefore
carried a transition cost. Six tests and an independent trace audit passed;
the fixed run used 4,480 outcome-bearing presentations without tuning.

These results support learning and revising distinctions within a supplied
language. **No meta-learning or learned category hierarchy has been demonstrated.**
Learning rules, structural operators, review schedules, and hyperparameters
remain constructed and fixed. Fast and retained roles are supplied functional
roles, and their reciprocal complementarity remains unestablished. The studies
use different implementations; they are not one integrated demonstration of
every capability. This first bounded stage concluded with a pause for writing.

The next round began on 2026-10-20 with Experiment 010: stochastic discovery
and revision of a useful relationship between two supplied distinctions, under
10% outcome noise. **Its primary reliability criterion failed:** stochastic
search passed all endpoint checks in 5/10 changing-world runs and 7/10
persistent-world runs, against a requirement of 8/10 in each. An equally
budgeted deterministic search met the same endpoint checks in 5/5 environments
in each branch, although noisy evidence temporarily caused it to discard a
useful relationship. Some stochastic failures missed the useful candidate;
others predicted well while retaining an unnecessary feature. Eight synthetic
tests and an independent full-trace audit passed. The 60-run benchmark used
103,680 allocated outcome-bearing presentations without tuning or rerunning.
This establishes a restricted joint-feature learning capability, not a benefit
from random proposals, learned folds, or meta-learning. Prediction ignores
unselected features, but search retains access to all six observed features.
Experiment 011 then tested shuffled proposal decks and split-evidence acceptance
separately and together on fresh seeds. **The combined primary criterion failed:**
6/10 changing-world runs and 9/10 persistent-world runs passed, requiring 8/10 in
each. Decks improved initial coverage of the relevant pair from 7/10 to 10/10;
deck proposals with the original acceptance rule passed 7/10 and 10/10.
No persistent-world control discarded a successfully acquired pair, leaving
no observed protection benefit for the stricter gate. That gate instead vetoed
useful discoveries in two persistent runs. Six new tests and an independent
audit passed; all 80 runs used 138,240 outcome presentations without tuning or
rerunning. These two relationship experiments are complete.

Experiment 012 then compared hiding learned detail while retaining its predictor,
deleting that predictor, and keeping detail always exposed. **Its fixed primary
criterion passed:** retain completed the required trajectory in 9/10 runs in
each of the return, novel, and persistent branches. When the original relationship
returned, retention reduced early prediction loss by 12.1% versus rebuilding
after deletion, improving 9/10 paired runs. When the relationship returned with
opposite outcomes, no stale prototype was accepted; retain and delete behaved
identically during that final phase. Keeping detail always exposed adapted
better to this novel transition. One acquisition failure remained unrecoverable
within the restricted feature set. Eight tests and an independent audit of all
90 runs passed; the fixed benchmark used 155,520 allocated and 144,000 actual
outcome presentations without tuning or rerunning. This supports reversible
information hiding within supplied feature projections, at extra memory and
selection cost. Snapshot timing and interface operations remain constructed;
all raw features remain available to search. General folds and meta-learning
remain untested.

Experiment 013 tested abstractions composed through two supplied interface
levels. All ten seed pairs learned local groups that transferred to unseen
upper-level compositions: expected loss .342068 versus .693147 for a raw-state
table. Updating lower group membership recovered prediction with a frozen upper
table in 9/10 runs. When a hidden distinction became relevant, all ten adaptive
runs reopened the affected module, and nine met final exactness and prediction
criteria. **The combined primary criterion nevertheless failed:** only 7/10
lower-remapping runs finished correctly behind the coarse interface, requiring
8/10. Temporary local errors could trigger finer exposure that persisted after
the abstraction recovered. Eight tests and an independent replay of all 120
runs passed; the benchmark used 399,360 allocated label presentations without
tuning or rerunning. Group memberships and predictions were learned, but local
feedback channels, wiring, depth, operators and failure thresholds were supplied.
This supports restricted abstraction and nesting, not learned architecture,
reliable choice of repair level, or meta-learning.

Experiment 014 added a separate reclosure operation: a fixed coarse challenger
must remain adequate on two successive fresh batches before detail is hidden
again. All ten remap runs finished with valid coarse interfaces, versus four
under the original rule, while all ten persistent-breach runs kept needed
detail and identical predictions. **The combined criterion failed:** initial
transfer passed only 7/10 fresh seed pairs, and temporary-breach reclosure
completed in 7/10, requiring 8/10. Late parent raw-state accesses fell by 40%
on average; mean post-change prediction loss rose by .002952 nats. Eight tests
and an independent replay of all 80 runs passed, using 358,400 label presentations
without tuning or rerunning. This adds a bounded return-to-abstraction capability;
reliable acquisition, evidence timing and learned consolidation remain open.
The [capability consolidation](results/relationships-interfaces-synthesis.md)
summarizes this round without treating its separate studies as one general
learner or claiming meta-learning.

Experiment 015 isolated local form retention, comparing immediate replacement,
uniform corroboration and corroboration only after a form earns support.
Earned protection prevented a temporary misleading burst from displacing a
correct form in all ten runs and preserved initial acquisition at review 64;
uniform corroboration delayed acquisition to 128. **The combined criterion
failed:** protection delayed recovery after a lasting change by one review and
raised post-change loss by .054309 nats, exceeding the fixed .05 allowance.
All variants ultimately met final validity in all conditions. Eight tests and
an independent replay of all 90 runs passed, using 138,240 label presentations
without tuning or rerunning. This supports separating discovery from protection,
with an explicit adaptation cost. That study did not integrate protection into
the nested learner. C0 provided that option in code, and C1 subsequently tested
its interactions, retaining the protection/adaptation trade-off. No learned
retention policy has been established.

The first restricted mapping experiment passed in all five seeds: 100% accuracy
on balanced evaluation with learning frozen, and mean log loss 0.296 versus
the frozen control's 0.693. This establishes learning the two supplied cue/output
associations in this setup. It does not establish generalization to new inputs
or an advantage from multiple timescales or consolidation.

The small four-state reversal experiment also passed for fast/slow learning in
all five seeds, with 100% frozen-evaluation accuracy before and after the mapping
change. However, the slow-only control performed better: final mean log loss
0.126 versus 0.699, and median recovery 114 versus 227 post-change pairs. Fast-only
recovered fastest (50 pairs) but had higher final loss (0.968), missing the fixed
loss criterion despite 100% final accuracy. Recovery means first reaching 90%
accuracy over the preceding 40 post-change predictions. This bounded comparison
supports learning and relearning categorical associations, not an advantage for
two timescales. Both timescales in that experiment learn directly from external
targets; consolidation is disabled there. No parameters were tuned after
seeing results, and all 20,000 presentations remained within the fixed protocol.

Round 2 tested retention, a transient error burst versus lasting change, and
fast-to-slow consolidation. Selected transfer improved post-gap loss over the
parallel fast/slow model (0.656 versus 1.111) in all five seeds, and useful slow
weights emerged with direct slow learning disabled. However, slow-only still
performed better (0.213 post-gap loss), and the noise/change comparison failed.
External selection rejected no hybrid candidates; removing it gave identical
trajectories. These results support useful transfer in this small task, not the
necessity of selection or general superiority of IVSR. The fixed round used
86,880 allocated labelled presentations without tuning or further expansion.
