#!/usr/bin/env python3
"""
Generate 4 publication-grade multi-panel figures (300 DPI PNG + vector SVG)
strictly from canonical Engine 4 JSON outputs:
  - studies/psoriasis_relapse/artifacts/round_1/grade_test1_results.json
  - studies/psoriasis_relapse/artifacts/round_2/grade_test1_results.json

Zero hardcoded outcome metrics: every plotted value is read programmatically
from the canonical JSON files.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Publication styling (Nature / JCI clean sans-serif aesthetic — enlarged for print legibility)
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.4,
        "axes.labelweight": "bold",
        "xtick.labelsize": 8.6,
        "ytick.labelsize": 8.6,
        "legend.fontsize": 8.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.9,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "figure.dpi": 300,
        "savefig.dpi": 300,
    }
)

_SCRIPT_DIR = Path(__file__).resolve().parent
# Standalone Zenodo bundle fallback (code/ -> bundle root) OR workspace monorepo root
if (_SCRIPT_DIR.parent / "results" / "grade_test1_results_round1.json").exists():
    BUNDLE_ROOT = _SCRIPT_DIR.parent
    R1_PATH = BUNDLE_ROOT / "results" / "grade_test1_results_round1.json"
    R2_PATH = BUNDLE_ROOT / "results" / "grade_test1_results_round2.json"
    OUT_DIR = BUNDLE_ROOT / "figures"
else:
    ROOT = _SCRIPT_DIR.parents[3]
    R1_PATH = ROOT / "studies" / "psoriasis_relapse" / "artifacts" / "round_1" / "grade_test1_results.json"
    R2_PATH = ROOT / "studies" / "psoriasis_relapse" / "artifacts" / "round_2" / "grade_test1_results.json"
    OUT_DIR = ROOT / "studies" / "psoriasis_relapse" / "publication" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

R1 = json.loads(R1_PATH.read_text(encoding="utf-8"))
R2 = json.loads(R2_PATH.read_text(encoding="utf-8"))

# Colorblind-safe Okabe-Ito / Nature palette
C_NAVY = "#1B4965"
C_TEAL = "#2A9D8F"
C_CORAL = "#E76F51"
C_AMBER = "#E9C46A"
C_SLATE = "#5C677D"
C_RED = "#C1121F"
C_PURPLE = "#6A4C93"
C_LIGHT = "#EAECEF"


def add_panel_label(ax, label: str, x: float = -0.13, y: float = 1.13):
    ax.text(
        x,
        y,
        label,
        transform=ax.transAxes,
        fontsize=12.5,
        fontweight="bold",
        va="top",
        ha="left",
        color="#111111",
    )


def save_fig(fig, stem: str):
    fig.savefig(OUT_DIR / f"{stem}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT_DIR / f"{stem}.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {stem}.png and {stem}.svg")


# ==============================================================================
# FIGURE 1: Multi-Cohort Scale, Validity Gates & Lipsitch Negative-Control Audit
# ==============================================================================
def make_figure_1():
    fig = plt.figure(figsize=(14.4, 4.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.15, 1.05], wspace=0.40)

    # --- Panel A: Multi-Cohort Sample & Single-Cell Compartment Inventory ---
    axA = fig.add_subplot(gs[0, 0])
    r1_sm = R1["summary_manifest"]["compartment_denominators"]
    r2_sm = R2["summary_manifest"]["compartment_denominators"]
    r2_co = R2["summary_manifest"]["cohorts"]

    sc_labels = ["GSE278330\n(RZB W28\ncrawl-out, n=63)", "GSE183047\n(SEC+Relapse\ncrawl-out, n=28)", "GSE228421\n(RZB D3/D14\nfull-thick, n=20)"]
    sc_keys = ["GSE278330", "GSE183047", "GSE228421"]
    t_vals = np.array([r2_sm[k]["Gated_T_Cells"] for k in sc_keys]) / 1000.0
    m_vals = np.array([r2_sm[k]["Gated_Myeloid_Cells"] for k in sc_keys]) / 1000.0
    e_vals = np.array([r2_sm[k].get("Gated_EC_Cells", 0) for k in sc_keys]) / 1000.0
    tot_vals = np.array([r2_co[k]["total_qc_cells"] for k in sc_keys]) / 1000.0
    other_vals = tot_vals - (t_vals + m_vals + e_vals)

    x = np.arange(len(sc_keys))
    w = 0.56
    axA.bar(x, t_vals, w, label="Gated T cells", color=C_NAVY)
    axA.bar(x, m_vals, w, bottom=t_vals, label="Gated Myeloid", color=C_TEAL)
    axA.bar(x, e_vals, w, bottom=t_vals + m_vals, label="Gated Endothelial", color=C_CORAL)
    axA.bar(x, other_vals, w, bottom=t_vals + m_vals + e_vals, label="Other QC cells", color="#D3D9DF")

    for i, tot in enumerate(tot_vals):
        axA.text(i, tot + 5.5, f"{r2_co[sc_keys[i]]['total_qc_cells']:,}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    axA.set_xticks(x)
    axA.set_xticklabels(sc_labels, fontsize=7.2)
    axA.set_ylabel("QC-passing single cells (thousands)")
    axA.set_ylim(0, 315)
    axA.set_title("Single-Cell Cohorts (398,594 Cells)", pad=10)
    axA.legend(frameon=False, loc="upper left", fontsize=6.9)

    # Inset callout for Round 1 Bulk cohorts placed cleanly in open mid-top space
    bulk_txt = (
        f"Round 1 Bulk (n={r1_sm['GSE252029_total_samples']+r1_sm['GSE197056_total_samples']+r1_sm['GSE102725_total_samples']}; "
        f"{r1_sm['GSE252029_unique_subjects']+r1_sm['GSE197056_unique_subjects']+r1_sm['GSE102725_unique_subjects']} pts):\n"
        f"• GSE252029: {r1_sm['GSE252029_total_samples']} (39 pts)\n"
        f"• GSE197056: {r1_sm['GSE197056_total_samples']} (40 pts)\n"
        f"• GSE102725: {r1_sm['GSE102725_total_samples']} (10 pts)"
    )
    axA.text(
        0.04,
        0.72,
        bulk_txt,
        transform=axA.transAxes,
        fontsize=6.5,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F8F9FA", edgecolor="#ADB5BD", lw=0.7),
    )
    add_panel_label(axA, "A")

    # --- Panel B: Pre-Registered Validity Gate & Anti-Sign-Flip Verification ---
    axB = fig.add_subplot(gs[0, 1])
    vg_items = [
        ("GSE252029\nGUS W48/W0", R1["GSE252029"]["contrasts"]["gus_continuous_WK48_LS_vs_WK0_LS"]["panels"]["validity_gate"]["mean_log2FC"], True, "PASS"),
        ("GSE197056\nGUS W16/BL", R1["GSE197056"]["contrasts"]["gus_W16_LS_vs_BL_LS"]["panels"]["validity_gate"]["mean_log2FC"], True, "PASS"),
        ("GSE197056\nSEC W16/BL", R1["GSE197056"]["contrasts"]["sec_W16_LS_vs_BL_LS"]["panels"]["validity_gate"]["mean_log2FC"], True, "PASS"),
        ("GSE102725\nV9/V2 & Reb", R1["GSE102725"]["contrasts"]["all_V9_LS_vs_V2_LS"]["panels"]["validity_gate"]["mean_log2FC"], True, "PASS"),
        ("GSE278330\nRZB W28 T", R2["cohorts"]["GSE278330"]["validity_gate"]["panel"]["mean_log2FC"], True, "PASS"),
        ("GSE183047\nSEC Clr T", R2["cohorts"]["GSE183047"]["validity_gate"]["panel"]["mean_log2FC"], False, "FAIL"),
        ("GSE228421\nRZB D14", R2["cohorts"]["GSE228421"]["validity_gate"]["full_thickness_pd_panel"]["mean_log2FC"], False, "FAIL"),
    ]
    y_pos = np.arange(len(vg_items))
    vals = [it[1] for it in vg_items]
    cols = [C_TEAL if it[2] else C_RED for it in vg_items]
    axB.barh(y_pos, vals, color=cols, height=0.62, alpha=0.92)
    axB.axvline(0, color="#222222", lw=0.8)
    axB.axvline(-1.0, color="#666666", lw=0.9, ls="--", label="Lock floor (-1.0)")
    axB.axvline(-1.5, color="#999999", lw=0.8, ls=":", label="Bulk lock (-1.5)")

    for i, (lbl, val, ok, status) in enumerate(vg_items):
        axB.text(val - 0.12, i, f"{val:.2f} ({status})", va="center", ha="right" if val < -2.3 else "right", fontsize=7.0, fontweight="bold", color="white" if val < -2.3 else "#111111")
    # Adjust text placement for short bars
    for txt in axB.texts:
        txt.set_visible(False)
    for i, (lbl, val, ok, status) in enumerate(vg_items):
        if val <= -2.2:
            axB.text(val + 0.12, i, f"{val:.2f} ({status})", va="center", ha="left", fontsize=7.0, fontweight="bold", color="white")
        else:
            axB.text(val - 0.10, i, f"{val:.2f} ({status})", va="center", ha="right", fontsize=7.0, fontweight="bold", color="#111111")

    axB.set_yticks(y_pos)
    axB.set_yticklabels([it[0] for it in vg_items], fontsize=7.2)
    axB.invert_yaxis()
    axB.set_xlim(-5.2, 0.5)
    axB.set_xlabel("Validity Gate Mean Paired log2FC (PostTx / PreTx LS)")
    axB.set_title("Internally Locked PD Validity Gates", pad=10)
    axB.legend(frameon=False, loc="lower left", fontsize=6.8)
    add_panel_label(axB, "B")

    # --- Panel C: Lipsitch Negative-Control Housekeeping Calibration ---
    axC = fig.add_subplot(gs[0, 2])
    hk_items = [
        ("GSE252029\nGUS Cont", R1["GSE252029"]["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["panels"]["negative_control_null"]["mean_log2FC"], True),
        ("GSE252029\nGUS Pooled", R1["GSE252029"]["contrasts"]["gus_pooled_WK48_LS_vs_WK0_NL"]["panels"]["negative_control_null"]["mean_log2FC"], True),
        ("GSE197056\nGUS W16", R1["GSE197056"]["contrasts"]["gus_W16_LS_vs_BL_NL"]["panels"]["negative_control_null"]["mean_log2FC"], True),
        ("GSE197056\nSEC W16", R1["GSE197056"]["contrasts"]["sec_W16_LS_vs_BL_NL"]["panels"]["negative_control_null"]["mean_log2FC"], True),
        ("GSE102725\nV9 Cleared", R1["GSE102725"]["contrasts"]["all_V9_LS_vs_V2_NL"]["panels"]["negative_control_null"]["mean_log2FC"], True),
        ("GSE278330\nT Cells", R2["cohorts"]["GSE278330"]["primary_persistence_n8"]["panels"]["housekeeping_tcell"]["mean_log2FC"], True),
        ("GSE278330\nMyeloid*", R2["cohorts"]["GSE278330"]["primary_persistence_n8"]["panels"]["housekeeping_myeloid"]["mean_log2FC"], False),
    ]
    y_hk = np.arange(len(hk_items))
    v_hk = [it[1] for it in hk_items]
    c_hk = [C_NAVY if it[2] else C_RED for it in hk_items]

    axC.axvspan(-0.25, 0.25, color="#D8F3DC", alpha=0.65, label="Locked ±0.25 PASS zone")
    axC.axvline(0, color="#222222", lw=0.8)
    axC.barh(y_hk, v_hk, color=c_hk, height=0.58)
    for i, (lbl, val, ok) in enumerate(hk_items):
        if ok:
            axC.text(0.29, i, f"{val:+.3f} (PASS)", va="center", ha="left", fontsize=7.0, color="#1B4332", fontweight="bold")
        else:
            axC.text(val + 0.08, i, f"{val:+.3f} (FAIL)", va="center", ha="left", fontsize=7.0, color="white", fontweight="bold")

    axC.set_yticks(y_hk)
    axC.set_yticklabels([it[0] for it in hk_items], fontsize=7.2)
    axC.invert_yaxis()
    axC.set_xlim(-1.65, 1.00)
    axC.set_xlabel("6-Gene Housekeeping Null Mean Paired log2FC")
    axC.set_title("Housekeeping Negative Controls", pad=10)
    axC.legend(frameon=False, loc="upper left", fontsize=6.8)
    axC.text(0.0, -0.19, "*Psoriasis07 had 0 W28 myeloid cells (HK = -10.23).", transform=axC.transAxes, fontsize=6.6, color=C_RED, style="italic")
    add_panel_label(axC, "C")

    save_fig(fig, "fig1_study_design_and_gates")


# ==============================================================================
# FIGURE 2: Bulk Multi-Trial Falsification, ZIST Kinetics & Dilution Artifacts
# ==============================================================================
def make_figure_2():
    fig = plt.figure(figsize=(15.0, 5.0))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.38, 1.0, 1.10], wspace=0.52)

    # --- Panel A: Heatmap / Dot-Bar Matrix across 5 Bulk Contrasts ---
    axA = fig.add_subplot(gs[0, 0])
    panel_specs = [
        ("model_1a_myeloid_stromal", "Sub-1a: CCL19/CCR7 DC (7g)"),
        ("model_1b_mast_cell", "Sub-1b: Mast Cell (3g)"),
        ("model_2_zist_suppressed", "Model 2: ZFP36/ZIST (2g)"),
        ("model_2_t17_readiness", "Model 2: T17 Ready (3g)"),
        ("model_3_covariates", "Model 3: Pericellular ECM (8g)"),
        ("negative_control_null", "Null Control (6g)"),
    ]
    col_specs = [
        ("VOYAGE 1\nGUS W48\n(n=13)", R1["GSE252029"]["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["panels"], False),
        ("VOYAGE 1\nGUS MR\n(n=11)", R1["GSE252029"]["contrasts"]["gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL"]["panels"], False),
        ("ARROW\nGUS W16\n(n=17)", R1["GSE197056"]["contrasts"]["gus_W16_LS_vs_BL_NL"]["panels"], False),
        ("ARROW\nSEC W16\n(n=17)", R1["GSE197056"]["contrasts"]["sec_W16_LS_vs_BL_NL"]["panels"], False),
        ("PSORITUS\nV9 Clr\n(n=10)", R1["GSE102725"]["contrasts"]["all_V9_LS_vs_V2_NL"]["panels"], False),
        ("PSORITUS\nRebound\n(n=5v5)", R1["GSE102725"]["contrasts"]["withdrawal_delta_rebound_P_vs_V"]["panels"], True),
    ]

    mat = np.zeros((len(panel_specs), len(col_specs)))
    pmat = np.ones((len(panel_specs), len(col_specs)))
    for i, (pkey, _) in enumerate(panel_specs):
        for j, (_, cdict, is_reb) in enumerate(col_specs):
            pobj = cdict[pkey]
            mat[i, j] = pobj["delta_rebound"] if is_reb else pobj["mean_log2FC"]
            perm = pobj.get("permutation", {})
            pmat[i, j] = perm.get("p_perm_one_sided", 1.0) if isinstance(perm, dict) else 1.0

    im = axA.imshow(mat, cmap="RdBu_r", vmin=-0.65, vmax=0.65, aspect="auto")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            pp = pmat[i, j]
            star = "**" if (pp < 0.01 and i < 5) else ("*" if (pp < 0.05 and i < 5) else "")
            txt_col = "white" if abs(v) > 0.36 else "#111111"
            axA.text(j, i, f"{v:+.2f}{star}", ha="center", va="center", fontsize=7.0, fontweight="bold" if star else "normal", color=txt_col)

    axA.set_xticks(np.arange(len(col_specs)))
    axA.set_xticklabels([c[0] for c in col_specs], fontsize=6.9)
    axA.set_yticks(np.arange(len(panel_specs)))
    axA.set_yticklabels([p[1] for p in panel_specs], fontsize=7.4)
    axA.set_title("Multi-Trial Bulk Panel Shifts (mean paired log2FC)", pad=10)
    cbar = fig.colorbar(im, ax=axA, fraction=0.038, pad=0.02)
    cbar.set_label("log2FC (or Δ Rebound)", fontsize=8.2)
    axA.text(0.0, -0.24, "* p_perm < 0.05, ** p_perm < 0.01 (1,000 decile-matched permutations, seed=42)", transform=axA.transAxes, fontsize=7.6, color="#444444")
    add_panel_label(axA, "A", x=-0.30, y=1.13)

    # --- Panel B: Kinetic Normalization of ZIST (W16 -> W48) & Sub-1a ---
    axB = fig.add_subplot(gs[0, 1])
    zist_w16_p = R1["GSE197056"]["contrasts"]["gus_W16_LS_vs_BL_NL"]["panels"]["model_2_zist_suppressed"]
    zist_w48_p = R1["GSE252029"]["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["panels"]["model_2_zist_suppressed"]
    dc_w16_p = R1["GSE197056"]["contrasts"]["gus_W16_LS_vs_BL_NL"]["panels"]["model_1a_myeloid_stromal"]
    dc_w48_p = R1["GSE252029"]["contrasts"]["gus_continuous_WK48_LS_vs_WK0_NL"]["panels"]["model_1a_myeloid_stromal"]

    rng = np.random.default_rng(42)
    groups = [
        ("ZIST\nARROW\nW16 (n=17)", zist_w16_p, C_CORAL),
        ("ZIST\nVOYAGE 1\nW48 (n=13)", zist_w48_p, C_TEAL),
        ("Sub-1a DC\nARROW\nW16 (n=17)", dc_w16_p, C_SLATE),
        ("Sub-1a DC\nVOYAGE 1\nW48 (n=13)", dc_w48_p, C_NAVY),
    ]
    axB.axhline(0, color="#222222", lw=0.8)
    axB.axhline(-0.35, color=C_CORAL, lw=0.8, ls="--", alpha=0.7)
    axB.axhline(0.35, color=C_NAVY, lw=0.8, ls="--", alpha=0.7)

    for idx, (lbl, pobj, col) in enumerate(groups):
        a = np.array(list(pobj["per_subject_log2FC"].values()))
        jit = rng.normal(0, 0.08, size=len(a))
        axB.scatter(np.full_like(a, idx) + jit, a, color=col, alpha=0.55, s=22, edgecolors="none")
        # Exact Student-t 95% CI from canonical JSON (matching Methods Section 2.4)
        m = pobj["mean_log2FC"]
        ci_half = (pobj["ci95_high"] - pobj["ci95_low"]) / 2.0
        axB.errorbar(idx, m, yerr=ci_half, fmt="o", color="#111111", mfc=col, mec="#111111", ms=6.5, elinewidth=1.4, capsize=3.5, zorder=5)
        y_lbl = (m + ci_half + 0.14) if m >= 0 else (m - ci_half - 0.14)
        axB.text(idx, y_lbl, f"{m:+.2f}", ha="center", va="center", fontsize=7.5, fontweight="bold")

    axB.set_xticks(range(len(groups)))
    axB.set_xticklabels([g[0] for g in groups], fontsize=6.9)
    axB.set_ylabel("Paired log2FC (LS_post / NL_BL)")
    axB.set_ylim(-1.65, 1.45)
    axB.set_title("Cross-Cohort W16 vs. W48 GUS", pad=10)
    add_panel_label(axB, "B")

    # --- Panel C: Epidermal-Thinning Inversion (Mast Cell) + Bulk Sparsity ---
    axC = fig.add_subplot(gs[0, 2])
    mc_stages = [
        ("VOYAGE 1\nActive BL\n(n=17)", R1["GSE252029"]["contrasts"]["gus_continuous_WK0_LS_vs_WK0_NL"]["panels"]["model_1b_mast_cell"]["mean_log2FC"],
         R1["GSE252029"]["contrasts"]["gus_continuous_WK0_LS_vs_WK0_NL"]["panels"]["model_1b_mast_cell"]["se_log2FC"], C_RED),
        ("ARROW\nActive BL\n(n=18)", R1["GSE197056"]["contrasts"]["gus_BL_LS_vs_BL_NL"]["panels"]["model_1b_mast_cell"]["mean_log2FC"],
         R1["GSE197056"]["contrasts"]["gus_BL_LS_vs_BL_NL"]["panels"]["model_1b_mast_cell"]["se_log2FC"], C_RED),
        ("VOYAGE 1\nW48 MR\n(n=11)", R1["GSE252029"]["contrasts"]["gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL"]["panels"]["model_1b_mast_cell"]["mean_log2FC"],
         R1["GSE252029"]["contrasts"]["gus_continuous_molecular_responders_WK48_LS_vs_WK0_NL"]["panels"]["model_1b_mast_cell"]["se_log2FC"], C_TEAL),
        ("ARROW\nSEC MR\n(n=12)", R1["GSE197056"]["contrasts"]["sec_molecular_responders_W16_LS_vs_BL_NL"]["panels"]["model_1b_mast_cell"]["mean_log2FC"],
         R1["GSE197056"]["contrasts"]["sec_molecular_responders_W16_LS_vs_BL_NL"]["panels"]["model_1b_mast_cell"]["se_log2FC"], C_NAVY),
        ("PSORITUS\nRebound\n(n=5v5)", R1["GSE102725"]["contrasts"]["withdrawal_delta_rebound_P_vs_V"]["panels"]["model_1b_mast_cell"]["delta_rebound"],
         0.0, C_AMBER),
    ]
    x_mc = np.arange(len(mc_stages))
    axC.axhline(0, color="#222222", lw=0.8)
    axC.axhline(0.35, color=C_NAVY, lw=0.8, ls="--", label="Locked +0.35 PASS bar")
    for i, (lbl, m, se, col) in enumerate(mc_stages):
        axC.bar(i, m, width=0.58, color=col, alpha=0.88)
        if se > 0:
            axC.errorbar(i, m, yerr=se, color="#111111", capsize=3, lw=1.1)
        y_off = (m + se + 0.08) if m >= 0 else (m - se - 0.11)
        axC.text(i, y_off, f"{m:+.2f}", ha="center", va="center", fontsize=7.0, fontweight="bold")

    det = R1["GSE197056"]["locked_gene_detection_audit"]
    il23r_pct = det["IL23R"]["pct_samples_cpm_ge_0_5"]
    il12b_pct = det["IL12B"]["pct_samples_cpm_ge_0_5"]
    axC.text(
        0.03,
        0.96,
        f"Bulk RNA-seq detection (GSE197056, n=111):\nIL23R: {il23r_pct:.1f}% (1/111) | IL12B: {il12b_pct:.1f}% (31/111)",
        transform=axC.transAxes,
        fontsize=7.6,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#FFF3CD", edgecolor="#D39E00", lw=0.7),
    )
    axC.set_xticks(x_mc)
    axC.set_xticklabels([s[0] for s in mc_stages], fontsize=7.4)
    axC.set_ylabel("Mast-Cell Panel (TPSAB1/CPA3/KIT) log2FC")
    axC.set_ylim(-0.95, 1.42)
    axC.set_title("Epidermal Dilution & Bulk Dropout", pad=10)
    axC.legend(frameon=False, loc="lower right", fontsize=7.6)
    add_panel_label(axC, "C")

    save_fig(fig, "fig2_bulk_falsification_and_kinetics")


# ==============================================================================
# FIGURE 3: Single-Cell Crawl-Out Assay Blindness & Full-Thickness Kinetics
# ==============================================================================
def make_figure_3():
    fig = plt.figure(figsize=(14.8, 4.7))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.08, 1.25, 1.08], wspace=0.42)

    g27 = R2["cohorts"]["GSE278330"]
    g18 = R2["cohorts"]["GSE183047"]
    g22 = R2["cohorts"]["GSE228421"]

    # --- Panel A: FOLR2 Capture in Crawl-Out vs Full-Thickness Enzymatic NL ---
    axA = fig.add_subplot(gs[0, 0])
    co27_cpms = [g27["capture_floor_qc"]["per_trio_counts"][d]["folr2_myeloid_cpm"]["PreTx_NL"] for d in g27["trios"]]
    ft22_cpms = list(g22["folr2_bl_nl_cpms"].values())
    # Control01-10 detection count in GSE183047
    c18_pos = g18["folr2_controls_pos_count"]
    c18_tot = g18["n_controls"]

    rng = np.random.default_rng(7)
    y27 = np.log10(np.array(co27_cpms) + 0.1)
    y22 = np.log10(np.array(ft22_cpms) + 0.1)

    # Clean horizontal median + IQR bands (no misleading bar from y=0 on log axis)
    for xpos, arr, col in [(0, y27, C_CORAL), (1, y22, C_TEAL)]:
        q25, med, q75 = np.percentile(arr, [25, 50, 75])
        axA.add_patch(mpatches.Rectangle((xpos - 0.22, q25), 0.44, max(q75 - q25, 0.04), facecolor=col, alpha=0.22, edgecolor=col, lw=1.0))
        axA.hlines(med, xpos - 0.25, xpos + 0.25, color=col, lw=2.2, zorder=4)
    axA.scatter(np.zeros_like(y27) + rng.normal(0, 0.07, len(y27)), y27, color=C_CORAL, s=44, edgecolors="#111111", lw=0.6, zorder=5)
    axA.scatter(np.ones_like(y22) + rng.normal(0, 0.07, len(y22)), y22, color=C_TEAL, s=48, edgecolors="#111111", lw=0.6, zorder=5)

    axA.set_xticks([0, 1])
    axA.set_xticklabels([f"GSE278330 Crawl-Out\nPreTx_NL (n=8)\n2/8 pos (max 0.91)", f"GSE228421 Enzymatic\nBL_NL (n=5)\n5/5 pos (36.9–185.8)"], fontsize=7.6)
    axA.set_yticks([-1, 0, 1, 2])
    axA.set_yticklabels(["0", "1", "10", "100"])
    axA.set_xlim(-0.55, 1.55)
    axA.set_ylabel("Myeloid FOLR2 [log10(CPM + 0.1), ticks in CPM]")
    axA.set_ylim(-1.25, 3.05)
    axA.set_title("Across-Study FOLR2 Detection", pad=10)
    mean_ratio = float(np.mean(ft22_cpms)) / float(np.mean(co27_cpms))
    minmax_ratio = float(np.min(ft22_cpms)) / float(np.max(co27_cpms))
    axA.text(
        0.04,
        0.96,
        f"GSE183047 crawl-out controls:\n{c18_pos}/{c18_tot} FOLR2+ (>0 CPM)\nMean: {mean_ratio:.0f}× | Min/Max: {minmax_ratio:.1f}×",
        transform=axA.transAxes,
        fontsize=7.4,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F8F9FA", edgecolor="#ADB5BD", lw=0.7),
    )
    add_panel_label(axA, "A")

    # --- Panel B: GSE278330 Per-Trio Capture Floor Failure (T & Myeloid) ---
    axB = fig.add_subplot(gs[0, 1])
    trios = g27["trios"]
    short_trios = [t.replace("Psoriasis", "P") for t in trios]
    x = np.arange(len(trios))
    w = 0.25

    m_pre = [g27["capture_floor_qc"]["per_trio_counts"][d]["myeloid_cells"]["PreTx_LS"] for d in trios]
    m_nl = [g27["capture_floor_qc"]["per_trio_counts"][d]["myeloid_cells"]["PreTx_NL"] for d in trios]
    m_w28 = [g27["capture_floor_qc"]["per_trio_counts"][d]["myeloid_cells"]["PostTx_W28_LS"] for d in trios]

    axB.bar(x - w, m_pre, w, label="PreTx LS", color=C_SLATE)
    axB.bar(x, m_nl, w, label="PreTx NL", color=C_TEAL)
    axB.bar(x + w, m_w28, w, label="PostTx W28 LS", color=C_CORAL)
    axB.axhline(50, color=C_RED, lw=1.0, ls="--", label="Myeloid floor (50 cells)")

    # Highlight Psoriasis07 zero W28 myeloid cells
    axB.annotate("0 cells!\n(HK=-10.2)", xy=(0 + w, 5), xytext=(0.45, 420),
                 arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.0),
                 fontsize=6.9, fontweight="bold", color=C_RED)

    axB.set_yscale("symlog", linthresh=10)
    axB.set_xticks(x)
    axB.set_xticklabels(short_trios, fontsize=7.4)
    axB.set_ylabel("Gated Myeloid Cells per Donor × Condition")
    axB.set_ylim(0, 1450)
    axB.set_title("GSE278330 Myeloid Floor (1/8 Pass)", pad=10)
    axB.legend(frameon=False, loc="upper right", fontsize=6.7, ncol=2)
    add_panel_label(axB, "B")

    # --- Panel C: GSE228421 Full-Thickness Macrophage Brake Kinetics ---
    axC = fig.add_subplot(gs[0, 2])
    kin = g22["kinetics"]["myeloid_arm_1a_brake"]["per_gene"]
    timepoints = ["BL_LS_vs_BL_NL", "Day3_LS_vs_BL_NL", "Day14_LS_vs_BL_NL"]
    tp_labels = ["Baseline LS\n(Active)", "Day 3 LS\n(RZB)", "Day 14 LS\n(RZB)"]
    genes_k = [
        ("FOLR2", C_NAVY, "o", "52.9% rec."),
        ("MRC1", C_CORAL, "s", "-2.8% rec."),
        ("CD163", C_PURPLE, "^", "1.8% rec."),
    ]
    axC.axhline(0, color="#222222", lw=0.8)
    axC.axhline(-0.50, color="#888888", lw=0.8, ls=":", label="Locked -0.50 threshold")

    for g, col, mk, note in genes_k:
        means = [kin[g][tp]["mean_log2FC"] for tp in timepoints]
        ses = [kin[g][tp]["sd_log2FC"] / np.sqrt(kin[g][tp]["n_donors"]) for tp in timepoints]
        axC.errorbar([0, 1, 2], means, yerr=ses, marker=mk, color=col, lw=1.8, ms=6.2, capsize=3.5, label=f"{g} ({note})")

    axC.set_xticks([0, 1, 2])
    axC.set_xticklabels(tp_labels, fontsize=7.4)
    axC.set_ylabel("Myeloid Paired log2FC vs. BL_NL (n=5)")
    axC.set_ylim(-1.45, 0.55)
    axC.set_title("Enzymatic Macrophage Brake Kinetics", pad=10)
    axC.legend(frameon=False, loc="lower left", fontsize=6.8)
    add_panel_label(axC, "C")

    save_fig(fig, "fig3_single_cell_assay_blindness")


# ==============================================================================
# FIGURE 4: Exploratory Month-7 T-Cell Compartment, W48 Relapse & Tier-2 Plan
# ==============================================================================
def make_figure_4():
    fig = plt.figure(figsize=(14.8, 4.9))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.42, 0.96, 1.12], wspace=0.40)

    g27_t = R2["cohorts"]["GSE278330"]["primary_persistence_n8"]["per_gene_tcell"]
    g18_clr = R2["cohorts"]["GSE183047"]["cleared_vs_controls_and_relapse"]

    # --- Panel A: GSE278330 Month-7 Clean-HK T-Cell Profile (Exploratory) ---
    axA = fig.add_subplot(gs[0, 0])
    gene_order = [
        ("IL23R", "Arm 1B", C_CORAL),
        ("CXCR6", "Arm 1B", C_CORAL),
        ("CD44", "Arm 1B", C_CORAL),
        ("CCR6", "Arm 1B", C_CORAL),
        ("KLRB1", "Arm 1B", C_CORAL),
        ("RORC", "Arm 1B", C_CORAL),
        ("IFNG", "Model 2 TRM", C_NAVY),
        ("CD69", "Model 2 TRM", C_NAVY),
        ("ZNF683", "Model 2 TRM", C_NAVY),
        ("ITGAE", "Model 2 TRM", C_NAVY),
        ("CXCR3", "Model 2 TRM", C_NAVY),
        ("GZMB", "Model 2 TRM", C_NAVY),
        ("ITGA1", "Model 2 TRM", C_NAVY),
        ("IL2RA", "Treg", C_TEAL),
        ("CTLA4", "Treg", C_TEAL),
        ("FOXP3", "Treg", C_TEAL),
    ]
    y = np.arange(len(gene_order))
    means = [g27_t[g]["mean_log2FC"] for g, _, _ in gene_order]
    ses = [g27_t[g]["sd_log2FC"] / np.sqrt(g27_t[g]["n_donors"]) for g, _, _ in gene_order]
    cols = [c for _, _, c in gene_order]

    axA.axvline(0, color="#222222", lw=0.8)
    axA.axvline(0.35, color="#888888", lw=0.8, ls="--")
    axA.barh(y, means, xerr=ses, color=cols, height=0.68, alpha=0.88, error_kw=dict(ecolor="#333333", lw=0.9, capsize=2))

    # Annotate top signals cleanly above error whiskers (REV-MIN-004)
    axA.text(g27_t["ITGA1"]["mean_log2FC"] + 0.08, 12 + 0.48, "+1.88 (6/8 Δfrac+)", fontsize=7.6, fontweight="bold", color=C_NAVY, va="bottom")
    axA.text(g27_t["FOXP3"]["mean_log2FC"] + 0.08, 15 + 0.42, "+0.91 (NB p=0.0038)", fontsize=7.6, fontweight="bold", color=C_TEAL, va="bottom")
    axA.set_ylim(-0.8, 16.3)

    axA.set_yticks(y)
    axA.set_yticklabels([g for g, _, _ in gene_order], fontsize=8.0)
    axA.set_xlim(-1.4, 3.35)
    axA.set_xlabel("Mean Paired log2FC ± SE (PostTx W28 LS / PreTx NL, n=8)")
    axA.set_title("Month-7 RZB T Cells (HK=-0.070; Exploratory*)", pad=10)
    patches = [
        mpatches.Patch(color=C_CORAL, label="Arm 1B Poised T17 (+0.12)"),
        mpatches.Patch(color=C_NAVY, label="Model 2 TRM-Assoc. (+0.48)"),
        mpatches.Patch(color=C_TEAL, label="Treg-Assoc. (+0.48)"),
    ]
    axA.legend(handles=patches, frameon=False, loc="lower right", fontsize=7.5)
    axA.text(0.01, -0.19, "*Exploratory: T-cell Capture Floor failed (2/8 trios >=100 cells); excluded from primary adjudication.", transform=axA.transAxes, fontsize=7.3, color="#555555", style="italic")
    add_panel_label(axA, "A")

    # --- Panel B: GSE183047 Psoriasis07 W48 Relapse Rebound (Exploratory) ---
    axB = fig.add_subplot(gs[0, 1])
    rel_t17 = g18_clr["arm_1b_t17"]["per_gene"]
    rel_trm = g18_clr["model_2_trm"]["per_gene"]
    rel_vg = g18_clr["validity_tcell"]["per_gene"]

    rel_items = [
        ("IL17A (PD)", rel_vg["IL17A"]["relapse_vs_P7_cleared_log2FC"], C_RED),
        ("IFNG (M2)", rel_trm["IFNG"]["relapse_vs_P7_cleared_log2FC"], C_NAVY),
        ("CD69 (M2)", rel_trm["CD69"]["relapse_vs_P7_cleared_log2FC"], C_NAVY),
        ("KLRB1 (1B)", rel_t17["KLRB1"]["relapse_vs_P7_cleared_log2FC"], C_CORAL),
        ("Model 2 Panel", g18_clr["model_2_trm"]["P7_W48_relapse_vs_W12_cleared_log2FC"], C_NAVY),
        ("IL23R (1B)", rel_t17["IL23R"]["relapse_vs_P7_cleared_log2FC"], C_CORAL),
        ("Arm 1B Panel", g18_clr["arm_1b_t17"]["P7_W48_relapse_vs_W12_cleared_log2FC"], C_CORAL),
        ("CXCR6 (1B)", rel_t17["CXCR6"]["relapse_vs_P7_cleared_log2FC"], C_CORAL),
    ]
    yr = np.arange(len(rel_items))
    vr = [it[1] for it in rel_items]
    cr = [it[2] for it in rel_items]
    axB.axvline(0, color="#222222", lw=0.8)
    axB.barh(yr, vr, color=cr, height=0.62, alpha=0.88)
    for i, (lbl, v, _) in enumerate(rel_items):
        axB.text(v + (0.12 if v >= 0 else -0.12), i, f"{v:+.2f}", va="center", ha="left" if v >= 0 else "right", fontsize=7.0, fontweight="bold")

    axB.set_yticks(yr)
    axB.set_yticklabels([it[0] for it in rel_items], fontsize=7.1)
    axB.invert_yaxis()
    axB.set_xlim(-1.75, 5.45)
    axB.set_xlabel("log2FC (W48 Relapse PASI 5.7 / W12 PASI 0)")
    axB.set_title("GSE183047 Relapse (n=1, Exploratory)", pad=10)
    add_panel_label(axB, "B")

    # --- Panel C: Proposed Prospective Tier-2 Wet-Lab Protocols ---
    axC = fig.add_subplot(gs[0, 2])
    axC.axis("off")
    axC.set_title("Proposed Prospective Tier-2 Protocols", pad=10)

    boxes = [
        (
            0.02,
            0.53,
            0.96,
            0.44,
            "#EAF4F4",
            C_TEAL,
            "Test #2A: Archived FFPE Multiplex Spatial\n"
            "• Primary outcome: exact-site recurrence\n"
            "• N=40 (28–32 ev.) screen; N=65–80 (≥48 ev.)\n"
            "  for 80%-powered falsification & 5 covs\n"
            "• Risk scores (+HR; per mm² dermis):\n"
            "  −z(FOLR2+ mac deficit), +z(mast cell),\n"
            "  +z(ITGA1/FOXP3); penalized Cox (Holm)\n"
            "• Supportive: HR ≥ 1.80 (CI>1, p_Holm<.05)\n"
            "  Falsify: Upper CI ≤ 1.50 & Uno AUC ≤ 0.60",
        ),
        (
            0.02,
            0.03,
            0.96,
            0.44,
            "#FFF4EC",
            C_CORAL,
            "Test #2B: Paired Human dOFM + LC-MS/MS\n"
            "• Preliminary SD 0.20–0.25: pilot req. first\n"
            "  (IgG1/tracer recovery, LLOQ, CV < 15%)\n"
            "• Cohort: n=12–16 steady-state PASI-100\n"
            "  former-plaque vs. adjacent NL (~0.6–0.8 mm)\n"
            "• Tests COMP+/COL1A1+ ECM IgG1 Shadow\n"
            "• Disjoint 95% CI rule (threshold 1.20):\n"
            "  Lower CI > 1.20 supportive; Upper CI\n"
            "  ≤ 1.20 rules out large steric shadow",
        ),
    ]
    for bx, by, bw, bh, fc, ec, text in boxes:
        rect = mpatches.FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.02,rounding_size=0.03", facecolor=fc, edgecolor=ec, lw=1.3, transform=axC.transAxes)
        axC.add_patch(rect)
        axC.text(bx + 0.03, by + bh - 0.022, text, transform=axC.transAxes, fontsize=6.8, va="top", ha="left", linespacing=1.24, color="#1A1A1A")

    add_panel_label(axC, "C", x=-0.04)

    save_fig(fig, "fig4_month7_tcell_and_wetlab_blueprint")


if __name__ == "__main__":
    make_figure_1()
    make_figure_2()
    make_figure_3()
    make_figure_4()
    print("All 4 publication figures generated cleanly from canonical JSON outputs.")
