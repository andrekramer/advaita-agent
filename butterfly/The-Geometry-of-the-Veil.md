# The Geometry of the Veil

*Two photons, a missing beat, and the difficulty of getting outside the picture*

When I studied engineering at Trinity, I fell in love with the Fast Fourier Transform. You could take a stretch of sound, look at the frequencies in it, and recognise a note that had been hard to hear. You could also run the transform backwards and recover the sound. I liked that last part. It gave me some confidence that what I had found in one description really belonged to the other.

The smallest Fourier transform takes two numbers and forms their sum and their difference, with a factor to keep the overall scale the same. I have been thinking about it again since two results arrived in November 2026, one concerning the primes, the other the cost of computing a polynomial called the permanent. What brought them together for me was a curious fact about that little Fourier transform. Put it in an optics lab and one of the things it describes is a click you never hear.

## The missing coincidence

Imagine sending two photons into a balanced beam splitter, one from each side, with a detector at each exit. Send them well apart in time and each photon has an even chance of leaving through either exit. On half the trials you expect to find one at each. Now bring their arrivals together, matching the photons in every respect that could distinguish them. In the ideal experiment the coincidences disappear. The photons still emerge. Both go to the same exit.

Up to a choice of phase convention, the matrix for that beam splitter is my old two-point Fourier transform,

$$
H=\frac{1}{\sqrt{2}}
\begin{pmatrix}1&1\\1&-1\end{pmatrix}.
$$

For a two-by-two matrix the determinant is $ad-bc$ and the permanent is $ad+bc$. The amplitude for one photon at each exit is the permanent of $H$. Its two terms are $-1/2$ and $+1/2$. They cancel. Slide one photon's arrival time away from the other's and the coincidences return. An experimentalist can plot the dip by counting them.

I had been tempted to give the determinant and permanent parts in a kind of creation story. The permanent would gather up every possibility and the determinant, with its extra minus sign, would carve out the visible world. The beam splitter made me reconsider. Here the permanent itself gives zero. And that zero is among the most informative things the apparatus can produce. Had I only been told that a detector failed to click, I could have concluded very little. What I need to know is which count fell away, under what change, and whether I could bring it back.

## What November added

Anthropic and OpenAI released Lean formalizations of the separation of VP from VNP. One consequence concerns the permanent of a general matrix over the complex numbers. I can write its rule in a sentence. Choose one entry from each row and each column, multiply the chosen entries, and sum over all such choices. Yet as the matrix grows, no family of polynomial-size arithmetic circuits can evaluate that polynomial exactly. The determinant, whose rule also ranges over all those choices but assigns a sign to each, admits an efficient calculation. The gap is between the work required by the two calculations. Our little beam splitter is easy to calculate on either count.

A few days earlier Levent Alpöge announced a proof, developed with Claude, of the Riemann hypothesis and its generalization to Dirichlet L-functions. Here there is another absence, this time one established by mathematical argument. Every nontrivial zero of the Riemann zeta function has real part one half. Search elsewhere in the critical strip and there are none.

What delights the engineer in me is what a zero has to do with counting. Make a staircase that jumps by $\log p$ at each prime $p$ and at each of its powers. In the explicit formula for this staircase, a zero $\rho=1/2+i\gamma$ contributes a term proportional to

$$
\frac{x^\rho}{\rho}=\frac{\sqrt{x}}{\rho}\,e^{i\gamma\log x}.
$$

The angle advances by equal amounts each time $x$ is multiplied by the same factor. A frequency has appeared on a scale of ratios. Taken together, with the other terms in the formula, these contributions recover the jumps at individual prime powers. The relation was known long before this November. What the proof settles is that the same square-root exponent belongs to every nontrivial zero.

Bohm's *implicate order* comes to mind here. His example was a drop of ink drawn out into fine threads in a viscous fluid. Reverse the motion carefully enough and the drop gathers again. Where was the drop when I could no longer see it? I can ask a similar question about the jump at 17 when I am looking at a sum over zeta zeros. I have changed the description so thoroughly that I scarcely recognise the thing I started with. In the arithmetic case I have a formula that takes me back. That is as far as I would carry the analogy into physics.

## Learning to hear a rest

Now imagine a light that flashes to a steady beat. Every seventh flash is missing. A learner encountering the sequence for the first time might acquire the beat, expect a flash, and register an error when the lamp stays dark. Later it might acquire the longer phrase. The lamp stays dark at exactly the same moment as before. This time the darkness confirms its expectation.

In my own notes I use two letters for processes that can take part in such a change. $A$ is an active proposal about what is happening. $N$ is a reference retained from experience. If both assign a probability to the next outcome before it occurs, let $a$ and $n$ be the probabilities they gave to the outcome we actually saw. For the matrix with first row $(a,n)$ and second row $(1,1)$, the determinant is $a-n$ and the permanent is $a+n$. Their ratio measures disagreement relative to their combined support. If the proposal gave the missing flash twice the probability the reference did, it saved one bit in describing that outcome. Future flashes give it plenty of opportunities to lose that bit again.

Suppose the proposal keeps earning its place and the learner incorporates it into $N$. Eventually $A$ and $N$ may agree on the seventh beat and their difference vanish. A zero has appeared in the learner while everything outside it has carried on as before. Agreement alone tells me little about what the learner knows. I would like to turn the lamp **on** for that seventh beat and see which learner is surprised.

That is the modest sense of *interiority* I have in mind. Part of what makes an event informative has a history inside the system that encounters it. If the system could speak, it might say, “Yesterday I was surprised when the light stayed off. Today I was surprised when it came on.” I think we could build something for which that was an accurate report. Whether anything feels surprise is a question the report leaves open.

## Who is looking through the veil?

In drawing the experiment I put the lamp on one side of the page and the learner on the other. I know when the lamp comes on. I know what the learner expected. From the comfort of my chair I can say exactly where the surprise arose. When I try to draw the corresponding picture of my own experience, I tend to put a small version of myself just behind my eyes, inspecting the result. It takes me a moment to notice that I have put him on the page too.

This is where my reading of Advaita catches up with the engineer. I can examine the light, my expectation of it, the little start when it comes on, and afterwards the thought that I was the one who was startled. Each is available to inquiry. *Neti, neti* asks me to carry that inquiry even to the figure I have appointed to do the looking. Calling him the witness has given him a title. I can still see him sitting there.

I take *tat tvam asi*, “that thou art,” as an invitation to question the distance I had imagined between the one looking and the whole in which the looking takes place. I have no experiment that will settle that reading. I do have a small clue as to why the question keeps returning. On the seventh beat there was time enough to expect the light, to register its absence, and to recognise that my expectation had changed. All of that happened here. Where, in the course of it, did I ever have to step outside?

*Andre Kramer, November 2026. Written with AI assistance.*

### Reading notes

- Scott Aaronson and Alex Arkhipov give the two-photon calculation in their discussion of the Hong–Ou–Mandel dip. [The Computational Complexity of Linear Optics](https://www.scottaaronson.com/papers/optics-toc.pdf)
- The two VP–VNP releases describe the scope of their formal statements. [Anthropic](https://github.com/anthropics/formal-math/blob/main/vp-vnp/README.md) · [OpenAI](https://github.com/openai/math/blob/main/lean/docs/379.md)
- Michael Rubinstein records the independent checks of the Alpöge–Claude proof. Andreas Strömbergsson derives the earlier explicit formula, including how to read it at a jump. [Verification and exposition](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/) · [The explicit formula](https://www2.math.uu.se/~ast10761/analtalt08/www_notes.pdf)
- David Bohm describes the reversible ink experiment in conversation with John Briggs and F. David Peat. [Interview with Bohm](https://paricenter.com/our-focus/david-bohm/interview-conducted-by-john-briggs-and-f-david-peat-with-david-bohm/)
- For the distinction between the empirical knower and awareness in Śaṅkara, see the section on consciousness, mind, and personal identity. [Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/shankara/)
