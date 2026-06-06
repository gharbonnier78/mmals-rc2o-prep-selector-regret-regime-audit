# MMALS RC2O-prep Historical Lineage

| version         | role                                                                                               | status                       |
|:----------------|:---------------------------------------------------------------------------------------------------|:-----------------------------|
| RC1b            | Established strong guarded context-gap core on FashionMNIST inferred-context benchmark.            | positive core evidence       |
| RC2M-alpha/beta | Dynamic boundary evidence and ambiguity lock; informative but unsafe as universal selector.        | diagnostic selector evidence |
| RC2N            | Regime-state safe deployment controller; fixed unsafe FashionMNIST override but over-locked MNIST. | safe but conservative        |
| RC2N-b          | Clean-context release gate; partially released MNIST without breaking FashionMNIST.                | partial clean release        |
| RC2N-c          | Explicit clean no-repair release; safe on FashionMNIST but still conservative on MNIST.            | partial no-repair release    |
| RC2N-d          | Relaxed no-repair release; nearly closes MNIST gap but false-releases FashionMNIST seed 2.         | controlled negative result   |
| RC2O-prep       | Selector-regret and feature-only regime audit; separates regime detection from policy selection.   | current artifact             |
| RC2O            | Future decoupled regime estimator plus conformal/regime-conditional safe selector.                 | next research object         |

The path is part of the contribution: each failure became a sharper object.
