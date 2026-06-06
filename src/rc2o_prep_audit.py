#!/usr/bin/env python3
"""RC2O-prep audit runner.

This script expects RC2N-d robust ZIP packages and emits the CSV audit tables
used in the publication report.

The key design rule is that feature_only_regime_label must not use:
- dataset name,
- final-test score,
- final candidate ranking.

It should use validation/audit-memory global features only.
"""

from pathlib import Path
import argparse
import zipfile
import json
import pandas as pd
import numpy as np

DEPLOYABLE_VARIANTS = [
    "context_blend_selected_global",
    "context_gap_selected",
    "context_temp_blend_selected_global",
    "context_temp_blend_selected_head_guard_035",
    "generic_weak_boundary_latent_calibrated",
    "proto_global_head_ce_kl_guard_035",
    "proto_global_no_repair",
]
CONTROLLER_METHOD = "paired_rc2n_d_relaxed_clean_no_repair_release_gate_policy"

def safe_float(x, default=np.nan):
    try:
        v = float(x)
        return v if np.isfinite(v) else default
    except Exception:
        return default

def read_csv(zf, name):
    try:
        return pd.read_csv(zf.open(name))
    except Exception:
        return pd.DataFrame()

def read_json(zf, name):
    try:
        return json.load(zf.open(name))
    except Exception:
        return {}

def variant_from_method(method):
    return method[len("paired_"):] if str(method).startswith("paired_") else str(method)

def method_from_variant(variant):
    return "paired_" + str(variant)

def first_nonempty(series, default=""):
    for x in series:
        if pd.notna(x) and str(x) not in ["", "nan", "None"]:
            return x
    return default

def bool_any(series):
    s = pd.Series(series).fillna(False).astype(str).str.lower()
    return bool(s.isin(["true", "1", "yes"]).any())

def dataset_from_name(path, manifest):
    if manifest.get("dataset"):
        return str(manifest["dataset"])
    for ds in ["FashionMNIST", "MNIST", "RotatedMNIST", "PermutedMNIST"]:
        if ds in path.name:
            return ds
    return "UNKNOWN"

def feature_only_regime(row):
    ambiguous = []
    clean = []
    warnings = []

    if row.get("hydro_turbulence_max", np.nan) > 0.25:
        ambiguous.append("hydro_turbulence_tail_high")
    elif row.get("hydro_turbulence_max", np.nan) <= 0.12:
        clean.append("hydro_turbulence_low")
    else:
        warnings.append("hydro_turbulence_borderline")

    if row.get("hydro_output_drift_abs_max", np.nan) > 0.20:
        ambiguous.append("hydro_output_drift_tail_high")
    elif row.get("hydro_output_drift_abs_max", np.nan) <= 0.08:
        clean.append("hydro_output_drift_low")
    else:
        warnings.append("hydro_output_drift_borderline")

    if row.get("min_proxy_min_task", np.nan) < 0.86:
        ambiguous.append("min_task_proxy_low")
    elif row.get("min_proxy_min_task", np.nan) >= 0.90:
        clean.append("min_task_proxy_high")
    else:
        warnings.append("min_task_proxy_borderline")

    if row.get("proxy_task_acc_std_mean", np.nan) > 0.055:
        ambiguous.append("task_accuracy_dispersion_high")
    elif row.get("proxy_task_acc_std_mean", np.nan) <= 0.040:
        clean.append("task_accuracy_dispersion_low")
    else:
        warnings.append("task_accuracy_dispersion_borderline")

    if row.get("proxy_acc_range", np.nan) > 0.025:
        ambiguous.append("candidate_proxy_range_high")
    elif row.get("proxy_acc_range", np.nan) <= 0.015:
        clean.append("candidate_proxy_range_low")
    else:
        warnings.append("candidate_proxy_range_borderline")

    if row.get("energy_wrong_context_rate", np.nan) > 0.02:
        ambiguous.append("energy_wrong_context_nonzero")
    elif row.get("energy_success_rate", np.nan) >= 0.90:
        clean.append("energy_success_high")
    else:
        warnings.append("energy_success_borderline")

    if row.get("lsa_cosine_mean", np.nan) < 0.90:
        ambiguous.append("lsa_cosine_low")
    elif row.get("lsa_cosine_mean", np.nan) >= 0.93:
        clean.append("lsa_cosine_high")
    else:
        warnings.append("lsa_cosine_borderline")

    if len(ambiguous) >= 2:
        label = "AMBIGUOUS_CONTEXT"
        conf = min(0.55 + 0.10 * len(ambiguous), 0.95)
    elif len(ambiguous) == 0 and len(clean) >= 4:
        label = "CLEAN_CONTEXT"
        conf = min(0.55 + 0.08 * len(clean), 0.93)
    elif len(ambiguous) == 1 and len(clean) >= 4:
        label = "CLEAN_CONTEXT_WITH_WARNING"
        conf = 0.62
    elif len(ambiguous) == 1 and len(clean) <= 2:
        label = "AMBIGUOUS_CONTEXT_WITH_WARNING"
        conf = 0.62
    else:
        label = "UNKNOWN_OR_MIXED"
        conf = 0.50

    reason = f"ambiguous={ambiguous}; clean={clean}; warnings={warnings}"
    return label, conf, reason

def run(packages, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    selector_rows = []
    feature_rows = []
    specimen_rows = []

    for package in [Path(p) for p in packages]:
        with zipfile.ZipFile(package, "r") as z:
            manifest = read_json(z, "run_manifest_robust.json")
            dataset = dataset_from_name(package, manifest)
            run_id = manifest.get("run_id", package.stem)
            per_seed = read_csv(z, "per_seed_scorecard_robust.csv")
            trace = read_csv(z, "rc2b_policy_selection_trace_robust.csv")
            energy = read_csv(z, "energy_context_probe_agg_robust.csv")
            lsa = read_csv(z, "learning_signal_alignment_panel_e_summary_robust.csv")
            if per_seed.empty or trace.empty:
                continue
            final_task = int(trace["after_task"].max())
            final_trace = trace[trace["after_task"] == final_task].copy()

            for seed, sub in final_trace.groupby("seed"):
                seed = int(seed)
                ps = per_seed[per_seed["seed"] == seed].copy()
                candidates = ps[ps["method"].isin([method_from_variant(v) for v in DEPLOYABLE_VARIANTS])].copy()
                if candidates.empty:
                    continue

                selected_variant = first_nonempty(sub.get("rc2nd_selected_variant", pd.Series(dtype=object)), "")
                best_row = candidates.sort_values("final_avg_acc", ascending=False).iloc[0]
                best_variant = variant_from_method(best_row["method"])
                best_score = safe_float(best_row["final_avg_acc"])
                controller_row = ps[ps["method"] == CONTROLLER_METHOD]
                selected_score = safe_float(controller_row.iloc[0]["final_avg_acc"]) if not controller_row.empty else np.nan

                en = energy[energy["seed"] == seed].iloc[0].to_dict() if not energy.empty and (energy["seed"] == seed).any() else {}
                lsa_s = lsa[lsa["seed"] == seed] if not lsa.empty and "seed" in lsa.columns else pd.DataFrame()

                frow = {
                    "dataset": dataset, "seed": seed, "run_id": run_id, "after_task": final_task,
                    "proxy_acc_range": safe_float(sub["proxy_acc"].max() - sub["proxy_acc"].min()) if "proxy_acc" in sub.columns else np.nan,
                    "proxy_task_acc_std_mean": safe_float(sub["proxy_task_acc_std"].mean()) if "proxy_task_acc_std" in sub.columns else np.nan,
                    "min_proxy_min_task": safe_float(sub["proxy_min_task"].min()) if "proxy_min_task" in sub.columns else np.nan,
                    "hydro_turbulence_max": safe_float(sub["hydro_turbulence_score"].max()) if "hydro_turbulence_score" in sub.columns else np.nan,
                    "hydro_output_drift_abs_max": safe_float(sub["hydro_output_drift_Dy"].abs().max()) if "hydro_output_drift_Dy" in sub.columns else np.nan,
                    "energy_success_rate": safe_float(en.get("success_rate", np.nan)),
                    "energy_wrong_context_rate": safe_float(en.get("wrong_context_rate", np.nan)),
                    "lsa_cosine_mean": safe_float(lsa_s["mean_lsa_cosine"].mean()) if not lsa_s.empty and "mean_lsa_cosine" in lsa_s.columns else np.nan,
                }
                label, conf, reason = feature_only_regime(frow)
                frow.update({"feature_only_regime_label": label, "feature_only_regime_confidence": conf, "feature_only_regime_reason": reason})
                feature_rows.append(frow)

                context_gap_score = safe_float(ps.loc[ps["method"] == "paired_context_gap_selected", "final_avg_acc"].iloc[0]) if (ps["method"] == "paired_context_gap_selected").any() else np.nan
                empirical = {"MNIST": "CLEAN_CONTEXT", "FashionMNIST": "AMBIGUOUS_CONTEXT"}.get(dataset, "UNKNOWN")
                false_lock = empirical.startswith("CLEAN") and best_variant == "proto_global_no_repair" and selected_variant != "proto_global_no_repair"
                false_release = empirical.startswith("AMBIGUOUS") and selected_variant == "proto_global_no_repair" and context_gap_score > selected_score

                selector_rows.append({
                    "dataset": dataset, "seed": seed, "run_id": run_id,
                    "selected_policy_variant": selected_variant,
                    "best_final_policy_variant": best_variant,
                    "selected_final_avg_acc": selected_score,
                    "oracle_best_final_avg_acc": best_score,
                    "selector_regret": best_score - selected_score,
                    "feature_only_regime_label": label,
                    "feature_only_regime_confidence": conf,
                    "empirical_regime_label_weak": empirical,
                    "release_attempted": bool_any(sub.get("rc2nd_release_attempted", pd.Series(dtype=object))),
                    "release_allowed": bool_any(sub.get("rc2nd_release_allowed", pd.Series(dtype=object))),
                    "false_lock": bool(false_lock),
                    "false_release": bool(false_release),
                })

                if (dataset == "MNIST" and seed == 1) or (dataset == "FashionMNIST" and seed == 2):
                    specimen_rows.append(selector_rows[-1] | {
                        "specimen_id": f"{dataset}_seed_{seed}",
                        "diagnosis": "false_lock_specimen" if false_lock else "false_release_specimen",
                    })

    pd.DataFrame(selector_rows).to_csv(out_dir / "selector_regret_audit.csv", index=False)
    pd.DataFrame(feature_rows).to_csv(out_dir / "feature_only_regime_audit.csv", index=False)
    pd.DataFrame(specimen_rows).to_csv(out_dir / "seed_specimen_audit.csv", index=False)
    pd.DataFrame(selector_rows).query("false_lock == True or false_release == True").to_csv(out_dir / "false_lock_false_release_table.csv", index=False)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("packages", nargs="+")
    args = ap.parse_args()
    run(args.packages, args.out_dir)

if __name__ == "__main__":
    main()
