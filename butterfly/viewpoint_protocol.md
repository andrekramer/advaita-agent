# Viewpoint discrimination, pilot 1

Prospective protocol · 30 November 2026 · Written before implementation/outcomes.

## Question and boundary

Can a learner that acquired temporal rhythms distinguish one programmable emitter
from two independently masked emitters by changing where it observes? Visibility
must be represented explicitly. This study supplies a simple headland geometry,
learns the unknown assignment of rhythms to visible regions, and tests economical
selection of observations. It does not infer arbitrary geometry or count sources
that remain observationally equivalent under every available intervention.

This is a separate experimental pipeline using the frozen lighthouse learner for
temporal acquisition. No native Advaita architecture change is included.

## Temporal acquisition and paired worlds

Use 24 seeds 63000–63023 for `overlap` and 24 seeds 63100–63123 for `disjoint`.
In overlap, draw an ordered distinct pair from periods 3..11 whose greatest
common divisor is one; draw phases uniformly. In disjoint, draw two distinct
periods from {4,6,8,10}; draw the first phase uniformly and the second uniformly
from phases with opposite parity. Thus the two pulses never coincide in disjoint.
These strata are scorer-only metadata.

Both unit-amplitude rhythms run throughout. For each seed generate 2,048 noisy
brightness readings at the base viewpoint with known Gaussian noise SD .2.
Acquire a model with the already frozen lighthouse `signed` algorithm, unchanged.
Its period dictionary is 2..11; its source-count cap, code, review schedule and
admission hurdle stay fixed. Freeze the learned temporal model before probing.
Keep all seeds. If the acquired model has other than two atoms, use the explicit
fallback below; do not exclude or replace the seed.

Each seed has three physical worlds with identical base-view data:

- `single`: one emitter plays the full summed waveform from one region.
- `separated`: two emitters play one rhythm each from opposite regions.
- `colocated`: two emitters occupy the same region, each playing one rhythm.

The third is an observational-equivalence control. Its physical source count is
two, but its response to every allowed observation is identical to single.
The binary inference target is **separated versus common visibility**, not raw
physical source count. Primary statistical comparisons use single and separated;
colocated supplies an identity check and is never counted as independent evidence.

## Supplied geometry and learned visibility

There are three views. Base (0) sees both regions. Left-open (1) sees the left
region and masks the right. Right-open (2) does the reverse. The mask has no effect
on a source's programme. Geometry is constant and known; which source/rhythm is
in which region is unknown. The orientation is balanced by seed parity and hidden
from every policy. Sources cannot react to the observer's choice of view.

For learned pulse values z0,z1 and s=z0+z1, supply four hypotheses with prior 1/4:

| Hypothesis | Class | Base mean | Left-open mean | Right-open mean |
|---|---|---:|---:|---:|
| Common-left | common visibility | s | s | 0 |
| Common-right | common visibility | s | 0 | s |
| Separate-01 | separated | s | z0 | z1 |
| Separate-10 | separated | s | z1 | z0 |

Every hypothesis uses noise SD .2. Update its weight by the probability density
of the observed reading, after issuing the forecast. Use stable log weights and
the complete Gaussian mixture for predictive log loss; scoring a Gaussian at
the average mean would discard relevant mixture uncertainty. Keep base-view
weights exactly unchanged because all hypotheses predict the same density.

Visibility orientation is learned through observations; it is not supplied with
the temporal decomposition. The symmetric two side views have equal theoretical
information. Thus this design primarily tests when to spend a changed-view
observation, not discovery of a best direction among asymmetric alternatives.

If acquisition returns k!=2, record the failure, keep class weight .5, take base
observations only, and forecast the acquired summed waveform at every view with
the same sensor density. Score this fallback in all comparisons and count it as
unsuccessful identification. It cannot pass by dropping difficult acquisitions.

## Observation policies and budgets

For beats 2049–2304, each policy takes exactly one reading per beat. The simulator
generates a common table of potential observations for all three views, with
independent sensor noise per time/view, shared across policies and paired worlds.
Only the selected entry is revealed. No unchosen view is used for updating.

Compare six policies, all with the same temporal model and observation count:

1. `base_only`: always view 0.
2. `fixed_eight`: precommit to the first eight beats where the learned base
   waveform is nonzero, alternating views 1 and 2; use base elsewhere. This is
   a strong response-independent schedule conditioned on learned timing.
3. `random_eight`: choose eight beat indices without replacement and side views
   independently before probing; use base elsewhere.
4. `adaptive_joint`: choose the side view with greatest expected information gain
   about the full four-way hypothesis. Query only if gain >.01 bit and fewer than
   eight side readings have been used; otherwise use base.
5. `adaptive_class`: the same rule, but maximise immediate expected information
   gain about the binary visibility class, marginalising the unknown assignment.
6. `alternating_all`: alternate side views on all 256 beats. This is the
   unrestricted-information reference and exceeds the eight-probe allowance.

Both adaptive policies compute information before choosing and seeing the
reading. Integrate Gaussian mixture entropies with a fixed midpoint grid from
-1.6 to 3.6 in steps .025, with tail probability negligible at these supplied
means/noise. Clip negative roundoff to zero, round view scores to 12 decimal
places for tie-breaking, and prefer view 1 on ties. The .01-bit hurdle is fixed,
not learned. Record information scores, chosen view, pre-reading class weight
and predictive mean, log loss, post-reading weights and cumulative probe use.

In disjoint worlds, the initial class-conditional mixtures are identical for any
single reading, although full hypotheses differ. The class-only myopic policy
should therefore never query. A first informative observation can reduce
assignment uncertainty and enable a second to distinguish the classes. This is
a deliberate test of a one-step class-information limitation, not a claim that
every class-oriented or planning controller fails.

## Common held-out task

At beat 2304 freeze all weights. Score on a fresh common table for beats 2305–2560,
without updating. The primary prediction score is mean mixture log loss over
views 1 and 2, equally weighted. Also report base-view log loss, side-view mean
prediction MSE, mean noiseless squared error and expected physical elapsed time.
All policies use exactly 256 acquisition beats after training; no policy gains
by answering only the questions it selected. No held-out label enters acquisition.

Report posterior weight on the true visibility class, classification with
confidence >=.95, actual side readings, and one-step query losses separately.
The primary prediction target uses the full view distribution; it is not accuracy
on hidden source labels. Physical count and visibility class are separate fields.

## Prospective pilot gates

All cases count. Apply the following gates unchanged:

- `acquisition`: at least 22/24 seeds per stratum recover exactly the two true atoms.
- `identification`: adaptive_joint assigns >=.95 posterior to the correct
  visibility class in at least 44/48 primary worlds per stratum.
- `predictive_gain`: adaptive_joint gains >=.1 bit over base_only on the held-out
  side-view task in each stratum, with positive lower paired bootstrap bounds.
- `probe_economy`: adaptive_joint uses fewer than eight side readings on average
  per stratum, and its mean held-out loss is at most .05 bit above fixed_eight.
- `observation_identity`: base_only retains class weight .5; paired single and
  separated base-view streams match; single and colocated potential observations,
  policy decisions and forecasts match under every policy.
- `myopic_limit`: adaptive_class uses zero side readings and retains class weight
  .5 on all disjoint worlds with successful two-atom acquisition.

Report other controls even if they outperform the joint policy. A pass is a
bounded demonstration, not confirmation or an architecture-promotion decision.
For intervals average the two primary worlds within each seed before resampling
the 24 seed units; 2,000 resamples, RNG seed 97003, percentile indices 49 and 1949.
Keep strata separate. Intervals are exploratory and unadjusted for multiplicity.

## Reproducibility and independent audit

Before full execution, run only deterministic fixtures, including comparison of
quadrature information with a finer grid, and freeze protocol, runner, auditor,
tests, plus the reused lighthouse runner and auditor. Preserve original sources.
Save training observations, learned model, acquisition events, every policy
decision, potential outcomes for scorer replay, held-out data, metrics and hashes.

An auditor must not import either runner. It may use the existing independent
lighthouse auditor to reconstruct temporal acquisition. Independently rebuild
visibility hypotheses, chosen-view updates, information scores, metrics and gates.
Check identity controls, query budgets, no hidden-view updates, causal prefixes
and held-out isolation. Document any correction without overwriting an earlier
attempt. Geometry learning, predictable-occlusion retention and native integration
are outside this round.
