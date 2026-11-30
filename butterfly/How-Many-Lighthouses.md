# How many lighthouses?

*A follow-on experiment for the Advaita learner*

A learner watches one patch of light. It settles on a three-beat rhythm, yet its mistakes keep coming five beats apart. Could what it has been calling one light be two? Later, when one rhythm disappears, can it give up a distinction it once had good reason to make?

**Hypothesis.** Keeping the timing and sign of prediction errors lets a learner propose a change in the number of binary distinctions it uses. A fast proposal can then settle into the slow reference if it predicts fresh observations economically. The jump is observable: the learner commits to a different model and makes a prediction on which the old and new accounts disagree.

### A small world with room to grow

Give the learner one brightness reading per beat. Begin with one simulated beacon. Introduce a second and then a third at unannounced times, then switch off the second while the third continues. Begin with periods of three, five and seven beats; vary phases, periods and order across runs. Each active beacon is lit or dark on each beat. Their intensities add, including when two flash together. Add a little independent sensor noise. Only the experimenter knows the source labels and switch times.

Let a candidate model carry $k$ binary distinctions, with $0\leq k\leq4$. Its joint state is $z_t\in\{0,1\}^k$. At the cap there are just 16 configurations. A distinction can be a proposed on/off rhythm. Attention can read one coordinate or a relation across coordinates, such as *any lit*, *both lit* or *exactly one lit*. A new question about existing coordinates need not increase $k$. The experiment counts a new dimension only when the learner retains an additional coordinate. Here $k$ counts on/off distinctions; a rhythm’s period and phase also cost memory.

### How a jump earns its place

1. **Propose.** The slow model $N$ forecasts brightness. Keep a short history of signed residuals, $e_t=y_t-\hat y_t$. Let a fast candidate $A$ try adding a periodic pulse that recurs in the residual, retiming an existing pulse, or deleting one. Search a bounded set of periods and phases, without supplying the true ones. Try deletion periodically even when the fit is good. A redundant distinction can disappear quietly.
2. **Test on fresh beats.** Fit each proposal on the past, then compare $A$ and $N$ on the same subsequent readings using a common sensor-noise model. Count bits of predictive gain, $\sum_t\log_2[p_A(y_t)/p_N(y_t)]$, and subtract the extra bits needed to describe $A$ relative to $N$. Fix the parameter coding and decision window before testing. A simpler model can win on an equally good forecast. On acceptance, retain $A$ as the new $N$ and record the change in $k$.
3. **Change the view.** Two superposed rhythms can be reproduced by one programmed beacon. Give the learner a limited choice of viewing positions. At one position a headland can mask one source while the other remains visible. Include a control world with one beacon playing the identical combined pattern from the original viewpoint. Masking that single emitter attenuates its whole pattern together. Score the models’ predictions for the changed view before revealing the reading. A correct prediction about which rhythm survives is stronger evidence for two sources than fitting their sum.

### What would count as a result?

Compare against a learner fixed at one source, one fixed at the maximum, and an adaptive learner that retains only the *amount* of recent error. Give them the same observation and probe budgets. Report held-out predictive loss separately from description cost, the accepted $k$ over time, delay in adding **and retiring** a distinction, and false additions under noise. A temporary occlusion followed by reappearance tests whether the learner can retain a useful distinction through darkness. A permanently silent source justifies a simpler predictive account; its physical removal cannot be inferred from silence alone.

The telling result would be a learner that adds a coordinate when its errors acquire a rhythm, keeps it through a predictable occlusion, and later retires it when its separate predictions cease to earn their cost. In the Advaita reading, even *two lighthouses* is a distinction the learner has made and can examine again. Its practical worth shows up in what the learner can predict from another stretch of coast.

[Companion note: The Learner and the Witness](https://chatgpt.com/library?file_id=libfile_8cbc4a3b04ac8191ac3e773b3a2b1039&account_id=personal)
