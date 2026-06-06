# MMALS RC2O-prep - GitHub Publication Package

Date: 2026-06-06

This package publishes the RC2O-prep audit that closes the RC2N threshold-controller chapter and prepares the RC2O regime-certified deployment branch.

<p align="center">
  <a href="./paper/RC2O_prep_publication_report.md">
    <img src="https://img.shields.io/badge/Open-Article-0B5FFF?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="Open MD">
  </a>
</p>

## Core finding

RC2N-d produced a controlled negative result:

- MNIST robust: relaxed release nearly closes the clean no-repair gap.
- FashionMNIST robust: one false no-repair release appears on seed 2.

This confirms that a single entangled threshold controller cannot reliably handle both clean-regime release and ambiguous-regime lock.

## Main contribution

The package introduces a feature-only regime audit that separates:

1. dataset identity,
2. weak empirical regime labels,
3. regime labels inferred from validation/audit-memory features only.

This protects against the dataset-recognizer trap.

## Key specimens

- MNIST seed 1: clean-regime false lock.
- FashionMNIST seed 2: ambiguous-regime false release.

## Package structure

```text
paper/
  RC2O_prep_publication_report.md
  RC2O_prep_publication_report.pdf
  latex/rc2o_prep_publication_report.tex
  figures/
notebooks/
  MMALS_RC2O_prep_Selector_Regret_Feature_Only_Regime_Audit.ipynb
evidence/
  csv/
  execution/
src/
  rc2o_prep_audit.py
docs/
  12_year_old_story.md
  historical_lineage.md
```

## Next step

RC2O-v1: Feature-Only Regime Estimator + Hard Regime-Conditional Selector.
