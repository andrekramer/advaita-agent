# Witness probes, pilot 1

Prospective protocol · 30 November 2026 · Written before implementation and outcomes.

## Question and scope

Can prediction records distinguish acquired expectation, useful temporal memory,
and uncertainty hidden by an observation schedule? This is the first bounded
experiment from `The-Learner-and-the-Witness.md`. It is an isolated standard-library
Python pilot, not a change to the Advaita runtime. The lighthouse study follows
only after reviewing this round. No consciousness, general meta-learning, novel
algebraic information or architecture-promotion claim follows from these tests.

## Common rules

Score forecasts before incorporating their outcomes. Use base-2 log loss and
also report Brier loss. A and N are separate discounted Beta(1,1) predictors,
with evidence half-lives 64 and 1024 physical beats respectively. Priors do not
decay. Report their individual losses, observed-event ratio r=(a-n)/(a+n), and
g=log2(a/n); independently check g=log2((1+r)/(1-r)). These predictors are
experimental comparators, not the native learner's combined memory readout.

Freeze sources and this protocol by SHA-256 before the first full run. Save all
observations needed for replay, per-case results, aggregate scores and an audit.
Keep all seeds, including failures. Do not tune on these outcomes. Any correction
must be disclosed in the work log; a changed empirical rule requires a new round.
Intervals are percentile seed-bootstrap intervals, 2,000 resamples with seed
97001. A seed, not a beat, is the independent unit. This is exploratory evidence;
intervals are descriptive and not multiplicity-adjusted confirmation tests.

## 1. Expected absence

Supply cycle phase explicitly. Train A and N on 128 cycles of six flashes and
one rest, with decay on every physical beat for all seven phase cells. Train an
unconditioned cumulative Beta predictor on the same stream. Freeze forecasts
and score one normal cycle and a counterfactual cycle whose final rest becomes
a flash. Neither evaluation cycle trains the models. Record all seven forecasts.

Acceptance: both phase learners improve mean normal-cycle log loss by at least
0.1 bit over the frequency predictor; both assign the intervened flash at least
1 extra bit of loss relative to the frequency predictor. This demonstrates
learning conditional expectations with supplied phase, not discovering phase.
Separately verify the exact fixture A=N=.01 for an observed flash: r=0 and both
losses exceed six bits. High intervention surprise is a diagnostic, not a score
to optimise on ordinary data.

## 2. Persistence in the chances

Use 128 independent world seeds 51000–51127. Each has a fixed-p world with p
uniform on [0,1), and a redrawn-p world with a fresh independent uniform p on
every beat. Start the lamp in a fair state. Each world has 1,280 transitions;
the first 256 train the models, and the remaining 1,024 are scored pre-update.
Predict whether the lamp repeats, which is equivalent to forecasting its next
state given the current state. Compare A, N, a cumulative Beta predictor, and
the fair-coin predictor. All receive exactly the same observations per world.

Acceptance: N's fixed-world mean gain over the fair coin is at least 0.1 bit,
with a positive lower bootstrap bound. In the redrawn world the upper bound on
N's gain must be below .01 bit; this bounds a claimed useful effect and does not
prove a statistical null. Report both banks' losses and mean absolute r in each
world. The mathematical conditional repeat probability in the redrawn world is
exactly .5; disagreement cannot create predictive information there.

## 3. A limit of observation

Use 128 fresh seeds 52000–52127, balanced by assigning p=.1 to even seeds and
p=.9 to odd seeds. Policies never receive the seed or true p. Supply the two
hypotheses {.1,.9} with equal prior weight; this tests selection among supplied
explanations, not their discovery. Generate a shared physical path of 128 beats
starting in a fair state. Initially give every policy 32 observations at gap 2.
Then give each 32 further observations, with the next gap chosen before seeing
the next state. The observation likelihood under hypothesis p at gap d is
Pr(repeat)=(1+(2p-1)^d)/2. Maintain the Bayesian weight q on p=.9.

Policies:

- `two_only`: all further gaps are 2.
- `disagreement`: probe at gap 1 only if the two hypotheses differ by more than
  .05 in their gap-2 repeat forecast, with a cap of eight probes. Their gap-2
  forecasts are identical; this is a deliberately narrow mismatch-only ablation.
- `fixed_eight`: gap 1 for the first eight opportunities, then gap 2.
- `random_eight`: eight positions sampled without replacement independently of
  the world and observations, then gap 2 elsewhere.
- `adaptive`: choose gap 1 if its expected information gain about the supplied
  hypothesis exceeds .01 bit and fewer than eight probes have been used;
  otherwise choose gap 2. EIG = H(.1+.8q)-H(.1). Gap 2 has zero information gain.
- `one_only`: all 32 gaps are 1. This is the unrestricted-information reference,
  with the same observation count but a larger one-beat probe allowance.

Every policy gets 64 post-initial-state readings in total. Adaptive, fixed,
random and disagreement have the same maximum probe allowance, not necessarily
equal usage. Record actual probes and elapsed beats: gap selection changes the
duration. Use no time-dependent regimes. At the common deadline 128, evaluate
all frozen policies on the same 256 independently generated one-beat repeat
labels, never revealed during acquisition. Also report exact expected one-beat
log loss under the true p, which remains scorer-only. Policies do not learn from
held-out labels or hidden states between their readings.

Acceptance: adaptive improves held-out loss over two_only by at least .25 bit
with a positive lower paired interval; mean posterior weight on the true
hypothesis is at least .9; adaptive's mean loss is no more than .05 bit above
fixed_eight while using fewer than eight probes on average. Report all policy
contrasts, correct-side frequency, actual probe count and elapsed time. These
gates test resolving ambiguity and economical stopping. They do not require or
establish better accuracy than a front-loaded fixed schedule.

## Verification and next decision

Independent replay must reconstruct observations from recorded seeds, all
pre-update scores, posterior updates and choices, and summaries. Check identical
gap-2 likelihoods analytically and numerically, exact unchanged initial posterior,
probe budgets, shared held-out labels, and no decisions using future outcomes.
Keep validation results distinct from empirical gates. A failure is reported
without moving its threshold. After the round, document which mechanisms merit
a follow-up and which assumptions would have to be relaxed before integration.
