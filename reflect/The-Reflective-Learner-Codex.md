# The reflective learner
## A small Codex experiment in Bayes, rotation, and self-calibration

**Research question.** A learner encounters a surprising stream of readings. Did the source change, or did its own sensor change? Construct a world in which passive observations make the two explanations exactly indistinguishable. Give the learner one extra action: it can put a known reference through its own sensor. Can its uncertainty guide when it pays for that observation, and can it use the answer to improve its predictions about the world?

The idea of reflection here has a behavioural test. The agent represents a possible change in its own means of observation, predicts the consequences of checking it, and can act on the check. A source change and a sensor change call for different beliefs about the next physical bit even when the next sensor reading has the same distribution.

### 1. The world and the two probes

Each ordinary query draws an independent physical bit X. The unchanged source has P(X=1)=0.8. The unchanged sensor reports X correctly with probability 0.9. Errors are independent across queries. A source reversal changes 0.8 to 0.2. A sensor inversion changes its probability of reporting X correctly from 0.9 to 0.1. A calibration query supplies the known bit X=1 through that same sensor. Each query returns one observed bit Y and consumes one step.

| Hidden state | P(X=1) on an ordinary draw | P(Y=1) on ordinary query | P(Y=1) on calibration |
|---|---:|---:|---:|
| Unchanged, U | 0.8 | 0.74 | 0.9 |
| Source reversed, W | 0.2 | 0.26 | 0.9 |
| Sensor inverted, S | 0.8 | 0.26 | 0.1 |

For the first run, tell the agent that exactly one change has just occurred. Give W and S equal prior weight, and hold the cause fixed for 20 decisions. This deliberate simplification separates the ability to identify a change from the ability to notice one. The second run below removes the announcement. Keep ground truth, raw X, and simulator random state private to the evaluator.

### 2. One update, three equivalent descriptions

Write p=P(S), so 1−p=P(W) in the two-cause run. For the chosen action and the observation actually received, let a=P(y|S,action) and n=P(y|W,action). Use the complements of the table entries for y=0. Forecast before reading y. Then apply the following equivalent updates.

- **Bayes.** The forecast probability for the observed outcome is Z=(1−p)n+pa. The posterior is p′=pa/Z.
- **Born-like selection.** Set ψ=(√(1−p),√p). Multiply by the diagonal matrix diag(√n,√a) and normalize by √Z. Squaring the second component gives p′. The squared norm before normalization gives the predictive weight of the outcome. The simulator supplies the observation through the selected probe.
- **Rotor coordinates.** Set θ=atan2(√p,√(1−p)). The exact finite turn ends at θ′=atan2(√(pa),√((1−p)n)). A planar rotation through θ′−θ takes the old unit vector to the new one. Its angle depends on the state and the evidence.

For positive probabilities, log odds ℓ=ln[p/(1−p)] increase by ln(a/n). The signed contrast r=(a−n)/(a+n) is the determinant divided by the permanent of the matrix with rows (a,n) and (1,1). Hence Δℓ=2 atanh(r). Differentiating θ gives dθ/dℓ=½√(p(1−p)). This recovers the probability-dependent factor in the R-rule. The derivative gives a local sensitivity. Use the exact finite turn for strong evidence. The R-rule’s choice of a goal or drive is an additional modelling decision.

### 3. How to iterate and reflect

At each step retain the posterior on hidden states. It plays two roles. At the object level, marginalize it against the first column of probabilities to forecast the next ordinary physical bit. At the reflective level, marginalize it over S to forecast whether the sensor is inverted. Maintain one joint account of the evidence so each observation is counted once.

For each possible action u, predict both outcomes and calculate their hypothetical posteriors. Denoting the current distribution over hidden states by b, use

    gain(u) = H(b) − Σ_y P(y | b,u) H(b updated by u,y)
    score(u) = gain(u) − cost(u)

Use base-two entropy, ordinary cost zero, and calibration cost 0.25 bits. Choose the largest score and prefer the ordinary action on a tie. Execute only the chosen action and install only the posterior for the outcome actually received. The next decision uses that posterior. This one-step policy makes the goal explicit: resolve uncertainty about the hidden cause at an acceptable cost.

### 4. Acceptance checks with known answers

1. **Indistinguishability.** For any ordinary transcript, the likelihood ratio S/W is exactly one. Starting at equal odds, 20 ordinary readings leave p=0.5 for every possible sequence. The predicted next ordinary sensor bit stays at 0.26, while the predicted next physical bit remains at 0.5.
2. **Value of a reference.** At equal prior odds, ordinary information gain is zero. Calibration gain is 1−H₂(0.1)=0.5310044064 bits. The policy calibrates. A reference reading of 0 moves P(S) to 0.9 and P(next physical bit=1) to 0.74. A reading of 1 moves them to 0.1 and 0.26. In either case the next ordinary sensor forecast remains 0.26.
3. **Stopping.** After that reference reading, another calibration is worth 0.2110814521 bits. At cost 0.25 the policy resumes ordinary observations and pays exactly once in this run. At equal priors, forced calibration and this policy have the same expected 90% one-probe cause-classification accuracy. Passive classification gives 50% in balanced episodes.
4. **Geometry.** Compare all three updates step by step for priors 0.01, 0.25, 0.5, 0.75, 0.99 and both outcomes of both probes. Target absolute agreement within 1e−12. Check the derivative separately by finite difference at interior log odds. A large likelihood ratio tests the distinction between the finite turn and its linear approximation.
5. **Negative control.** Give the calibration probe identical outcome laws in W and S. Its information gain about the cause must vanish. With positive cost the agent always chooses ordinary observations. Any systematic cause-classification advantage in this condition warrants a check for information leakage.

### 5. Does the agent initiate its own check?

Start in U. Before each decision, U persists with probability 0.98 or transitions to W or S with probability 0.01 each. W and S are absorbing. Use this same known hazard in the simulator and the filter. With posterior b from the preceding step, the prior for the new step is (0.98 b_U, b_W+0.01 b_U, b_S+0.01 b_U). Use that prior for prediction, action selection, and conditioning. The agent sees neither the change time nor a change flag. The normalized componentwise square-root likelihood update extends directly to the three hypotheses.

Compare three policies on the same latent episode schedules: ordinary only, calibration every tenth step, and the information-gain policy. Use 1,000 seeded episodes of 100 steps as a starting budget. Give each policy access to matching random draws indexed by episode, step, and action. Publish the seed. Compare calibration counts alongside accuracy so a policy’s expenditure is visible.

Before each action score the predicted next ordinary physical bit against a held-out source draw, including on calibration steps. Keep this score and draw out of the agent’s inputs. Report mean binary log loss in bits, calibration queries before/after the change, and cause accuracy at ten steps after change for episodes with that much follow-up. Count a posterior tie as half credit when comparing W with S. Show one trace per cause with action, observed bit, pre-action forecast, and posterior. Report the measured trade-off even if periodic calibration performs as well as the adaptive policy.

### 6. What the result would establish

The exact checks establish an equivalence between Bayesian updating and an evidence-dependent turn in square-root coordinates. They cannot establish a predictive advantage for the rotor over Bayes: disagreement between those implementations indicates an error. The policy comparison asks a different, empirical question about the value of letting a learner choose when to examine its own sensor.

Mostaque’s construction supplies the motivating analogy. With a positive inner product and additional probability, symmetry and field assumptions, it reconstructs a free scalar field and squared-norm outcome probabilities. This experiment takes the squared norm as a readout and adds a sensor, memory, alternative interventions and an explicit goal. Both experimental stages are classical. A later phase-sensitive experiment could use two states with identical probabilities in the ordinary basis and opposite predictions after a two-point Fourier transform. The present calibration probe has a physical interpretation of its own.

The earlier heat ring gives a useful later baseline for retaining an average reading. Its passive performance faces the same exact indistinguishability result. Levin’s basal-cognition question enters at the level of observable competence: what can the system recover by acting on its relation to the world? Conscious awareness and the origin of spacetime remain philosophical motivations.

### Coda. Can such a world learn itself?

Mostaque starts with a positive dot product and asks what physical structure follows under his additional probability, symmetry and field assumptions. A question remains for a part of that world which keeps a trace of what has happened and can choose how to look again. When its readings change, can it discover whether the change occurred in the source or in its own way of observing?

**Corollary for the binary model.** Once the cause is fixed, every ordinary transcript has the same likelihood under W and S. Any number of ordinary readings therefore preserves their prior odds. A calibration reading of 0 multiplies the odds S/W by nine. A reading of 1 divides them by nine. If both causes have positive prior weight and the learner keeps taking independent calibration readings, the posterior probability of the true cause tends to one almost surely. To see why, track the log odds in favour of the true cause. Each check adds ln 9 with probability 0.9 and subtracts ln 9 with probability 0.1. The average increment converges to 0.8 ln 9, which is positive. This repeated-check result describes what the probe makes learnable. The cost-sensitive policy in the first experiment already finds a second check too expensive after the first.

The source, sensor, reference and learner can all belong to the same model world. The known reference gives the learner a second relation it can bring about from within. It can then learn both how to interpret the next reading and whether its own sensor has changed. In that limited but literal sense, **a world can learn about itself from within**.

The physical conjecture is that a world satisfying Mostaque’s assumptions can realize such a learner. Establishing that would require exhibiting a subsystem that stores a record, maintains a reference, and uses the record to choose a physical interaction. The corollary tells us what that subsystem would have to achieve.

Background reading: [Mostaque, A Dot Product Is All You Need](https://emad-ii.github.io/dot-product/files/A_Dot_Product_Is_All_You_Need_Final.pdf) · [Levin, Technological Approach to Mind Everywhere](https://arxiv.org/abs/2201.10346) · [Jacobs, Quantum Measurement Theory and its Applications, chapter 1](https://www.quantum.umb.edu/Jacobs/QMT/QMT_Chapter1.pdf)

### Paste into Codex

> Read this brief and inspect the repository for an existing learner, simulator, or test harness. Implement the two-cause experiment first and run the five acceptance checks. Then implement the unannounced-change experiment with the three policies. Keep the environment separate from the learner. Use standard-library Python if the repository has no established convention. Deliver runnable code, a command to reproduce the run, the exact-check results, the policy comparison with probe costs, and one annotated trace for each cause. Explain which conclusions follow from the algebra and which depend on the simulations.
