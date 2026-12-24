#!/usr/bin/env python3
"""
Independent Adversarial Biophysical & Pharmacokinetic Dimensional Check
Study: psoriasis_relapse | Round 1 | Researcher B (Stage 2B-2, Step 13)

Audits:
1. Model 1 / Model 2: FDA-verified PK washout timescales for risankizumab & guselkumab
   (openFDA Oct 2026 labels [C2]) vs. observed withdrawal relapse curves ([S1]-[S3], [C3]).
2. Model 3 Wildcard (Q-A4): Ogston steric-sieving "Drug Shadow" under Seed A's extreme
   60%-solid assumption vs. realistic non-scarring human papillary dermis hydration,
   plus thermodynamic chemical-potential audit (total tissue vs. pore-fluid free IgG)
   and kinetic hindered-diffusion repair (150 kDa IgG1 vs 17 kDa cytokine vs ~1.5 kDa peptide).
"""

import math


def ogston_partition(phi_col: float, phi_pg: float, r_probe: float, r_col: float = 25.0, r_pg: float = 3.0) -> float:
    """Ogston excluded-volume partition coefficient K = V_avail / V_interstitial."""
    return math.exp(
        -phi_col * (1.0 + r_probe / r_col) ** 2
        - phi_pg * (1.0 + r_probe / r_pg) ** 2
    )


def hindered_diffusivity_ratio(phi_col: float, phi_pg: float, r_probe: float, r_col: float = 25.0, r_pg: float = 3.0) -> float:
    """Ogston/Phillips-style stretched-exponential hindered diffusion D_eff / D_0 in dual-fiber ECM."""
    term_col = math.sqrt(phi_col) * (r_probe / r_col)
    term_pg = math.sqrt(phi_pg) * (r_probe / r_pg)
    return math.exp(-(term_col + term_pg))


def main() -> None:
    print("=== 1. VERIFIED FDA PK WASHOUT CHECK ([C2] vs [S1]-[S3], [C3]) ===")
    mw_igg_kda = 150.0  # kDa (g/mol = 150,000); 1 ug/mL = 6.667 nM
    # Verified FDA label values [C2]:
    # Risankizumab 150 mg Q12W: Cmax = 12 ug/mL, Ctrough = 2 ug/mL, t1/2 = 28 d, CL = 0.31 L/d (CV 24%)
    # Guselkumab 100 mg Q8W: Ctrough = 1.2 ug/mL, t1/2 = 15-18 d (midpoint 16.5 d), CL = 0.516 L/d
    ris_trough_nm = 2.0 * 1000.0 / mw_igg_kda      # 13.33 nM
    ris_cmax_nm = 12.0 * 1000.0 / mw_igg_kda       # 80.00 nM
    gus_trough_nm = 1.2 * 1000.0 / mw_igg_kda      # 8.00 nM
    # FREE PARAMETER (Unmeasured White Space): effective interstitial neutralizing threshold (0.1 nM ~ 2x high-affinity Kd)
    c_thresh_nm = 0.1
    # FREE PARAMETER: serum-to-skin-interstitium baseline partition factor (~0.30 in normal dermis)
    f_skin = 0.30

    for label, c0, t_half in [
        ("Guselkumab 100 mg trough (serum)", gus_trough_nm, 16.5),
        ("Guselkumab 100 mg trough (skin 0.3x)", gus_trough_nm * f_skin, 16.5),
        ("Risankizumab 150 mg trough (serum)", ris_trough_nm, 28.0),
        ("Risankizumab 150 mg trough (skin 0.3x)", ris_trough_nm * f_skin, 28.0),
        ("Risankizumab 600 mg 4x (skin 0.3x)", ris_trough_nm * 4.0 * f_skin, 28.0),
        ("Risankizumab 150 mg slow-CL (-1 SD, t1/2=36.8d, skin)", ris_trough_nm * f_skin, 28.0 / (1.0 - 0.24)),
        ("Risankizumab 150 mg fast-CL (+1 SD, t1/2=22.6d, skin)", ris_trough_nm * f_skin, 28.0 / (1.0 + 0.24)),
    ]:
        t_days = t_half * math.log2(c0 / c_thresh_nm)
        print(f"  {label:56s}: C0={c0:6.2f} nM -> {c_thresh_nm} nM in {t_days:6.1f} d ({t_days/7.0:4.1f} wk)")

    dt_4x = 28.0 * math.log2(4.0)
    print(f"  -> Pure 4x dose PK shift (600 vs 150 mg, t1/2=28 d): +{dt_4x:.1f} days (+{dt_4x/7.0:.1f} weeks)")
    print(f"  -> Inter-individual +/-1 SD CL (24% CV) washout spread at 150 mg skin: "
          f"{(28.0/0.76 - 28.0/1.24)*math.log2(ris_trough_nm*f_skin/c_thresh_nm):.1f} days")

    print("\n=== 2. MODEL 3 WILDCARD (Q-A4) OGSTON STERIC-SIEVING AUDIT ===")
    # Probe hydrodynamic radii (nm) - standard Stokes-Einstein estimates (FREE PARAMETER for exact peptide)
    r_igg = 5.5   # 150 kDa IgG1
    r_cyt = 2.2   # 17-20 kDa cytokine (IL-23p19 / IL-17A)
    r_pep = 0.9   # ~1.5 kDa oral IL-23R peptide (e.g., icotrokinra scale, FREE PARAMETER)
    t_half_ris = 28.0

    regimes = [
        ("Normal NL dermis (realistic: 13% solids)", 0.12, 0.01),
        ("Resolved former-LS mild remodeling (23% solids)", 0.20, 0.03),
        ("Pericellular GAG/COMP cuff (31% solids)", 0.25, 0.06),
        ("Seed A extreme dense LS (60% solids - UNREALISTIC)", 0.40, 0.20),
    ]

    k_nl_igg = ogston_partition(0.12, 0.01, r_igg)
    d_nl_igg = hindered_diffusivity_ratio(0.12, 0.01, r_igg)
    print(f"  Baseline NL dermis (phi_col=0.12, phi_pg=0.01): K_IgG={k_nl_igg:.3f}, D_eff/D0_IgG={d_nl_igg:.3f}")
    for name, p_col, p_pg in regimes:
        k_igg = ogston_partition(p_col, p_pg, r_igg)
        k_cyt = ogston_partition(p_col, p_pg, r_cyt)
        k_pep = ogston_partition(p_col, p_pg, r_pep)
        d_igg = hindered_diffusivity_ratio(p_col, p_pg, r_igg)
        d_pep = hindered_diffusivity_ratio(p_col, p_pg, r_pep)
        shadow_eq = k_nl_igg / k_igg
        dt_eq = (t_half_ris / math.log(2.0)) * math.log(shadow_eq)
        # Kinetic transport conductance scales with K * D_eff (available pore cross-section x hindered diffusivity)
        trans_ratio = (k_nl_igg * d_nl_igg) / (k_igg * d_igg)
        dt_kin = (t_half_ris / math.log(2.0)) * math.log(trans_ratio)
        print(f"\n  [{name}] (phi_col={p_col:.2f}, phi_pg={p_pg:.2f}, total={100*(p_col+p_pg):.0f}%)")
        print(f"    K_IgG={k_igg:.3f} | K_cyt={k_cyt:.3f} | K_pep={k_pep:.3f} | K_pep/K_IgG={k_pep/k_igg:.2f}x")
        print(f"    D_eff/D0: IgG={d_igg:.3f} | Pep={d_pep:.3f} (size transport advantage={d_pep/d_igg:.2f}x)")
        print(f"    Equilibrium K shadow={shadow_eq:.2f}x (dt_eq={dt_eq:.1f} d) | Kinetic K*D shadow={trans_ratio:.2f}x (dt_kin={dt_kin:.1f} d)")


if __name__ == "__main__":
    main()
