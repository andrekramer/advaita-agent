# Which Way to Turn?

*Some familiar mathematics in Emad Mostaque’s paper led me back to a question about learning.*

When I first learned the Fast Fourier Transform as an engineering student at Trinity, I liked the fact that I could run it backwards. I could take a sound apart into frequencies and get the sound back. Its smallest step, the butterfly, does very little. Give it two numbers and it returns their sum and their difference, with a factor to keep the scale right. Recently I found myself wondering what I would lose if I kept the square of the difference. One answer is embarrassingly simple. I would no longer know which number had been larger.

What brought this to mind was Emad Mostaque’s *A Dot Product Is All You Need*. He starts with a geometry in which lengths and angles can be measured by a positive dot product. With further assumptions about probability, symmetry and the field, he reconstructs the quantum theory of a free scalar field. Early in the paper he uses a lattice. I found I could follow one piece of the argument by drawing just two sites and the edge between them.

Call the values at the sites $x$ and $y$. That edge contributes $(x-y)^2$ to the sum of squared differences across the lattice. Now scale the pair so that $x^2+y^2=1$ and put it through the butterfly. Out come two numbers,

$$
c=\frac{x+y}{\sqrt{2}},\qquad d=\frac{x-y}{\sqrt{2}}.
$$

If I read the pair as real amplitudes, the Born rule gives the two outcomes weights $c^2$ and $d^2$. The weight of the difference outcome is therefore exactly half the squared difference across my edge. Emad uses the edge quantity to describe how much the field varies between neighbours. The Born probabilities enter later in his argument. It was seeing the same little square doing two jobs that caught my attention. In my own learning experiments I had tried using a squared amplitude to select between alternatives, then putting the result back into the learner for another round.

A few pages later there was another familiar shape. One mode of Emad’s field picks up a phase $e^{-i\omega t}$. Draw the real and imaginary parts as two axes and the tip of an arrow turns in the plane. In a learning rule I’ve been calling the R-rule, I also use a rotor to turn an arrow. Mine represents the learner’s current direction. A second arrow represents a direction it has reason to move towards. Their *wedge product* carries an orientation. In the plane you can see it as the signed area of the parallelogram the arrows span. Exchange the arrows and the sign reverses.

Here the two calculations part company in an interesting way. For Emad’s mode, the frequency tells me how far the phase advances in a given time. For my learner, I still owe an account of why it should turn, in which direction, and by how much. A squared difference might give it a reason to take another look. On its own, the square has already discarded the sign.

I keep coming back to a small experiment. Imagine a box that usually sends out more ones than zeroes, and a reader that reports each bit. One morning the reports come back mostly zero. Perhaps the box has reversed its bias. Perhaps the reader has started reporting the opposite of what goes in. We can arrange those two faults so that every possible string of ordinary readings is equally likely under either explanation. The learner could spend the rest of the morning collecting excellent statistics about the wrong question.

Now give it one more operation. It can put a known one through the same reader. Checking takes a turn it could have spent sampling the box. Even a noisy check tells it something the ordinary readings never could. The reference bit, the reader and the learner can all sit on the same bench. Nothing in the experiment needs a view from outside.

That is about as far as I would take the resemblance for now. I can see how to measure a difference and how to represent a turn. The question I’d like to work on is smaller than deriving a learner from the laws of physics, and concrete enough to try. **Can a learner use the differences it has registered to decide when to take another reading of the world, and when to turn the instrument on itself?**

*Reading: Emad Mostaque, [A Dot Product Is All You Need](https://emad-ii.github.io/dot-product/files/A_Dot_Product_Is_All_You_Need_Final.pdf), especially §§2.3, 3.2 and 3.5.*
