# Lighthouse rhythms, pilot 1

Prospective protocol · 30 November 2026 · Written before implementation/outcomes.

## Scope

Follow the witness pilot with temporal feature acquisition from aggregate
brightness: add a periodic pulse, replace its period/phase, or remove it.
No source labels reach the learner. Periodic unit pulses, additive brightness,
the time coordinate and Gaussian sensor noise with known standard deviation .2
are supplied assumptions. Learning amplitudes, visibility, viewpoint choice and
physical source identification are deferred. The Advaita runtime is unchanged.

## Worlds and evidence

Use 24 seeds 61000–61023. Seed 61000 uses periods [3,5,7]; others sample three
distinct periods from 3..11. Randomise phases and source order. For each seed
generate a common initial latent configuration and 2,048 Gaussian noise draws.
The four histories share these draws; no history name, parameters or change
times reach the learner.

- `growth_retire`: first pulse from beat 1, second from 513, third from 1025;
  second becomes permanently silent from 1537.
- `retime`: same acquisition; at 1537 advance the first pulse's phase by one
  modulo its period, with all three remaining present.
- `occlusion`: same acquisition; second is silent on beats 1537–1664 inclusive,
  then returns. Its history is identical to growth_retire through beat 1664.
- `stable`: only the first pulse, throughout.

There is no cue predicting the transient occlusion. Therefore retaining the
source through darkness is a diagnostic tradeoff, not a required gate. Predictable
occlusion would require a further visibility model. Silence supports simplifying
the predictive model, not a conclusion about physical removal.

Score the deployed retained model before seeing each brightness reading. Keep
the most recent 128 readings, propose at beats 128,192,...,1984, and validate the
single chosen proposal on the next 64 fresh readings. Freeze both proposal and
reference during that window. At its end, decide whether to adopt; then build
the next proposal using the now-past buffer. Validation windows do not overlap;
a completed window can be training evidence for a later proposal. Training gain
never substitutes for fresh predictive gain.

## Representation, code and admission

An atom (period,phase) emits 1 when t modulo period equals phase, otherwise 0.
Search periods 2..11, all phases: 65 possible atoms. Models are canonical sorted
sets of at most four distinct atoms. The initial model is empty. Joint binary
state count 2^k is not the number of possible temporal models.

For adaptive models use the fixed code L=3+7k bits: three bits for k and seven
per atom. Period and phase together identify the atom. Amplitude, baseline and
noise are fixed assumptions, not hidden fitted parameters. Candidate moves are
no change, one addition, one deletion, or replacement of one atom. Evaluate all
valid single edits, including deletions at every nonempty review. Each proposal
can change only one atom; this limits search, independently of the code penalty.

Rank candidates by training improvement in Gaussian log likelihood, in bits,
minus L(candidate)-L(reference). Include no change with score zero. Round ranking
scores to eight decimal places and break ties by lexicographic model order.
An accepted candidate must earn more than 12 bits of fresh net gain:

    (SSE_reference - SSE_candidate)/(2 * .2^2 * ln(2)) - delta_L > 12.

This is a fixed conservative switching hurdle, not a claimed familywise error
bound. Selection across many training candidates uses no validation labels.
There are at most 30 admission decisions per trajectory. Record every proposal,
training rank, fresh gain, code cost and acceptance, including rejected proposals.

## Seven arms

All arms get identical brightness streams, buffer length, proposal opportunities,
one validation candidate per opportunity and four-atom maximum except fixed-one.
They have the same exhaustive edit menu; record arithmetic work separately.

1. `signed`: form ordered residuals y - retained_prediction. Score single-edit
   changes by residual/pulse inner products and pulse overlap counts.
2. `ordinary`: enumerate the same candidate models and score their least-squares
   fit from sufficient statistics. Same code and admission rule. This strong
   comparator should be algebraically equivalent to signed; agreement is an
   engineering check, not evidence of a new learning advantage.
3. `unsigned`: replace residuals by their absolute values for proposal ranking.
   Score edits against the surrogate retained_prediction + abs(residual).
4. `shuffled`: deterministically shuffle the signed residual values within the
   training buffer, retaining the same values and discarding their time alignment.
   Score edits against retained_prediction + shuffled_residual.
5. `amount`: the proposal selector receives only residual mean square and its
   existing model. If mean square exceeds 1.25 * noise variance, draw one uniformly
   random nontrivial edit. Otherwise propose a uniformly random deletion every
   fourth proposal, if nonempty; choose no change elsewhere. This ablation loses
   both order and sign and is deliberately weaker than ordinary selection.
6. `fixed_one`: ordinary selection with one allocated slot (inactive or a pulse),
   code length fixed at 10 bits and at most one active atom.
7. `fixed_four`: ordinary selection with four allocated slots (each inactive or
   a pulse), fixed code length 31 bits and at most four active atoms. It is not
   forced to emit four nonzero pulses. Zero/inactive slots use one of the unused
   seven-bit symbols. Capacity is fixed; activity can change.

Only proposal ranking is altered in unsigned/shuffled/amount. Fresh admission
always uses the real observations with the common noise model. All arms retain
the same 128-reading buffer; these ablations do not establish physical memory
savings. Report encoded model bits separately from observations and computation.
The signed and ordinary algorithms can examine different numbers of arithmetic
terms; do not claim equal wall-clock work merely from equal candidate counts.

## Metrics and prospective pilot gates

Report ordinary online MSE and Gaussian log loss from beats 129–2048, and
separately for 1025–1536, 1537–1664 and 1665–2048. Densities can exceed one, so
continuous Gaussian log losses can be negative. Keep loss and model-code length
separate. At 2048 freeze each model and evaluate on a common fresh 256-beat stream
with the terminal regime continuing. Also report expected excess Gaussian loss
from noiseless mean error; test labels never enter acquisition or selection.

For each seed/history report active k, allocated code bits, additions, deletions,
replacements, first acquisition of each true atom, addition delay after its
introduction, retirement delay after 1537, retiming delay, and reacquisition
after 1665. A delay is null if not observed by 2048, never silently dropped.
Record exact terminal atom match as a descriptive diagnostic inside this supplied
family. Equivalent decompositions need not correspond to physical sources.

Gates (do not retune after outcomes):

- `growth`: on growth_retire at 1025–1536, signed improves mean loss by >=.05 bit
  against each of amount and shuffled, with positive lower paired intervals.
- `retirement`: at least 18/24 growth_retire trajectories finish with exactly two
  active atoms, and mean held-out MSE is at most .06.
- `retiming`: at least 18/24 retime trajectories finish containing the new first
  atom and excluding the old first atom; mean held-out MSE is at most .06.
- `noise_guard`: at most 2/24 stable trajectories ever carry or adopt k>1 after beat 512.
- `ordinary_equivalence`: signed and ordinary make identical model/admission
  decisions and match prediction scores within 1e-9 on every history/seed.

The full pilot passes only if all gates pass. Also report signed comparisons
against unsigned, fixed-one and fixed-four even if they disfavor the candidate.
Intervals use 2,000 paired seed bootstrap resamples, RNG seed 97002, percentile
indices 49 and 1949. Seeds are the independent units. These exploratory intervals
are unadjusted for multiple comparisons; passing does not constitute confirmation.

## Execution and audit

Use only deterministic contract fixtures before freezing. Hash protocol, runner,
auditor and tests before the first full run. Preserve raw brightness arrays,
proposal/admission records, terminal models, scores and hashes. The independent
auditor must not import the runner: reconstruct world draws, candidate choices,
fresh-window scores, model paths, summaries and gates. Verify causality, shared
history prefixes, terminal-label isolation and candidate capacity in fixtures.
Record any correction and preserve the original attempt. No post-outcome tuning,
automatic native integration or viewpoint study is part of this round.
