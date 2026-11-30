# The learner and the witness

*Working note for future Advaita Agent experiments · 26 November 2026*

A lamp stays dark on the seventh beat. Yesterday that was surprising. Today the learner has come to expect it. The physical event is the same in both cases. What changed was something the learner retained. An experiment can ask what was retained, whether it improves a forecast, and whether the learner can discover a limit of its own way of looking. Those questions already make sense in an ordinary stochastic model. The Advaita reading concerns what we are entitled to call the observer once we have answered them.

## What the learner can compare

Let $A$ be a fast-changing proposal and $N$ a more slowly changing reference. Before a beat, each forecasts both *flash* and *rest*. After the beat, read off the probabilities $a$ and $n$ that the two forecasts had assigned to the outcome that occurred. The two-point Fourier butterfly suggests reading those values in sum and difference coordinates. With $M=\left(\begin{smallmatrix}a&n\\1&1\end{smallmatrix}\right)$,

$$
\det M=a-n,\qquad \operatorname{perm}M=a+n,\qquad
r=\frac{a-n}{a+n}.
$$

The two coordinates retain the original pair. The ratio alone keeps their relative disagreement and discards their scale. For positive probabilities, the saving made by the fast proposal on this beat is

$$
g=\log_2(a/n)=\log_2\!\frac{1+r}{1-r}.
$$

One bit saved per beat **on average** halves perplexity on the same sequence. A zero difference only says the forecasts agreed on the observed outcome. Both could have assigned the rest a probability of $1/100$. They would agree perfectly and both be surprised. Record their individual log losses as well as their difference.

The earlier *Direction and Strength* experiment makes a complementary distinction. Its sum of two evidence tallies measures how much experience one predictor retains. Here $a+n$ adds the probabilities assigned by **two predictors** to one event. Calling both sums “strength” would conflate them. One way to combine the experiments is to give each predictor its own pair of tallies and its own discount rate. Read out a probability from each pair, then compare the two forecasts above.

## What a stochastic world lets memory recover

Draw a repeat probability $p$ once. On each beat the lamp keeps its current state with probability $p$ and flips otherwise. Code its states as $+1$ and $-1$. For the symmetric transition matrix

$$
P=\begin{pmatrix}p&1-p\\1-p&p\end{pmatrix},
\qquad \mathbb E[X_{t+1}\mid X_t]=(2p-1)X_t.
$$

The sum and difference modes have eigenvalues $1$ and $\lambda=2p-1=\det P$. After $k$ beats the expected contrast carries a factor $\lambda^k$. This is the determinant as a *fold*: the learner can reuse one scalar to predict how a difference persists, reverses, or fades. Here the matrix describes the **lamp’s transitions**. In the previous section the matrix collected the **learner’s forecasts**. The shared algebra gives each interpretation a precise question of its own.

The permanent also answers a question. Start two independent copies of the lamp in opposite states. After one step they are still in opposite states if both repeat or both flip, with probability $\operatorname{perm}P=p^2+(1-p)^2$. That quantity is identical for $p$ and $1-p$. A learner that remembers the order of consecutive observations can distinguish a tendency to repeat from an equally strong tendency to alternate. Irreducible randomness at each step is compatible with a learnable regularity across steps. Whether chance is fundamental remains a metaphysical premise.

## Three probes

| Probe | Intervention | What would count as evidence |
|---|---|---|
| **An expected absence** | Train on six flashes followed by a rest. Give the learner access to phase in the cycle, or enough history to infer it. On a held-out seventh beat, turn the lamp on. | Record the probability of a flash just before the intervention. A learner that acquired the phrase gives the unexpected flash high log loss, even if $A$ and $N$ agree. Compare with a learner that knows only the overall flash frequency. |
| **Persistence in the chances** | Compare a lamp whose $p$ is drawn uniformly once per run with one whose hidden $p$ is redrawn independently and uniformly each beat. Use the same initialisation and score predictions before either memory updates. | In the first world, remembering repeats can improve future forecasts over a fair-coin baseline. In the second, the next repeat has conditional probability $1/2$ after every history. A lively $A-N$ signal can persist even where its expected predictive gain vanishes. |
| **A limit of the observer** | Choose $p=0.9$ or $0.1$ with equal odds and start the lamp in its fair stationary distribution. Initially observe every second beat. Then allow a one-beat gap between observations and record the gap. | At two beats the chance of seeing the same state is $p^2+(1-p)^2=0.82$ in both worlds. The entire sampled histories have the same law. At one beat the probabilities are $0.9$ and $0.1$. A single probe supplies evidence. Repeated probes can resolve the ambiguity. |

For the third probe, compare a learner that chooses its next gap with a fixed-schedule learner given the same observation budget. Score both on a common held-out task, such as forecasting the next **one-beat** transition. Scoring each only on the gaps it chose could reward selecting an easier question. This probe is especially revealing because a perfectly accurate two-beat predictor can have zero forecast mismatch and still have a good reason to look again sooner.

## Where the Advaita reading enters

Hoffman and colleagues describe a *trace* obtained by following a chain only on visits to a selected set of states. Sampling the lamp every second beat is a different operation, with kernel $P^2$. The connection is the question each makes explicit: **what was available to this observer?** Memory then adds a second question: **what survived from one observation to the next?** Von Foerster’s recursive account becomes relevant when what the learner remembers helps determine its next act of observation. [Hoffman and colleagues on trace chains](https://sites.socsci.uci.edu/~ddhoff/Hoffman_IONS_Proposal.pdf) · [Von Foerster, *Objects: Tokens for (Eigen-)Behaviors*](https://monoskop.org/images/b/bf/Von_Foerster_Heinz_2003_Objects_Tokens_for_Eigen-Behaviors.pdf)

The proposed Advaita exercise is to apply *neti, neti* even to what we have just called “the observer.” The lamp, the felt focus behind my eyes when I attend to it, the remembered expectation, and the thought *I was surprised* are all available to inquiry. In the model we can likewise inspect the forecast, the memory that produced it, the choice to look again, and any subsequent self-report. Adding another variable called “witness” would give us one more variable to inspect. A successful experiment could establish that the learner recognised a limitation of its own sampling and acted on it. Whether the surprise was felt, or what it means for such a distinction to appear in awareness at all, remains open. [Śaṅkara on consciousness and the empirical knower](https://plato.stanford.edu/entries/shankara/)

*Companion notes:* [The Geometry of the Veil](https://chatgpt.com/library?file_id=libfile_f460799474748191ada2893e29131dfa&account_id=personal) · [Advaita Agent — Direction and Strength](https://chatgpt.com/library?file_id=libfile_0ca11f8eba0c81919186516e168854b5&account_id=personal)
