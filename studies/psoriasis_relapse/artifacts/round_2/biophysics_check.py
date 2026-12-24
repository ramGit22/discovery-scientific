#!/usr/bin/env python3
"""
Engine 2 Step 13 Independent Biophysical, Dimensional & Timescale Sanity Check
Study: psoriasis_relapse | Round 2
Audits Model 1 (FOLR2+ macrophage brake deficit & rare poised T17) and
Model 3 Wildcard (Q-STD-1: Endothelial Glycocalyx Polymer-Brush Adhesion Cliff).
All unmeasured physiological constants are explicitly tagged FREE PARAMETER.
"""

import math

print("=== 1. MODEL 3 WILDCARD (Q-STD-1): ALEXANDER-DE GENNES BRUSH SENSITIVITY & TIMESCALE ===")
# Constants
k_B = 1.380649e-23  # J/K
T = 310.15          # K (37 C)
kT_J = k_B * T

L_ICAM1_nm = 19.0   # FREE PARAMETER (Ig-domain contour length)
L_LFA1_nm = 23.0    # FREE PARAMETER (extended LFA-1 contour reach)
L_reach_nm = L_ICAM1_nm + L_LFA1_nm  # 42.0 nm
R_v_nm = 100.0      # FREE PARAMETER (leukocyte microvillus tip radius)
A_c_nm2 = math.pi * (R_v_nm ** 2)
c_pref = 0.1        # FREE PARAMETER (conservative brush compression prefactor)

def delta_G_kT(h_g_nm: float, s_nm: float = 20.0, a_c_nm2: float = A_c_nm2) -> float:
    if h_g_nm <= L_reach_nm:
        return 0.0
    return c_pref * (a_c_nm2 * h_g_nm / (s_nm ** 3)) * (((h_g_nm / L_reach_nm) ** 1.25) - 1.0)

print(f"kT at 310.15 K = {kT_J:.3e} J | L_reach = {L_reach_nm:.1f} nm | A_c = {A_c_nm2:.2e} nm^2")
print("\n(a) Replication of Researcher A baseline (s = 20 nm [FREE PARAMETER]):")
for h in [300.0, 120.0, 70.0, 50.0, 45.0, 35.0]:
    lam = h / L_reach_nm
    dg = delta_G_kT(h, s_nm=20.0)
    print(f"  h_g = {h:5.1f} nm | Lambda_g = {lam:4.2f} | dG/kT = {dg:8.1f}")

print("\n(b) Sensitivity of unshielding cliff (dG/kT <= 5.0) to grafting spacing s [FREE PARAMETER]:")
for s_nm in [10.0, 15.0, 20.0, 30.0, 40.0]:
    # Find critical h_g where dG/kT crosses 5.0 kT
    h_crit = L_reach_nm
    for step in range(1, 2000):
        h_test = L_reach_nm + step * 0.1
        if delta_G_kT(h_test, s_nm=s_nm) > 5.0:
            h_crit = h_test
            break
    print(f"  s = {s_nm:4.1f} nm -> h_crit(dG=5 kT) = {h_crit:5.1f} nm (Lambda_crit = {h_crit/L_reach_nm:.2f})")

print("\n(c) Model 3 Glycocalyx Timescale Match Check (52 wk = 365 d remission):")
h_healthy = 300.0  # nm [FREE PARAMETER]
for tau_regen_d in [3.0, 7.0, 14.0, 30.0]:
    frac_recovered = 1.0 - math.exp(-365.0 / tau_regen_d)
    print(f"  Passive recovery (tau = {tau_regen_d:4.1f} d [FREE PARAM]) at 365 d: {frac_recovered*100:.6f}% healed")

# Required ongoing steady-state degradation-to-synthesis ratio k_deg / k_syn to keep h_ss <= 50 nm:
h_target = 50.0
k_ratio_req = (h_healthy / h_target) - 1.0
print(f"  To hold steady-state h_ss <= {h_target:.0f} nm at W52 requires ongoing active k_deg/k_syn >= {k_ratio_req:.2f}x!")

print("\n=== 2. MODEL 1 (FOLR2+ BRAKE DEFICIT & POISED T17): BULK FLOOR & TURNOVER TIMESCALE ===")
# Real verified GTEx v10 median TPM from Artifact 1 Step 3.2:
gtex_v10 = {
    "IL23R":  {"skin": 0.000, "fibro": 0.000, "blood": 0.020},
    "KLRB1":  {"skin": 0.362, "fibro": 0.000, "blood": 21.173},
    "ITGA1":  {"skin": 3.400, "fibro": 22.413, "blood": 0.451},
    "ITGAE":  {"skin": 5.759, "fibro": 10.756, "blood": 3.125},
    "FOLR2":  {"skin": 6.214, "fibro": 0.000, "blood": 4.266},
    "IGFBP7": {"skin": 154.120, "fibro": 223.566, "blood": 22.403},
}
print("(a) Rare-cell bulk dilution check for IL23R+ T17 (assuming intrinsic 100 TPM [FREE PARAM]):")
for f_t17 in [0.0005, 0.002, 0.01]:
    bulk_tpm = f_t17 * 100.0
    print(f"  T17 fraction f = {f_t17*100:5.2f}% -> bulk skin signal = {bulk_tpm:.3f} TPM (GTEx v10 median = {gtex_v10['IL23R']['skin']:.3f})")

print("\n(b) Fibroblast masking ratio (GTEx v10 verified TPM: Cultured Fibroblast / Whole Skin):")
for gene in ["ITGA1", "ITGAE", "IGFBP7", "FOLR2"]:
    ratio = gtex_v10[gene]["fibro"] / gtex_v10[gene]["skin"]
    print(f"  {gene:6s}: Fibro={gtex_v10[gene]['fibro']:7.3f} | Skin={gtex_v10[gene]['skin']:7.3f} | Fibro/Skin = {ratio:5.2f}x")

print("\n(c) Macrophage repopulation timescale check (remaining deficit = exp(-t / tau_mac) [FREE PARAM]):")
for tau_d in [30.0, 90.0, 365.0, 1095.0]:
    def_1yr = math.exp(-365.0 / tau_d) * 100.0
    def_5yr = math.exp(-1825.0 / tau_d) * 100.0
    print(f"  tau_mac = {tau_d:6.1f} d -> residual deficit at 1 yr = {def_1yr:5.1f}% | at 5 yr = {def_5yr:5.1f}%")
