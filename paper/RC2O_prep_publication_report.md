# MMALS RC2O-prep: Selector-Regret and Feature-Only Regime Audit

**Date:** 2026-06-06  
**Status:** GitHub publication report / Phase-1 consolidation artifact  
**Scope:** Audit artifact, not a new training harness.

## Abstract

This report documents the transition from the RC2N threshold-controller family to the proposed RC2O regime-certified deployment controller for MMALS. The central result is a controlled negative finding: RC2N-d nearly closes the MNIST clean-regime no-repair gap, but it false-releases `proto_global_no_repair` on FashionMNIST seed 2. Together with RC2N-c, which was safe on FashionMNIST but too conservative on MNIST, this establishes that the entangled threshold controller has reached its practical ceiling.

The audit introduces a feature-only regime diagnostic that separates dataset identity, weak empirical labels, and regime labels inferred from validation/audit-memory features. This protects against the dataset-recognizer trap and prepares the next architectural step: RC2O, a decoupled regime estimator plus regime-conditional and conformal safe selector.

## 1. Historical context

The MMALS path matters as much as the final score. The RC2 line did not randomly tune thresholds; it progressively exposed a deeper object.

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

## 2. Controlled pair: why RC2N-d matters

RC2N-c and RC2N-d form a controlled pair:

| Controller | FashionMNIST behavior | MNIST behavior | Interpretation |
|---|---|---|---|
| RC2N-c | Safe on ambiguous FashionMNIST | Too conservative on clean MNIST | Good lock, insufficient release |
| RC2N-d | False no-repair release on FashionMNIST seed 2 | Near no-repair oracle on MNIST | Good release, insufficient lock |

This is stronger than a simple pass/fail. It shows that one entangled threshold stack cannot simultaneously satisfy the clean-regime release requirement and the ambiguous-regime lock requirement.

## 3. Key specimens

| specimen_id         | why_it_matters         | reported_regime   | feature_only_regime_label   |   feature_only_regime_confidence | selected_policy_variant                    | best_final_policy_variant   |   selector_regret | correct_behavior                             |
|:--------------------|:-----------------------|:------------------|:----------------------------|---------------------------------:|:-------------------------------------------|:----------------------------|------------------:|:---------------------------------------------|
| MNIST_seed_1        | false_lock_specimen    | AMBIGUOUS_CONTEXT | CLEAN_CONTEXT               |                             0.93 | context_temp_blend_selected_head_guard_035 | proto_global_no_repair      |            0.0035 | release no-repair                            |
| FashionMNIST_seed_2 | false_release_specimen | AMBIGUOUS_CONTEXT | AMBIGUOUS_CONTEXT           |                             0.85 | proto_global_no_repair                     | context_gap_selected        |            0.0395 | block no-repair and lock guarded context-gap |

The two specimens define the RC2O target:

- **MNIST seed 1:** feature-only evidence says `CLEAN_CONTEXT` with high confidence, but release was blocked.
- **FashionMNIST seed 2:** feature-only evidence says `AMBIGUOUS_CONTEXT`, but no-repair was released.

## 4. False lock / false release table

| dataset      |   seed | selected_policy_variant                    | best_final_policy_variant   |   selected_final_avg_acc |   oracle_best_final_avg_acc |   selector_regret | feature_only_regime_label   | release_allowed   | false_lock   | false_release   |
|:-------------|-------:|:-------------------------------------------|:----------------------------|-------------------------:|----------------------------:|------------------:|:----------------------------|:------------------|:-------------|:----------------|
| MNIST        |      1 | context_temp_blend_selected_head_guard_035 | proto_global_no_repair      |                  0.96125 |                     0.96475 |            0.0035 | CLEAN_CONTEXT               | False             | True         | False           |
| FashionMNIST |      2 | proto_global_no_repair                     | context_gap_selected        |                  0.8995  |                     0.939   |            0.0395 | AMBIGUOUS_CONTEXT           | True              | False        | True            |

## 5. Feature-only regime labels

The audit deliberately separates three notions:

| Field | Meaning |
|---|---|
| `dataset` | Dataset identity; forbidden for feature-only regime inference |
| `empirical_regime_label_weak` | Human weak label used for analysis |
| `feature_only_regime_label` | Label inferred from validation/audit-memory global signals only |

The current first-pass feature-only estimator uses global validation/audit-memory signals such as proxy dispersion, Hydro turbulence/output drift, Energy Context Probe success, LSA cosine, and min-task proxy stability. It does **not** use final-test scores, dataset name, or candidate final ranking.

This avoids the incorrect shortcut:

```text
MNIST -> clean
FashionMNIST -> ambiguous
```

The target is instead:

```text
validation-memory trace -> clean / ambiguous / weak / unknown
```

## 6. Figures

![Selector regret by seed](figures/selector_regret_by_seed.png)

![Specimen confidence](figures/specimen_regime_confidence.png)

![Specimen selected vs oracle](figures/specimen_selected_vs_oracle.png)

## 7. Proposed RC2O architecture

```text
Validation/audit-memory traces
        |
        v
Feature-only regime estimator
        |
        v
Regime confidence set: {clean}, {ambiguous}, {clean, ambiguous}, {unknown}
        |
        v
Regime-conditional policy selector
        |
        v
release / lock / fallback / abstain
```

The key change is:

> Regime is no longer a soft feature inside the release gate. Certified regime becomes a deployment constraint.

Operational rule:

```text
if certified_regime == AMBIGUOUS_CONTEXT:
    block no-repair release and lock guarded context-gap unless strict external dominance is certified

if certified_regime == CLEAN_CONTEXT:
    allow no-repair release under non-catastrophic safety gates

if certified_regime == UNKNOWN_OR_MIXED:
    abstain or fall back to safe anchor
```

## 8. 12-year-old version

Imagine a mushroom network under a forest.

Sometimes the forest is clear. The mushroom can see the right tree. That is like MNIST. The simple path can be best.

Sometimes the forest is foggy. Several trees look similar. That is like FashionMNIST. The mushroom should keep the guarded path.

RC2N-c was careful: it protected the foggy forest but stayed too guarded in the clear forest.

RC2N-d was braver: it helped the clear forest, but once it trusted the simple path in the foggy forest.

So the next rule is:

1. First ask: is the forest clear, foggy, weak, or unknown?
2. Only after that, choose the path.
3. If the forest is unknown, keep the safe path or abstain.

That is RC2O.

## 9. GitHub package structure

```text
README.md
paper/
  RC2O_prep_publication_report.md
  RC2O_prep_publication_report.pdf
  latex/rc2o_prep_publication_report.tex
  figures/
notebooks/
evidence/
  csv/
  execution/
src/
docs/
```

## 10. Conclusion

RC2O-prep closes the RC2N threshold-tuning chapter. It shows that the regime signal is already partly present in validation/audit-memory features, but the deployment controller must enforce regime-conditional decisions. The next research object is therefore RC2O: a feature-only regime estimator, regime-conditional policy selection, and eventually conformal coverage semantics for abstention and safe deployment.
