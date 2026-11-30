# Butterfly experiments

This branch explores temporal expectations, competing forecasts and choices of
observation. The original essays remain motivation and proposed designs.

- [Witness pilot protocol](witness_protocol.md): prospective rules and gates.
- [Witness pilot findings](results/witness-v1/findings.md): completed first run,
  comparisons, limits and independent audit.
- [Lighthouse pilot protocol](lighthouse_protocol.md): temporal growth, revision,
  retirement and matched temporary/permanent darkness.
- [Lighthouse pilot findings](results/lighthouse-v1/findings.md): learned rhythms,
  ordinary-selector equivalence and the cost of reacquisition.
- [Viewpoint protocol](viewpoint_protocol.md): unknown visibility assignment,
  observation choice and source-identifiability controls.
- [Viewpoint findings](results/viewpoint-v1/findings.md): efficient probes,
  useful intermediate questions and the limits of source counting.
- [Research synthesis](research_synthesis.md): evidence and the
  boundary for optional integration with the native learner.
- [Optional proposal inspector](../docs/proposal-inspector.md): explicit binary
  hypotheses, costed probe recommendations, outcome records and held-out assessment.
- [Inspector compatibility](results/proposal-inspector-v2/findings.md): engineering
  verification on saved histories, separate from policy usefulness.
- [Native probe protocol](native_probe_protocol.md): controlled comparison of
  observation policies, with omitted-truth and no-change controls.
- [Native probe findings](results/native-probe-v1/findings.md): the default
  inspector fails native usefulness gates despite efficient hypothesis learning.
- [Native utility protocol](native_utility_protocol.md): native predictive gain,
  continued coverage and model averaging, with a separate attribution criterion.
- [Native utility findings](results/native-utility-v1/findings.md): positive bounded
  results on fresh seeds, all ablations, limits and independent reconstruction.
- [Work log](WORK_LOG.md): decisions, execution and corrections.
- [The learner and the witness](The-Learner-and-the-Witness.md): three probes.
- [How many lighthouses?](How-Many-Lighthouses.md): later structural-learning study.
- [The geometry of the veil](The-Geometry-of-the-Veil.md): motivating essay.

The first pilot is isolated from the production research learner. Its hypotheses,
phase features and observation policy are supplied. Results do not automatically
change the Advaita architecture.

## First pilot completed, 30 November 2026

All six prospective gates passed. Adaptive observation used 3.82 short-gap probes
on average compared with eight for a fixed schedule, with essentially the same
held-out predictive loss. Fast/slow disagreement also persisted in the unlearnable
control. These results support explicit competing explanations and external
predictive validation. Phase and hypotheses were supplied; their discovery and
native integration remain untested.

The standard-library runner is `run_witness.py`; `audit_witness.py` independently
reconstructs all cases without importing it. `report_witness.py` generates the
findings and post-run diagnostics. The protocol, runner, auditor and contract
tests were hashed before the first full run. Existing empirical outputs cannot
be overwritten by the runner. See the findings for reproduction commands.

## Lighthouse pilot completed, 30 November 2026

All five prospective gates passed across 96 world cases and 672 trajectories,
with an independent reconstruction of every admission decision. The signed
residual and ordinary least-squares selectors matched exactly. Each learned the
correct terminal rhythm model in all 24 seeds per history, including permanent
silence, phase change and reappearance. Stable noise caused no excess active
capacity after beat 512.

Temporary silence exposed a tradeoff: 13/24 runs retired a pulse just before it
returned and needed 127–191 beats to reacquire it. The unsigned control retained
the pulse through darkness but failed at permanent retirement and phase revision.
The successful fixed-four-slot control also reached all correct terminal models.
The findings separate those results from the weaker information ablations.

Use `run_lighthouse.py`, `audit_lighthouse.py` and `report_lighthouse.py` for the
experiment, independent replay and report. This stage supplies unit amplitudes,
a bounded period dictionary and known noise. Viewpoint discrimination and
integration with the native learner remain future experiments.

## Viewpoint pilot completed, 30 November 2026

All six prospective gates passed across 48 seed cases, 144 physical worlds and
864 policy trajectories. An independent audit replayed temporal acquisition and
every viewpoint choice. The joint-hypothesis policy identified all 96 primary
visibility classes using 2.33–2.38 side readings on average; a strong fixed
eight-probe schedule also succeeded with slightly better mean predictive loss.

For non-overlapping rhythms, class-only information never triggered a probe.
For overlapping rhythms, class identification could succeed while the assignment
needed to predict masked observations remained unknown. Co-located emitters and
one programmed emitter produced exactly the same observable results under all
allowed views. The target is identifiable visibility structure, not unrestricted
physical source counting.

The scripts are `run_viewpoint.py`, `audit_viewpoint.py` and `report_viewpoint.py`.
This pilot reused the frozen lighthouse learner for acquisition. Geometry was
supplied, assignment was learned, and the native Advaita learner is unchanged.

## Optional proposal inspector completed, 30 November 2026

`advaita.proposals.ProposalInspector` now provides an explicitly imported
companion for the native direction/strength learner. It separates supplied binary
hypotheses from native evidence, recommends costed observations, records explicit
caller-owned outcomes and scores updates on separately identified held-out labels.
It expires on native review or changed meanings and restores only with its paired
native checkpoint. Existing native modules and defaults are unchanged.

All 16 contract tests passed. Nine paired continuations on saved histories
preserved exact native predictions, reviews and checkpoints across 18,432
observations, 288 reviews and 54 paired restores. The companion recorded 336
updates and 333 assessments. The initial execution had an empty case artifact;
that attempt is preserved. A corrected recording run passed the same comparisons
and a separate process verified all nine saved cases and 288 companion records.
At that stage, useful active probing on an independent native task family remained
untested; the subsequent pilot below addresses that question. See the API guide
and compatibility findings above.

## Native usefulness pilot completed, 30 November 2026

The first controlled native comparison is now complete: 96 worlds, 576 policy
trajectories, nine contract fixtures, and independent reconstruction of all
36,864 decisions and native checkpoints. Integrity passed. The default .01-bit
inspector failed the predeclared native superiority, economy and robustness gates.

On single faults it used 8.625 observations on average, with excellent companion
predictions, but native held-out loss was .644066 bits versus .583110 for balanced
fixed sampling with 64 observations. The full-budget diagnostic reached .518279
bits on single faults, but still lost to fixed sampling when two faults lay
outside the candidate family (.752219 versus .665504). The default policy also
failed that omitted-truth condition (.880127 bits).

Identifying a supplied explanation does not by itself supply the evidence needed
to change native forecasts. A wrong candidate family introduces another failure.
These results support keeping the inspector optional and investigating native
prediction objectives, continued evidence collection and coverage safeguards in
a new frozen study. Native sources, defaults and all earlier results are preserved.

## Native utility follow-up completed; paused for review, 30 November 2026

The new policy passed all predeclared criteria across 128 worlds and 1,024
trajectories on fresh seeds. Nine fixtures passed before execution, and an
independent audit reconstructed all 65,536 choices and native checkpoints.
All policies spent 64 observations. Native held-out loss fell from fixed
sampling's .590120 to .519675 bits on single faults and from .666927 to .586532
on double faults. No-change and intermediate-rate harm guards passed.

The separate hypothesis-added-value criterion passed with a .007282-bit mean
gain over the flexible-only control, paired interval [.003526,.010966], averaging
single and double within seed. Most of that gain comes from single faults.
Closed-only utility was slightly better on double faults; flexible-only utility
was better on graded faults. The primary policy is not universally best.

This establishes a bounded use case for native predictive-utility sampling,
coverage and the supplied model comparison. It does not validate general agent
usefulness, automatic native adoption, a second task family or multi-review use.
The user requested a pause for review. Verification and documentation are complete;
no further experiment or integration has been started.
