# RC2O-prep — 12-year-old version

Imagine a mushroom network under a forest.

The mushroom can choose different underground paths to feed trees.

Sometimes the forest is clear. The mushroom can see the right tree easily.
That is like MNIST. In that case, the simple path can be best.

Sometimes the forest is foggy. Several trees look similar.
That is like FashionMNIST. In that case, the mushroom should not trust the simple path too quickly.
It should keep the guarded path.

RC2N-c was careful. It protected the foggy forest, but it was too careful in the clear forest.

RC2N-d was braver. It helped the clear forest, but once it was too brave in the foggy forest.

So the lesson is not "try another random rule."

The lesson is:

1. First ask: is the forest clear, foggy, weak, or unknown?
2. Only after that, choose the path.
3. If the forest is unknown, do not pretend. Keep the safe path or abstain.

That is RC2O.

RC2O-prep is the notebook that studies the mistakes:
- MNIST seed 1: the forest was clear, but the mushroom stayed too guarded.
- FashionMNIST seed 2: the forest was foggy, but the mushroom trusted the simple path.

Those two mistakes teach the mushroom how to build a better map.
