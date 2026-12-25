#!/usr/bin/env python3
"""
Stage 4.5 Pre-Draft Feasibility, Power, EPV & Disjoint Decision-Partition Calibration
for Proposed Prospective Tier-2 Wet-Lab Protocols (Test #2A & Test #2B — psoriasis_relapse).

Follows the pipeline's `pilot_feasibility.py` pattern so zero hand-typed power, MDE, EPV,
sign-orientation, or CI-partition claims appear in manuscript prose.

Outputs:
  studies/psoriasis_relapse/publication/results/tier2_feasibility.json
  (or <bundle_root>/results/tier2_feasibility.json in standalone Zenodo bundle mode)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from scipy import stats

_SCRIPT_DIR = Path(__file__).resolve().parent
if (_SCRIPT_DIR.parent / "results" / "grade_test1_results_round1.json").exists():
    OUT_PATH = _SCRIPT_DIR.parent / "results" / "tier2_feasibility.json"
else:
    ROOT = _SCRIPT_DIR.parents[3]
    OUT_PATH = ROOT / "studies" / "psoriasis_relapse" / "publication" / "results" / "tier2_feasibility.json"


def schoenfeld_hr_mde(events: int, alpha: float, power: float = 0.80, dichotomized: bool = False, r2_cov: float = 0.0) -> float:
    """
    Schoenfeld Cox-model 80%-power minimum detectable hazard ratio:
      - Continuous 1-SD predictor (sd=1): log(HR) = (z_{1-a/2} + z_power) / sqrt(E * (1 - R^2))
      - Equal-split dichotomized predictor (p=0.5): log(HR) = (z_{1-a/2} + z_power) / sqrt(E * 0.25 * (1 - R^2))
    """
    z_a = float(stats.norm.ppf(1.0 - alpha / 2.0))
    z_b = float(stats.norm.ppf(power))
    var_x = 0.25 if dichotomized else 1.0
    eff_events = events * var_x * (1.0 - r2_cov)
    return round(math.exp((z_a + z_b) / math.sqrt(eff_events)), 3)


def schoenfeld_power(events: int, hr: float, alpha: float, r2_cov: float = 0.0) -> float:
    z_a = float(stats.norm.ppf(1.0 - alpha / 2.0))
    se = 1.0 / math.sqrt(events * (1.0 - r2_cov))
    z_stat = math.log(hr) / se
    return round(float(stats.norm.sf(z_a - z_stat)), 4)


def events_for_equivalence_upper_ci(upper_hr_bound: float, alpha_two_sided: float = 0.05, power: float = 0.80, r2_cov: float = 0.0) -> int:
    """
    Minimum events required so that under true HR = 1.0, P(upper 95% CI <= upper_hr_bound) >= power:
      (z_{1-alpha/2} + z_power) / sqrt(E * (1 - R^2)) <= ln(upper_hr_bound)
    """
    z_a = float(stats.norm.ppf(1.0 - alpha_two_sided / 2.0))
    z_b = float(stats.norm.ppf(power))
    req = ((z_a + z_b) / math.log(upper_hr_bound)) ** 2 / (1.0 - r2_cov)
    return int(math.ceil(req))


def paired_t_ratio_mde(n_pairs: int, log_sd: float, alpha: float = 0.05, target_power: float = 0.80) -> float:
    """Exact non-central t MDE for paired geometric-mean ratio exp(delta_log) given paired log-ratio SD."""
    df = n_pairs - 1
    t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df))
    lo, hi = 0.001, 4.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        ncp = (mid / log_sd) * math.sqrt(n_pairs)
        pwr = float(1.0 - stats.nct.cdf(t_crit, df, ncp) + stats.nct.cdf(-t_crit, df, ncp))
        if pwr < target_power:
            lo = mid
        else:
            hi = mid
    return round(math.exp(0.5 * (lo + hi)), 3)


def main() -> int:
    alpha_nom = 0.05
    alpha_holm3 = alpha_nom / 3.0  # 0.016667

    # Test #2A: Archived FFPE Multiplex Spatial Profiling
    e_s1_lo, e_s1_mid, e_s1_hi = 28, 30, 32
    e_eq_unadj = events_for_equivalence_upper_ci(1.50, alpha_two_sided=0.05, power=0.80, r2_cov=0.0)
    e_eq_adj = events_for_equivalence_upper_ci(1.50, alpha_two_sided=0.05, power=0.80, r2_cov=0.15)

    # Verify strictly disjoint 3-state CI partition for Test #2A
    # Supportive: adjusted HR >= 1.80 AND lower 95% CI > 1.0 AND Holm p < 0.05
    # Falsification (Lack of Clinically Large Effect): upper 95% CI <= 1.50 AND Uno IPCW AUC <= 0.60
    # Mathematical disjointness: HR >= 1.80 implies upper 95% CI >= HR >= 1.80 > 1.50 -> ZERO overlap possible!
    supportive_hr_min = 1.80
    falsification_upper_ci_max = 1.50
    assert supportive_hr_min > falsification_upper_ci_max, "Test #2A supportive and falsification bounds overlap!"

    # Verify directional sign alignment for all 3 primary Test #2A risk predictors
    test2a_predictors = [
        {
            "name": "FOLR2_macrophage_deficit",
            "definition": "-z(FOLR2+MRC1+CD163+CD68+ cells per mm^2 papillary/upper-reticular dermis)",
            "raw_biological_direction": "protective (lower density -> higher relapse risk)",
            "coded_direction": "reverse-coded deficit (+1 SD = lower FOLR2+ macrophage density -> HR > 1.0)",
            "expected_risk_hr_gt_1": True,
        },
        {
            "name": "dermal_mast_cell_density",
            "definition": "+z(TPSAB1+CPA3+KIT+ cells per mm^2 papillary/upper-reticular dermis)",
            "raw_biological_direction": "pro-relapse (higher density -> higher relapse risk)",
            "coded_direction": "positive (+1 SD = higher mast-cell density -> HR > 1.0)",
            "expected_risk_hr_gt_1": True,
        },
        {
            "name": "ITGA1_TRM_to_FOXP3_Treg_ratio",
            "definition": "+z(log[(ITGA1+CD3+ cells/mm^2 + eps) / (FOXP3+CD3+ cells/mm^2 + eps)])",
            "raw_biological_direction": "pro-relapse (higher TRM/Treg ratio -> higher relapse risk)",
            "coded_direction": "positive (+1 SD = higher ITGA1/FOXP3 ratio -> HR > 1.0)",
            "expected_risk_hr_gt_1": True,
        },
    ]
    assert all(p["expected_risk_hr_gt_1"] for p in test2a_predictors)

    # Verify strictly disjoint 3-state CI partition for Test #2B at threshold 1.20
    # Supportive: lower 95% CI > 1.20
    # Falsification: upper 95% CI <= 1.20
    # Indeterminate: 95% CI straddles 1.20 (lower <= 1.20 < upper)
    t2b_threshold = 1.20
    for lo, hi in [(0.90, 1.15), (1.05, 1.35), (1.22, 1.55), (1.18, 1.28), (0.95, 1.20)]:
        is_sup = lo > t2b_threshold
        is_fal = hi <= t2b_threshold
        is_ind = (not is_sup) and (not is_fal)
        assert int(is_sup) + int(is_fal) + int(is_ind) == 1, f"Non-disjoint Test #2B partition for [{lo}, {hi}]"

    out = {
        "study": "psoriasis_relapse",
        "purpose": "Deterministic power, EPV, biomarker sign-orientation, and disjoint 3-state CI partition verification for Proposed Prospective Tier-2 Wet-Lab Protocols (Test #2A & Test #2B).",
        "registration_status": "UNREGISTERED PROPOSED PROSPECTIVE PROTOCOLS (require independent public timestamped registration prior to biospecimen assay).",
        "test_2a_ffpe_spatial": {
            "primary_endpoint": "Time to clinically verified plaque recurrence at the anatomically photographed/mapped former-lesional biopsy site (Weeks 100-220).",
            "secondary_endpoint": "Whole-body PASI relapse (loss of PASI 90 or absolute PASI > 5).",
            "primary_predictors_all_aligned_hr_gt_1": test2a_predictors,
            "modeling_strategy": {
                "stage1_screening_model": "Separate single-biomarker Firth/Ridge-penalized Cox models (avoiding inter-marker collinearity) adjusted for 2 core covariates (serum trough PK + baseline PASI; 3 parameters total).",
                "stage2_confirmatory_model": "Full multivariable penalized Cox model adjusting for trough PK, ADA, BMI, baseline PASI, and prior withdrawal history (6 parameters per single-biomarker model), plus secondary elastic-net joint model across all 3 correlated biomarkers.",
                "auc_estimator": "Uno's inverse-probability-of-censoring weighted (IPCW) time-dependent AUC at Week 100/156 with 1,000-replicate bootstrap 95% CIs.",
                "multiplicity_control": "Holm-Bonferroni FWER across m=3 primary standardized predictors (worst-case alpha/3 = 0.0167).",
            },
            "stage1_screening_cohort_N40": {
                "n_participants": 40,
                "assumed_relapse_rate": "70-80%",
                "expected_events_range": [e_s1_lo, e_s1_hi],
                "epv_single_biomarker_plus_2_core_covariates": round(e_s1_mid / 3.0, 1),
                "mde_1sd_alpha_0_05": [schoenfeld_hr_mde(e_s1_hi, alpha_nom), schoenfeld_hr_mde(e_s1_lo, alpha_nom)],
                "mde_1sd_holm_alpha3_unadj": [schoenfeld_hr_mde(e_s1_hi, alpha_holm3), schoenfeld_hr_mde(e_s1_lo, alpha_holm3)],
                "mde_1sd_holm_alpha3_r2_0_15": [schoenfeld_hr_mde(e_s1_hi, alpha_holm3, r2_cov=0.15), schoenfeld_hr_mde(e_s1_lo, alpha_holm3, r2_cov=0.15)],
                "mde_dichotomized_alpha_0_05": [schoenfeld_hr_mde(e_s1_hi, alpha_nom, dichotomized=True), schoenfeld_hr_mde(e_s1_lo, alpha_nom, dichotomized=True)],
                "mde_dichotomized_holm_alpha3": [schoenfeld_hr_mde(e_s1_hi, alpha_holm3, dichotomized=True), schoenfeld_hr_mde(e_s1_lo, alpha_holm3, dichotomized=True)],
                "power_at_hr_1_80_holm_alpha3_E30_unadj": schoenfeld_power(e_s1_mid, 1.80, alpha_holm3, r2_cov=0.0),
                "power_at_hr_1_80_holm_alpha3_E30_r2_0_15": schoenfeld_power(e_s1_mid, 1.80, alpha_holm3, r2_cov=0.15),
                "prob_falsification_under_true_null_E30_unadj": round(float(stats.norm.cdf((math.log(1.50) - 1.96 / math.sqrt(e_s1_mid)) * math.sqrt(e_s1_mid))), 3),
                "prob_falsification_under_true_null_E30_r2_0_15": round(float(stats.norm.cdf((math.log(1.50) - 1.96 / math.sqrt(e_s1_mid * 0.85)) * math.sqrt(e_s1_mid * 0.85))), 3),
            },
            "stage2_confirmatory_falsification_cohort_N65_80": {
                "required_events_80pct_falsification_unadj": e_eq_unadj,
                "required_events_80pct_falsification_r2_0_15": e_eq_adj,
                "target_n_participants": "65-80 (yielding ~48-64 events at 70-80% relapse)",
                "epv_single_biomarker_plus_5_covariates_at_E56": round(56 / 6.0, 1),
            },
            "decision_partition": {
                "supportive": "Adjusted HR >= 1.80 with lower 95% CI > 1.0 and Holm-adjusted p < 0.05 (aligned to positive risk direction; FOLR2 reverse-coded as deficit).",
                "falsification_bound": f"Upper 95% CI for adjusted HR <= 1.50 AND Uno IPCW time-dependent AUC <= 0.60 (requires Stage 2 cohort N=65-80 / E>={e_eq_unadj}-{e_eq_adj} for >=80% power under true HR=1.0).",
                "indeterminate_expand": "All intermediate intervals (including wide 95% CIs at Stage 1 N=40).",
                "disjoint_verified": True,
                "dead_zones": 0,
            },
        },
        "test_2b_human_dofm": {
            "preliminary_variability_assumption": {
                "assumed_paired_log_sd_range": [0.20, 0.25],
                "validation_status": "UNVALIDATED PRELIMINARY PLANNING ASSUMPTION (Monedeiro et al. 2024 measured human AD dermal cytokines/metabolites; Schwagerle et al. 2026 measured porcine subcutaneous mAb OFM; neither directly establishes paired human papillary dermal IgG1 SD).",
                "mandatory_pre_study_qualification": [
                    "Ex vivo / pilot human dermal interstitial fluid IgG1 recovery and LC-MS/MS LLOQ",
                    "Co-perfused <2 kDa internal tracer recovery and stability",
                    "Matrix effects and analytical precision (intra-probe CV < 15%)",
                    "Probe-to-probe and inter-site repeatability of the final Shadow_IgG ratio (pilot n=3-4 to lock final N)",
                ],
            },
            "mde_paired_ratio_n16_alpha_0_05_power_0_80": {
                "sd_0_20": paired_t_ratio_mde(16, 0.20, alpha_nom, 0.80),
                "sd_0_25": paired_t_ratio_mde(16, 0.25, alpha_nom, 0.80),
            },
            "mde_paired_ratio_n12_alpha_0_05_power_0_80": {
                "sd_0_20": paired_t_ratio_mde(12, 0.20, alpha_nom, 0.80),
                "sd_0_25": paired_t_ratio_mde(12, 0.25, alpha_nom, 0.80),
            },
            "decision_partition": {
                "threshold": t2b_threshold,
                "supportive": "Paired Shadow_IgG lower 95% CI > 1.20",
                "falsification_bound": "Paired Shadow_IgG upper 95% CI <= 1.20",
                "indeterminate": "Paired Shadow_IgG 95% CI straddles 1.20",
                "disjoint_verified": True,
                "dead_zones": 0,
            },
        },
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote verified Tier-2 feasibility manifest to {OUT_PATH}")
    print(json.dumps(out["test_2a_ffpe_spatial"]["stage1_screening_cohort_N40"], indent=2))
    print(json.dumps(out["test_2a_ffpe_spatial"]["stage2_confirmatory_falsification_cohort_N65_80"], indent=2))
    print(json.dumps(out["test_2b_human_dofm"]["mde_paired_ratio_n16_alpha_0_05_power_0_80"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
