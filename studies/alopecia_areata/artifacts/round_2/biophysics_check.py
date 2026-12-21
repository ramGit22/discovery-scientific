"""Engine 2 Step 13 Quantitative Biophysics, PK & Dimensional Sanity Audit (Round 2).

Uses ONLY verified database/literature constants (ChEMBL, RDKit, GTEx, [S#]/[C#])
and marks every unmeasured biophysical constant explicitly as FREE PARAMETER.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class FreeParam:
    name: str
    value: float
    unit: str
    note: str


def hill_occupancy(c_free_nm: float, ic50_nm: float) -> float:
    return c_free_nm / (c_free_nm + ic50_nm)


def run_dhodh_pk_audit() -> None:
    print("=== 1. DHODH / FARUDODSTAT (CHEMBL2263632) & TERIFLUNOMIDE (CHEMBL973) PK AUDIT ===")
    # Verified ChEMBL CHEMBL2263632 assays
    dhodh_ic50_nm = [15.0, 35.0, 44.0]
    assay_conc_s4_nm = 70.0  # [S4] ex vivo serum-free organ culture concentration
    ppb_pct = 99.0  # ChEMBL: Protein binding in human serum at 50 uM, 1 hr
    fu = 1.0 - (ppb_pct / 100.0)

    cell_ic50_nm = {
        "THP-1 (monocytic antiproliferative)": 152.0,
        "Raji (B-cell antiproliferative)": 300.0,
        "L02 (normal hepatocyte 96h cytotoxicity)": 486.6,
        "A-375 (melanoma antiproliferative)": 700.0,
        "A549 (epithelial antiproliferative)": 900.0,
        "SK-MEL-28 (melanoma antiproliferative)": 1300.0,
        "K562 (myeloid antiproliferative)": 2700.0,
        "HCT-116 (colon antiproliferative)": 5100.0,
    }

    for ic50 in dhodh_ic50_nm:
        occ_at_70 = hill_occupancy(assay_conc_s4_nm, ic50) * 100.0
        c_tot_50 = ic50 / fu
        c_tot_70 = assay_conc_s4_nm / fu
        print(
            f"  DHODH IC50={ic50:4.1f} nM | Occ@70nM_free={occ_at_70:5.1f}% | "
            f"C_total(50% occ, fu={fu:.2f})={c_tot_50:6.0f} nM ({c_tot_50/1000:.2f} uM) | "
            f"C_total(70nM free)={c_tot_70:6.0f} nM ({c_tot_70/1000:.2f} uM)"
        )

    print("  Verified ChEMBL cellular IC50 margins vs 35 nM GST-DHODH IC50 & 70 nM [S4] free concentration:")
    for label, cic50 in cell_ic50_nm.items():
        margin_vs_35 = cic50 / 35.0
        margin_vs_70 = cic50 / 70.0
        ratio_vs_total7000 = 7000.0 / cic50
        print(
            f"    {label:42s}: IC50={cic50:6.1f} nM | "
            f"vs 35nM={margin_vs_35:5.1f}x | vs 70nM={margin_vs_70:5.1f}x | "
            f"C_tot(7uM)/IC50={ratio_vs_total7000:5.2f}x"
        )

    # Verified ChEMBL CHEMBL973 teriflunomide species shift
    teri_human = [260.0, 420.0]
    teri_mouse = [69.0, 156.0]
    teri_rat = [9.0, 13.0]
    print(
        f"  Teriflunomide DHODH IC50 shift: Rat {teri_rat} nM | Mouse {teri_mouse} nM | "
        f"Human {teri_human} nM (Ki=2700 nM) -> ~{teri_human[0]/teri_rat[1]:.1f}x-{teri_human[1]/teri_rat[0]:.1f}x rat-to-human shift"
    )
    print(
        "  VERDICT: Narrow biochemical-to-cytotoxic ratio (2.2x THP-1, 7.0x L02 hepatocyte vs 70 nM [S4])\n"
        "  plus 99.0% human serum PPB (C_total=7.0 uM for 70 nM free) aligns with teriflunomide 10-13% clinical\n"
        "  alopecia ([C1]) -> Hard Violation for naive chronic systemic matrix-sparing claim."
    )


def run_model3_diffusion_audit() -> None:
    print("\n=== 2. MODEL 3 (PROPOSAL 7.1) IL-10 SCREENING LENGTH (lambda_RD) SENSITIVITY ===")
    d_il10 = FreeParam("D_eff_IL10", 20.0, "um^2/s", "Nominal interstitial dimer diffusivity (unmeasured in HF CTS)")
    d_bounds = [
        FreeParam("D_eff_IL10_low", 10.0, "um^2/s", "Tortuous ECM lower bound"),
        FreeParam("D_eff_IL10_nom", 20.0, "um^2/s", "Nominal value used in Step 7 Proposal 7.1"),
        FreeParam("D_eff_IL10_high", 40.0, "um^2/s", "Dilute interstitial upper bound"),
    ]
    tau_bounds_s = [
        ("Severe LS clearance (FREE PARAM)", 120.0),
        ("Moderate clearance (FREE PARAM)", 450.0),
        ("Preserved NL clearance (FREE PARAM)", 1800.0),
    ]
    dist_bm_to_cts_um = 200.0  # [S5] 50-200 um perifollicular shell around basement membrane

    print(f"  Spatial distance benchmark from [S5]: 0-200 um (BM-CTS zone); nominal D={d_il10.value} {d_il10.unit} [{d_il10.note}]")
    for d_fp in d_bounds:
        row_strs = []
        for t_label, tau_s in tau_bounds_s:
            lam = math.sqrt(d_fp.value * tau_s)
            da_ii = (dist_bm_to_cts_um / lam) ** 2
            attenuation_200 = math.exp(-dist_bm_to_cts_um / lam)
            row_strs.append(f"tau={tau_s:4.0f}s -> lam={lam:5.1f} um, Da_II(200um)={da_ii:5.2f}, exp(-L/lam)={attenuation_200:.3f}")
        print(f"  {d_fp.name} ({d_fp.value:4.1f} um^2/s): " + " | ".join(row_strs))

    print(
        "  KEY CRITIQUE: lambda_RD shifts 4-fold across unmeasured FREE PARAMETERs (D_eff, tau_eff), while\n"
        "  bulk scalp IL10 actually rises in AA ([C4], PMID 39115359) and MC fraction drop reflects 2.5x immune\n"
        "  dilution ([C4]). Thus boundary attenuation sign cannot be constrained without direct spatial IL-10 assay."
    )


def run_uk5099_xct_timescale_audit() -> None:
    print("\n=== 3. UK-5099 / ISRIB DOSE RATIO, STRUCTURAL ALERTS & TIMESCALE CHECK ===")
    uk5099_conc_nm = 40_000.0  # [S6] 40 uM ex vivo treatment
    isrib_conc_nm = 500.0      # [S6] 500 nM ISR inhibitor rescue
    molar_ratio = uk5099_conc_nm / isrib_conc_nm
    print(f"  [S6] UK-5099 ({uk5099_conc_nm/1000:.0f} uM) / ISRIB ({isrib_conc_nm:.0f} nM) molar ratio = {molar_ratio:.1f}:1")

    # Verified RDKit cheminformatics-core alerts (tmp_c2b/mols_alerts.csv & mols_desc.csv)
    rdkit_summary = [
        ("Farudodstat", 356.33, 4.48, 71.5, 0.7054, "Clean / Clean / Clean"),
        ("Teriflunomide", 270.21, 3.00, 73.1, 0.4926, "Clean / acyclic_C=C-O,conj_nitrile,Michael_acc / Clean"),
        ("UK-5099", 288.31, 3.62, 66.0, 0.5910, "Clean / conj_nitrile,Michael_acc / trisub_bis_act_olefin"),
        ("ISRIB (CID1011240)", 451.35, 3.99, 76.7, 0.6365, "Clean / Clean / Clean"),
    ]
    for name, mw, clogp, tpsa, qed, alerts in rdkit_summary:
        print(f"  RDKit {name:18s}: MW={mw:6.2f}, cLogP={clogp:4.2f}, TPSA={tpsa:4.1f}, QED={qed:6.4f}, Alerts(PAINS/Brenk/NIH)={alerts}")

    # Cystine-glutamate steady-state scale & directional mismatch
    j_xct_free = FreeParam("J_xCT_follicular", float("nan"), "pmol/min/1e6_cells", "Unmeasured in human hair bulb keratinocytes (FREE PARAMETER)")
    print(f"  xCT flux parameter: {j_xct_free.name} -> UNMEASURED ({j_xct_free.note})")
    print(
        "  Direction mismatch: [S6] 40 uM UK-5099 (Michael-acceptor/trisubstituted olefin alert) raises SLC7A11;\n"
        "  human AA meta-analysis ([C5], PMID 41096925) shows SLC7A11 REPRESSED (|FC|>1.5, FDR<0.05) with 0 ORS IF change."
    )

    # Timescale ratio check
    ex_vivo_h = 120.0  # 5 days [S4]/[S6]
    l02_tox_h = 96.0   # ChEMBL L02 assay duration
    relapse_med_w_baricitinib = 16.0 * 7 * 24  # [S1] withdrawal follow-up >16-52 wk scale
    taper_durability_h = 48.0 * 7 * 24         # [C2] 48 wk tapering
    print(
        f"  Timescale mismatch ratio: Clinical withdrawal/relapse ({relapse_med_w_baricitinib/ex_vivo_h:.1f}x at 16w; "
        f"{taper_durability_h/ex_vivo_h:.1f}x at 48w) >> 5-day ({ex_vivo_h:.0f}h) ex vivo organ culture & {l02_tox_h:.0f}h cytotoxicity assay."
    )


if __name__ == "__main__":
    run_dhodh_pk_audit()
    run_model3_diffusion_audit()
    run_uk5099_xct_timescale_audit()
