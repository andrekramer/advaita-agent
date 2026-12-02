# The Reflect experiment

*2 December 2026*

Reflect explored whether a learner could decide when to observe the world and when to check its own instrument. In a small constructed world, it could: choosing a reference measurement helped it distinguish changes in its surroundings from changes in its sensor. A further experiment exposed an important difficulty. A learner could become confidently wrong and stop making the only observation capable of correcting it. Valuing future predictions improved its overall performance, while occasional compulsory checks repaired more of the selected confident mistakes.

The question grew out of the connections described in [Which Way to Turn?](Which-Way-to-Turn.md), between Emad Mostaque’s work, the R-rule, and Advaita Agent. Squared differences can measure variation; a rotor can describe a turn. A learner still needs a reason to seek evidence and a way to decide what that evidence warrants. Reflect gave that question a concrete setting.

Imagine a box that produces a one with probability 0.8, read through a sensor that reports the bit correctly 90% of the time. The ordinary reading is therefore one with probability 0.74. Either of two changes can make the reports mostly zero: the source can reverse its bias to 0.2, or the sensor can become inverted, reporting correctly only 10% of the time. Both changes give exactly the same probability of an ordinary one: 0.26.

Every possible sequence of ordinary readings is equally likely under those two explanations. Even retaining the direction of the change cannot identify its cause. The learner needs a different interaction. It can put a known one through the same sensor: a functioning sensor then reports one with probability 0.9, while an inverted sensor does so with probability 0.1. This noisy reference provides evidence that ordinary sampling cannot supply.

The learner keeps a joint belief about the source and sensor, uses it to predict physical bits, and updates it after each chosen observation. Reflection has a limited behavioural meaning here: the learner represents a possible fault in its own means of observation and can act to investigate it. The possible explanations, sensor laws, reference reliability, and change hazard are supplied. Experience revises beliefs within that model.

The initial checks announced that one of the two changes had occurred, with equal prior probability. Ordinary observations preserved the ambiguity exactly. A reference measurement supplied 0.5310 bits of information about the cause and gave an expected 90% classification accuracy. After that measurement, another check offered only 0.2111 bits. With a charge of 0.25 bits per calibration, the adaptive policy checked once and stopped.

All five acceptance checks passed, including an uninformative-reference control. Bayesian updating, square-root weighting, and the equivalent angular update agreed to numerical precision. This establishes a precise geometric description of the same inference. The R-rule connection concerns how a change of belief can be represented as a turn; the choice of goal and action remains an additional modelling decision.

The [first simulation](results-v1/findings.txt) removed the change announcement. Each episode began unchanged, with a small known probability of a source reversal or sensor inversion before each decision. Four policies encountered the same underlying worlds and potential observations across 1,000 episodes of 100 steps. Predictions were scored against independent physical bits withheld from the learner.

| Policy | Prediction loss, bits per bit | Reference checks per episode | Cause accuracy ten steps after change |
| --- | ---: | ---: | ---: |
| Ordinary observations only | 0.8974 | 0 | 50.0% |
| Check every tenth step | 0.7800 | 10 | 90.9% |
| Adaptive information seeking | 0.7907 | 2.19 | 90.1% |
| Select checks using elapsed time and hazard alone | 0.8214 | 64 | 76.6% |

Lower prediction loss is better. Cause accuracy compares the two changed states in the 847 episodes with sufficient follow-up. Adaptive checking used 78% fewer reference measurements than periodic checking, at a small prediction cost. Its advantage over the hazard-only selector supported a role for received evidence in deciding when to check. The different probe budgets prevent attributing the performance differences solely to timing.

One trace revealed a failure worth pursuing. Two misleading calibration readings made the learner confidently blame its sensor when the source had actually reversed. It stopped checking. Its remaining ordinary observations could never resolve that mistake.

The [final experiment](final_round/results-v1/findings.txt) compared the original adaptive policy with two alternatives on 1,000 fresh episodes. One added a compulsory check after ten steps without calibration. The other used an approximate ten-step planning calculation to choose observations according to their expected contribution to future physical-bit predictions, including a charge of 0.25 per probe.

| Policy | Prediction loss, bits per bit | Reference checks per episode | Total prediction loss plus probe charge per episode |
| --- | ---: | ---: | ---: |
| Original adaptive policy | 0.7862 | 2.26 | 79.18 |
| Adaptive policy with occasional compulsory checks | 0.7642 | 10.89 | 79.14 |
| Future-value planner | 0.7668 | 2.35 | 77.26 |

The planner improved the combined score by 1.92 bits per 100-step episode relative to the original policy, with a paired descriptive 95% improvement interval of 1.05–2.79 bits. Compulsory rechecking gave the lowest prediction loss, but its additional probe cost left no clear advantage on that combined score. The planner changes both the objective and the planning horizon, so its improvement cannot be attributed to longer lookahead alone. These results use a fresh batch; comparisons between policies belong within each table.

To examine recovery fairly, all three policies were also started from identical mistaken beliefs. Ten episodes met the fixed criterion: the original policy assigned at least 90% probability to the wrong cause after a change, with at least twenty steps remaining. Recovery required at least 90% belief in the true cause for three consecutive steps within the next twenty. Compulsory rechecking recovered **7 of 10** cases, the planner **3 of 10**, and the original policy **none**. These are counts in a small subset selected by the original policy’s errors, not established general recovery rates.

The first eligible example made the mechanism visible. The learner assigned about 98% probability to a source reversal, although its sensor had inverted. The planner and original policy both declined to investigate further. A compulsory check reopened the question: its result raised belief in sensor inversion enough to make another check worthwhile under the original information-gain rule. Two further reference readings brought belief in the correct explanation above 92%.

Planning evaluates possible observations through present beliefs. An explanation assigned very little probability can appear too unlikely to justify checking, even when it is true. In this experiment, occasional checks preserved a route back to evidence after confidence had closed it. Across all episodes, the planner’s improved predictions did not reduce the time spent confidently favouring an incorrect cause.

For Advaita Agent, the result gives a concrete example of a distinction becoming useful through action. Source change and sensor change call for different predictions, but their difference becomes observable only through the reference interaction. The experiment supplies the distinction and the available intervention; learning to construct either remains a further question. Mostaque’s work provided a motivating analogy, while all of the experiments here were classical.

The completed round supports useful active self-calibration within a known model, and separates the value of choosing informative observations from the value of retaining opportunities for correction. Independent audits verified 700,600 decisions across the two comparisons and recovery continuations. The [first report](results-v1/report.txt) and [final report](final_round/results-v1/report.txt) provide the detailed results, limitations, traces, and reproduction commands.
