"""
biophysics_check.py — Engine 2 Step 13 Quantitative & Dimensional Reality Audit (Round 1)

Strict Epistemic Rule:
- Compound physicochemical & potency constants are taken strictly from live ChEMBL / RDKit /
  PubChem / [C2] / [C5] outputs verified in Stage 2B-2.
- Unmeasured tissue/follicular transport & kinetic parameters are explicitly tagged as
  FREE PARAMETER and swept across physically plausible bounds rather than guessed.
"""

from __future__ import annotations
import math

# ==============================================================================
# 1. VERIFIED PHARMACOLOGICAL & PHYSICOCHEMICAL PARAMETERS (ChEMBL + RDKit + PubChem)
# ==============================================================================
COMPOUNDS = {
    "calcipotriol": {
        "chembl_id": "CHEMBL1200666",
        "mw_da": 412.61,
        "alogp": 5.09,
        "tpsa_a2": 60.69,
        "target": "VDR (CHEMBL1977)",
        "potency_nM": 0.31,  # Kd = 0.31 nM (pChEMBL 9.51); cellular IC50 = 32.0 nM
        "potency_type": "Kd",
        "alerts": "PAINS: Clean; Brenk: isolated_alkene (Ro5_viol=1)",
    },
    "triamcinolone_acetonide": {
        "chembl_id": "CHEMBL1504",
        "mw_da": 434.50,
        "alogp": 2.42,
        "tpsa_a2": 93.06,
        "target": "NR3C1 / GR (CHEMBL2034)",
        "potency_nM": 2.01,  # Ki = 2.006 nM; IC50 = 4.414 nM
        "potency_type": "Ki",
        "alerts": "PAINS/Brenk/NIH: Clean",
    },
    "baricitinib": {
        "chembl_id": "CHEMBL2105759",
        "mw_da": 371.43,
        "alogp": 1.10,
        "tpsa_a2": 120.56,
        "target": "JAK1 / JAK2",
        "potency_nM": 4.0,  # JAK1 IC50 = 4.0 nM; JAK2 IC50 = 6.6 nM
        "potency_type": "IC50(JAK1)",
        "alerts": "PAINS/Brenk/NIH: Clean",
    },
    "ruxolitinib": {
        "chembl_id": "CHEMBL1789941",
        "mw_da": 306.37,
        "alogp": 3.47,
        "tpsa_a2": 83.18,
        "target": "JAK1 / JAK2",
        "potency_nM": 3.0,  # JAK1/JAK2 IC50 = 3.0 nM (topical cream failed NCT02553330)
        "potency_type": "IC50(JAK1/2)",
        "alerts": "PAINS/Brenk/NIH: Clean",
    },
    "ritlecitinib": {
        "chembl_id": "CHEMBL4085457",
        "mw_da": 285.35,
        "alogp": 1.94,
        "tpsa_a2": 73.91,
        "target": "JAK3 / TEC",
        "potency_nM": 33.0,  # JAK3 IC50 = 33 nM (range 0.3-197 nM; JAK1=1640/>10000 nM)
        "potency_type": "IC50(JAK3)",
        "alerts": "PAINS: Clean; Brenk: Michael_acceptor_1, acrylate, halo_acrylate",
    },
    "tudca_probe": {
        "chembl_id": "CHEMBL272427",
        "mw_da": 499.71,
        "alogp": 3.40,
        "tpsa_a2": 123.93,
        "target": "Chemical chaperone / GPBAR1",
        "potency_nM": 1_002_000.0,  # ADMET CC50=1.002 mM; GPBAR1 EC50=30,000 nM; ER-chaperone ~mM (FREE PARAMETER)
        "potency_type": "Approx_mM_scale",
        "alerts": "PAINS: Clean; Brenk: Sulfonic_acid_2 (permanently ionized)",
    },
    "4pba_probe": {
        "chembl_id": "CHEMBL1469",
        "mw_da": 164.20,
        "alogp": 2.09,
        "tpsa_a2": 37.30,
        "target": "Chemical chaperone / HDAC off-target",
        "potency_nM": 2_273_000.0,  # PC-3/LNCaP IC50 ~2.27-2.32 mM; off-target HDAC Ki = 2,800 nM!
        "potency_type": "Cell_IC50 (HDAC Ki=2800 nM)",
        "alerts": "PAINS/Brenk/NIH: Clean",
    },
}

# ==============================================================================
# 2. FREE PARAMETERS (EXPLICITLY TAGGED — NOT MEASURED IN [S1]-[S8])
# ==============================================================================
D0_DERMAL_BOUNDS_M2_S = (1.0e-11, 1.0e-10, 5.0e-10)  # FREE PARAMETER: small-molecule effective diffusivity in hydrated dermis (m^2/s)
K_CLEAR_BOUNDS_S = (1.0e-4, 1.0e-3, 1.0e-2)         # FREE PARAMETER: dermal microvascular + lymphatic washout rate (s^-1)
KAPPA_PARTITION_FREE = 0.05                         # FREE PARAMETER: lipid volume fraction * proportionality factor
ALPHA_PARTITION_FREE = 0.65                         # FREE PARAMETER: dermal-to-water partition slope vs ALogP
L_BULB_RANGE_MM = (3.0, 5.0)                        # FREE PARAMETER (anatomical literature order): deep terminal scalp/beard bulb depth (mm)
L_INFUNDIBULUM_MM = 0.5                             # FREE PARAMETER: upper follicular/epidermal depth (mm)

CALCIPOTRIOL_OINTMENT_CONC_UG_G = 50.0  # Clinical 0.005% w/w (50 ug/g)
MILD_TO_MOD_ATTENUATION_FRACS = [1e-1, 1e-2, 1e-4, 1e-6]  # FREE PARAMETER sweep of dermal delivery fraction


def retarded_diffusivity(d0: float, alogp: float, kappa: float, alpha: float) -> float:
    return d0 / (1.0 + kappa * (10.0 ** (alpha * alogp)))


def characteristic_length_mm(d_eff: float, k_clear: float) -> float:
    return math.sqrt(d_eff / k_clear) * 1000.0


def main() -> None:
    print("=" * 78)
    print("BIOPHYSICS & QUANTITATIVE PHARMACOLOGY REALITY AUDIT (ROUND 1, STEP 13)")
    print("=" * 78)

    # --- AUDIT A: PASSIVE DIFFUSION LENGTH L_eff VS BULB DEPTH L_bulb (MODEL 1) ---
    print("\n[AUDIT A] Model 1 Passive Transdermal/Dermal Penetration Length L_eff (mm)")
    print(f"Target anatomical scales [FREE PARAMETER]: upper epidermis/infundibulum ~{L_INFUNDIBULUM_MM:.1f} mm | deep bulb {L_BULB_RANGE_MM[0]:.1f}-{L_BULB_RANGE_MM[1]:.1f} mm")
    print(f"{'Compound':<24} {'MW':>6} {'ALogP':>6} {'TPSA':>6} {'Potency(nM)':>12} {'L_eff_min(mm)':>14} {'L_eff_mid(mm)':>14} {'L_eff_max(mm)':>14}")
    for name in ["calcipotriol", "triamcinolone_acetonide", "baricitinib", "ruxolitinib", "ritlecitinib"]:
        c = COMPOUNDS[name]
        # Worst case: slow D0, fast clearance; Mid case; Best case: fast D0, slow clearance
        d_min = retarded_diffusivity(D0_DERMAL_BOUNDS_M2_S[0], c["alogp"], KAPPA_PARTITION_FREE, ALPHA_PARTITION_FREE)
        d_mid = retarded_diffusivity(D0_DERMAL_BOUNDS_M2_S[1], c["alogp"], KAPPA_PARTITION_FREE, ALPHA_PARTITION_FREE)
        d_max = retarded_diffusivity(D0_DERMAL_BOUNDS_M2_S[2], c["alogp"], KAPPA_PARTITION_FREE, ALPHA_PARTITION_FREE)
        l_min = characteristic_length_mm(d_min, K_CLEAR_BOUNDS_S[2])
        l_mid = characteristic_length_mm(d_mid, K_CLEAR_BOUNDS_S[1])
        l_max = characteristic_length_mm(d_max, K_CLEAR_BOUNDS_S[0])
        print(f"{name:<24} {c['mw_da']:>6.1f} {c['alogp']:>6.2f} {c['tpsa_a2']:>6.1f} {c['potency_nM']:>12.2f} {l_min:>14.3f} {l_mid:>14.3f} {l_max:>14.3f}")

    print("\nDimensional Check Result A:")
    print("  1) Even for hydrophilic baricitinib (ALogP=1.10) and moderate-ALogP ruxolitinib (3.47),")
    print("     mid-range L_eff is 0.282 mm and 0.100 mm (best-case 1.993 mm and 0.707 mm), strictly < 3-5 mm bulb!")
    print("     This explains why 1.5% topical ruxolitinib cream failed (NCT02553330) WITHOUT invoking ALogP=5.")
    print("  2) For lipophilic calcipotriol (ALogP=5.09), retardation lowers L_eff to 0.031 mm mid (0.003-0.221 mm),")
    print("     matching [C2]'s observed 40%-60% superficial skin retention & <1% systemic flux,")
    print("     EXCEPT transfollicular sebum/infundibular shunting could bypass dermis (Unmeasured White Space).")

    # --- AUDIT B: APPLIED DOSE VS TARGET POTENCY MARGIN ---
    print("\n[AUDIT B] Applied Topical Dose vs. Target Potency Margin (Calcipotriol & Chaperone Gap)")
    calc_molar_uM = (CALCIPOTRIOL_OINTMENT_CONC_UG_G * 1e-3) / COMPOUNDS["calcipotriol"]["mw_da"] * 1e6  # ug/g (~ug/mL) -> mg/mL -> uM
    # Exact check: 50 ug / g = 50 mg / L = 0.05 g/L. 0.05 / 412.61 = 1.2118e-4 mol/L = 121.18 uM = 121,180 nM.
    calc_molar_nM = (0.05 / COMPOUNDS["calcipotriol"]["mw_da"]) * 1e9
    print(f"  Calcipotriol 0.005% (50 ug/g, density~1 g/mL) bulk concentration = {calc_molar_nM:,.1f} nM ({calc_molar_nM/1000:.2f} uM)")
    for frac in MILD_TO_MOD_ATTENUATION_FRACS:
        local_nM = calc_molar_nM * frac
        ratio_kd = local_nM / COMPOUNDS["calcipotriol"]["potency_nM"]
        print(f"    Attenuation {frac:>7.0e} [FREE PARAMETER] -> local ~ {local_nM:>10.3f} nM | C/Kd(0.31 nM) = {ratio_kd:>9.1f}x")

    print("\n  Chaperone Potency Gap (Model 3 translatability audit):")
    for cname in ["calcipotriol", "baricitinib", "4pba_probe", "tudca_probe"]:
        c = COMPOUNDS[cname]
        gap = c["potency_nM"] / COMPOUNDS["baricitinib"]["potency_nM"]
        print(f"    {cname:<15}: target/probe scale = {c['potency_nM']:>10,.1f} nM ({gap:>9,.1f}x baricitinib IC50) | {c['alerts']}")
    print("  -> Systemic/passive topical 4-PBA/TUDCA faces a 10^5-10^6x potency deficit vs JAKi/VDR")
    print("     plus off-target HDAC inhibition (4-PBA Ki=2.8 uM) and sulfonate charge barrier (TUDCA TPSA=123.9 A^2).")

    # --- AUDIT C: MODEL 3 GEOMETRIC CALIBER SCALING & TIMESCALE MATCH ---
    print("\n[AUDIT C] Model 3 Wildcard: Bulb Caliber Folding-Load Scaling & Timescale Check")
    for ratio_d in [1.5, 2.0, 2.5]:  # FREE PARAMETER: beard vs scalp matrix diameter ratio
        area_flux_ratio = ratio_d ** 2      # cross-sectional matrix keratin load ~ d^2
        perimeter_supply = ratio_d ** 1     # peripheral capillary/ECM nutrient exchange ~ d^1
        mismatch = area_flux_ratio / perimeter_supply
        print(f"  Diameter ratio d_beard/d_scalp = {ratio_d:.1f}x [FREE PARAMETER] -> Load(d^2)={area_flux_ratio:.2f}x | Supply(d)={perimeter_supply:.2f}x | Load/Supply={mismatch:.2f}x")
    print("  Timescale Check:")
    print("    Acute ER-UPR transcription (XBP1s/NUPR1) : hours - days (10^4 - 10^5 s)")
    print("    Telogen-to-anagen entry + stromal reset   : 2 - 8 weeks (matches [S3] 4-8 wk withdrawal relapse)")
    print("=" * 78)


if __name__ == "__main__":
    main()
