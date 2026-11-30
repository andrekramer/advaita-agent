# Lighthouse pilot 1: learning and revising rhythms

30 November 2026. **All five prospective gates passed.** The first frozen run
completed 24 seeds, four histories and seven learner variants: 96 world cases
and 672 trajectories. An independent auditor reconstructed all 20,160 admission
decisions and 1,376,256 online predictions. The Advaita runtime remains unchanged.

## What was learned

The learner received a brightness reading and time on each beat. It searched
65 supplied period/phase combinations, starting from no pulses and using at most
four. It learned which rhythms to retain from their superposition, without
receiving source labels, switch times or history names. The fast proposal A was
one candidate edit; the slow reference N was the currently retained model.

Each proposal was fitted/ranked on the previous 128 observations and then tested
on the next 64. Admission required more than 12 bits of predictive gain after the
change in model-code length. Code length was three bits for the active count plus
seven per retained rhythm. Amplitudes were fixed at one, the baseline at zero and
sensor standard deviation at .2. Those are supplied modeling assumptions.

Terminal performance after 2,048 training beats is below. Each model was frozen
for 256 fresh held-out beats. Expected excess loss compares its noiseless mean
with the true mean; zero means the terminal forecasts matched the generator.

| History | Exact terminal rhythm matches | Active k | Held-out MSE | Expected excess bits/beat |
|---|---:|---:|---:|---:|
| growth_retire | 24/24 | 2 | 0.040069 | 0.000000 |
| retime | 24/24 | 3 | 0.040069 | 0.000000 |
| occlusion | 24/24 | 3 | 0.040069 | 0.000000 |
| stable | 24/24 | 1 | 0.040069 | 0.000000 |

The shared noise variance is .04. Identical held-out MSEs for correct models
reflect paired noise draws, not separate confirmations across histories. These
are matches inside the supplied pulse family, not proof of the number of physical
lighthouses: one programmable emitter can reproduce the same aggregate signal.

## What the controls establish

**Signed residuals and ordinary least squares produced identical candidate,
admission and retained-model decisions on every seed and history.** Their online
predictions and losses matched exactly. The residual form is a useful way to
implement and inspect the same criterion; it has no demonstrated learning
advantage over this ordinary selector.

Retaining residual timing helped substantially compared with shuffled residuals
or error magnitude alone. Sign had a more specific role. The unsigned arm learned
new pulses faster on average in the growth window, but failed to remove stale
pulses after permanent silence and failed to replace the old phase after retiming.
It therefore remained useful through temporary darkness, where those same
unchanged pulses returned.

The following entries are **control loss minus signed loss**, in bits per beat,
with 95% paired seed-bootstrap intervals. Positive values favor signed. Growth is
1025–1536; both late columns are 1665–2048. The corresponding acquisition windows
are shared across changing histories, so their repeated evidence is counted once.

| Control | Growth | Late permanent silence | After temporary silence |
|---|---:|---:|---:|
| ordinary | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] |
| unsigned | -0.249613 [-0.341340, -0.162383] | 2.955969 [2.479494, 3.484453] | -0.670886 [-0.975070, -0.398745] |
| shuffled | 8.464391 [7.578530, 9.378204] | 6.091177 [4.881949, 7.419731] | 6.979319 [5.780283, 8.303610] |
| amount | 7.000688 [5.941309, 8.053420] | 4.336376 [3.478761, 5.191224] | 5.771899 [4.984626, 6.586156] |
| fixed_one | 4.618206 [4.145295, 5.139688] | 1.927923 [1.698935, 2.173532] | 5.220805 [4.589391, 5.925187] |
| fixed_four | -0.027131 [-0.060954, 0.000000] | 0.016311 [0.000000, 0.048932] | -0.055400 [-0.151177, 0.000000] |

Terminal held-out MSE includes every control, including the strong fixed-capacity
selector. Fixed-four permits inactive slots and attained the correct terminal
model in all histories. This experiment does not show a general predictive
advantage over allocating four slots in advance.

| Arm | Permanent silence | Retiming | Temporary silence | Stable |
|---|---:|---:|---:|---:|
| signed | 0.040069 | 0.040069 | 0.040069 | 0.040069 |
| ordinary | 0.040069 | 0.040069 | 0.040069 | 0.040069 |
| unsigned | 0.221165 | 0.183057 | 0.040069 | 0.040069 |
| shuffled | 0.384098 | 0.514086 | 0.441704 | 0.178154 |
| amount | 0.274445 | 0.446463 | 0.359215 | 0.102329 |
| fixed_one | 0.162724 | 0.333932 | 0.341926 | 0.040069 |
| fixed_four | 0.040069 | 0.040069 | 0.040069 | 0.040069 |

## Retirement has a return cost

All 24 signed runs acquired the first pulse at decision beat 192. The second
pulse was acquired 127 beats after introduction in five cases and 191 beats after
in 19. The third needed 127 beats in seven cases and 191 in 17. These delays
include the fixed review schedule and prospective validation; they are not
intrinsic lower bounds on temporal learning.

After permanent silence, 13/24 runs retired the second pulse with delay 127 and
11/24 with delay 191. After a phase change, eight retimed with delay 127 and 16
with delay 191. Every stable signed run stayed at one active pulse after beat 512.

Temporary silence and permanent silence share the same observations through beat
1664. Exactly the same 13 runs retired the second pulse at that boundary, one
beat before it returned in the temporary history. Eleven retained it. Of the 13
that retired, three reacquired it after 127 beats and ten after 191. All eventually
recovered the correct three-pulse model. The unsigned arm, which retained all
three pulses, had lower loss immediately after their return.

That is the central limitation of this round. An uncued 128-beat absence gives
no advance information about whether it will last. More conservative retention
could change the tradeoff, but this experiment did not test an archive or a
visibility model. Passing the declared gates does not erase this return cost.

## Resource accounting

Mean work per growth_retire trajectory:

| Arm | Ranked candidate models | Projection terms | Quadratic terms | Mean encoded model bits |
|---|---:|---:|---:|---:|
| signed | 5643.8 | 38400 | 16605.3 | 16.631 |
| ordinary | 5643.8 | 38400 | 38445.0 | 16.631 |
| fixed_four | 5661.6 | 38400 | 38807.8 | 31.000 |
| amount | 0.0 | 0 | 0.0 | 9.611 |

All arms retain 128 brightness readings, use the same observation stream and
validate at most one candidate per opportunity. The amount-only selector sees
only residual mean square when proposing, but the implementation retains the
same buffer for controlled comparison. The signed delta calculation uses fewer
quadratic terms than the direct scorer in this implementation; these partial
operation counts are not a wall-clock performance benchmark. Cached features,
candidate enumeration and prediction work also consume resources.

Encoded bits are the declared model code, not measured Python memory or a claim
that deleting a pulse frees the entire observation history. A fixed-four model
uses a constant 31-bit code even when some slots are inactive. Any comparison of
physical memory would require implementing and measuring the representations.

## Gates, audit and limits

| Prospective gate | Outcome |
|---|---|
| growth | Pass |
| noise_guard | Pass |
| ordinary_equivalence | Pass |
| retiming | Pass |
| retirement | Pass |

Eight contract fixtures passed before source freeze. The independent auditor
imports no runner code. It regenerates all world observations and held-out noise,
reconstructs proposals via quadratic sufficient statistics, rescores fresh
validation windows, rebuilds model trajectories, and checks structural metrics,
paired bootstrap intervals, gates and matching history prefixes. Source and
artifact hashes match; no post-outcome correction, rerun or tuning was needed.

The worlds have strong unit pulses, a small correct dictionary, known noise,
stationary periods between announced-to-the-scorer changes and a four-pulse cap.
This is a bounded pilot with exploratory, unadjusted intervals. It does not test
unknown amplitudes, drifting periods, out-of-dictionary rhythms, correlated noise,
learned proposal languages or scaling. It also does not test choosing a viewpoint.

## Implication for Advaita and the next boundary

The reusable mechanism is concrete: retain temporal residual structure, propose
a local representation edit, validate it prospectively, and keep an inspectable
record of the prediction gain and description cost. Adding, replacing and retiring
a pulse are useful operations within the supplied language. The ordinary control
shows that their effectiveness does not require a special butterfly algebra.

Keep this implementation experimental. A future bridge to the main learner should
preserve candidate meaning, observation provenance and fresh admission, with
native compatibility checks. The supplied fixed-amplitude pulse model is not a
drop-in replacement for the direction/strength evidence banks.

The next proposed study is viewpoint-based discrimination between several emitters
and one emitter reproducing their combined rhythm. It needs explicit, learnable
visibility assumptions: a temporal decomposition alone cannot forecast which
rhythm an unseen headland will obscure. Retention through predictable occlusion
is a related later test once visibility is represented. No viewpoint run or native
integration was performed in this round.

## Artifacts and reproduction

- [Prospective protocol](../../lighthouse_protocol.md)
- [Source freeze](manifest.json)
- [All observations, proposals and decisions](cases.jsonl.gz)
- [Summary, intervals and gates](summary.json)
- [Independent audit](audit.json)
- [Descriptive delay and failure diagnostics](descriptive.json)
- [Work log](../../WORK_LOG.md)

From the repository root:

```sh
python3 -m unittest discover -s butterfly -p 'test_lighthouse.py' -v
python3 butterfly/audit_lighthouse.py
python3 butterfly/report_lighthouse.py
```

To reproduce without overwriting the recorded result:

```sh
python3 butterfly/run_lighthouse.py --out /tmp/butterfly-lighthouse-replay --freeze
python3 butterfly/run_lighthouse.py --out /tmp/butterfly-lighthouse-replay
python3 butterfly/audit_lighthouse.py --out /tmp/butterfly-lighthouse-replay
python3 butterfly/report_lighthouse.py --out /tmp/butterfly-lighthouse-replay
```
