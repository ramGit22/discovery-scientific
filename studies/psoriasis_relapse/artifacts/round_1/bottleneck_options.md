# Stage 0 Bottleneck Map & Starter Kit — Post-Withdrawal Relapse in Psoriasis & Vitiligo (Tissue Memory)

- **Study Slug:** `psoriasis_relapse`
- **Round:** `round_1`
- **Discovery Ledger Check:** Checked `studies/psoriasis_relapse/artifacts/discovery_ledger.md` — empty (first discovery round; no prior blacklisted cohorts or refuted dead ends).
- **Retrospective Cutoff Date (`T0`):** None (live discovery run).
- **Databases & Plugins Queried:** ClinicalTrials.gov API v2 (`clinical-trials-database`), Open Targets Platform GraphQL API (`opentargets-database`), Europe PMC Open Access (`literature-search-europepmc`), NCBI PubMed E-utilities (`pubmed-database`), and `paper-finder` (PMC S3 Gold Open Access full-text download).

---

## 1. Top 4 Unsolved Bottlenecks

### Bottleneck 1 — Psoriasis Post-Withdrawal Relapse Despite Bulk CD8+ TRM Depletion (IL-23p19 Paradox)
- **Primary Human Trial Evidence:** Canonical consensus holds that IL-23p19 inhibitors achieve disease modification by depleting epidermal CD8+ tissue-resident memory T (TRM) cells, whereas IL-17A blockade does not. Yet in the Phase 2 randomized **KNOCKOUT** trial (`NCT05283135`; *Nature Communications* 2025, `PMID:41381642`, `PMCID:PMC12819383`, `DOI:10.1038/s41467-025-67475-0` [`Retrieved`]), supra-therapeutic high-induction risankizumab (300 mg or 600 mg at Weeks 0, 4, and 16, followed by 84 weeks drug-free) **markedly depleted lesional CD8+ TRM17 cells at Week 52 down to baseline non-lesional levels** (600 mg group: mean `3` cells/sample vs `22` cells/sample at lesional baseline, `p = 0.035`; >100,000-cell longitudinal skin scRNA-seq, `GSE305818`), alongside downregulation of keratinocyte MHC-I (`HLA-A/B/C`, `B2M`) and `IL7`/`IL15`/`TNFSF15` signaling. **Despite this TRM knockdown, clinical relapse still predominated:** PASI 100 fell from `83.3%` at Week 28 → `44.4%` at Week 52 → `11.1%` (`2/18` dosing completers) at Week 100, with `12/18` patients withdrawing to seek alternative therapy.
- **Responder Bifurcation & Disease-Duration Contradiction:** In Phase 3 **IMMhance** (`NCT02672852` [`Inspected`]), Week 28 risankizumab responders rerandomized to withdrawal (placebo) dropped from `61.3%` sPGA 0/1 at Week 52 (`30.2%` PASI 100) to `7.1%` sPGA 0/1 at Week 104 (vs `81.1%` on continuous risankizumab). While **GUIDE** (`NCT03818035`; *JAMA Dermatology* 2024, `PMID:39083288`, `PMCID:PMC11292573` [`Inspected`]) associated shorter disease duration (<2 years) with "super-responder" control on extended 16-week guselkumab intervals, KNOCKOUT's two 84-week drug-free PASI 100 remitters included one patient with **11 months** disease duration (300 mg) and one with **39 years** disease duration and prior secukinumab exposure (600 mg)—falsifying a simple duration-only cutoff. Independently, single-cell and spatial profiling during IL-23 blockade (*Science Immunology* 2024, `PMID:38277466` [`Inspected`]) identified recurring recalcitrant transcriptional abnormalities persisting even in clinically responsive skin and a >90% threshold for dampening IL-17 signaling in lymphocyte-adjacent keratinocytes.

### Bottleneck 2 — Vitiligo Anti-IL-15 Clinical Failure vs. Preclinical TRM Dogma & Ruxolitinib Withdrawal Relapse
- **Human Trial Failure Against Textbook Consensus:** Preclinical mouse models established the dominant paradigm that blocking IL-15/CD122 eliminates melanocyte-reactive CD8+ TRM cells and durably reverses vitiligo without relapse. However, in the randomized Phase 2a NIAID **REVEAL** trial (`NCT04338581` [`Inspected`]; AMG 714 / ordesekimab anti-IL-15 mAb, 300 mg SC q2w × 6 doses Weeks 0–10, `n=40` AMG 714 vs `n=19` analyzed placebo, with rescue nbUVB phototherapy Weeks 24–48 for non-responders), **AMG 714 failed its Week 24 primary endpoint:** `F-VASI35` was `15.0%` vs `5.3%` placebo (`p = 0.411`, Fisher exact), `F-VASI50` was `7.5%` vs `0.0%` (`p = 0.544`), and `F-VASI75` was `0.0%` vs `0.0%`. Even after rescue nbUVB phototherapy, Week 48 `F-VASI35` (`40.0%` vs `26.3%`, `p = 0.389`) and `F-VASI50` (`35.0%` vs `26.3%`, `p = 0.565`) were statistically null (only `F-VASI75` reached `20.0%` vs `0.0%`, `p = 0.045`). Despite this human failure—and industry reprioritization of anti-CD122 assets (e.g., auremolimab)—major Phase 2/3 trials targeting the same axis continue launching (`NCT07920211` TEV-53408 N=1020, `NCT07889492` EB06, `NCT07431177` GIA632 [`Inspected`]).
- **Human Genetics vs. Drug Target Discordance & JAKi Withdrawal Split:** Querying **Open Targets (`MONDO_0008661` [`Inspected`])** reveals that neither `IL15` (`ENSG00000164136`) nor `IL2RB`/CD122 (`ENSG00000100385`) ranks among vitiligo's genetically supported targets (top associated targets are `TYR`, `PTPN22`, `MC1R`, `JAK1/2/3/TYK2`, `BACH2`, `C1QTNF6`, `LPP`, `IL2RA`, `SH2B3`, `IRF4`, `NLRP1`, `GZMB`, `IFIH1`, `IL21R`). Meanwhile, in the Phase 3 **TRuE-V LTE** randomized withdrawal trial (`NCT04530344` [`Inspected`], N=458), withdrawing topical ruxolitinib 1.5% cream among Week 52 ≥F-VASI90 responders caused significantly faster relapse (`<F-VASI75` hazard ratio `HR = 0.422`, `p = 0.0414`; median time to loss of adequate response = `195 days` on vehicle vs not reached on continuous ruxolitinib, `HR = 0.316`, `p = 0.0003`), proving JAK inhibition suppresses active attack without erasing local memory—yet a substantial proportion of withdrawn patients still maintained repigmentation through Week 104, exposing an unexplained responder/relapser split.

### Bottleneck 3 — Non-Immune Structural Niche Memory vs. Immune-Only Relapse Models
- **Primary Human Single-Cell Discordance:** Standard tissue-memory models treat epidermal keratinocytes and dermal fibroblasts as passive responders to TRM cytokines, yet multiple primary human scRNA-seq cohorts point to persistent, non-immune niche states that track disease stability and therapeutic resolution:
  - In **psoriasis**, longitudinal human skin scRNA-seq during risankizumab therapy (**Francis et al. 2024**, *Nature Communications*, `PMID:38291032`, `PMCID:PMC10828502`, `GSE228421` [`Retrieved`]) showed that **fibroblasts and myeloid populations**—not T cells—exhibit the largest transcriptional shifts by Day 3, identifying a lesional `WNT5A+/IL24+` fibroblast state; complementary single-cell + spatial profiling (**Ma et al. 2023**, *Nature Communications*, `PMID:37308489` [`Inspected`]) mapped `SFRP2+` inflammatory fibroblasts amplifying keratinocyte IL-36G and CD8+ Tc17 circuits.
  - In **vitiligo**, multimodal multiphoton imaging + suction-blister scRNA-seq of matched lesional vs non-lesional skin (**Shiu et al. 2022**, *JCI Insight*, `PMID:35653192`, `PMCID:PMC9310536`, `GSE203262` [`Retrieved`]) discovered a metabolically shifted (oxidative-phosphorylation-enriched) keratinocyte subpopulation secreting `CXCL9`/`CXCL10` in *stable* vitiligo patches that persisted in punch-graft non-responders; **Xu et al. 2022** (*Nature*, `PMID:34912121` [`Inspected`]) demonstrated that anatomically distinct IFN-γ-responsive dermal fibroblast subsets determine regional vitiligo patterning.
- **Unresolved Gap:** Despite easy access to archived human FFPE biopsies across resolved plaques and stable/repigmented vitiligo patches, it remains unresolved whether persistent non-immune structural states (keratinocytes, fibroblasts, endothelium, or cutaneous nerves) causally set the post-withdrawal relapse clock independently of residual TRM counts.

### Bottleneck 4 — Drug-Class Discordance in Off-Drug Remission Tails & Genetic Architecture Disconnect
- **Clinical & Transcriptomic Divergence Across Equal-Clearance Therapies:** Interventions that achieve comparable macroscopic clearance (PASI 90–100) diverge sharply in off-drug relapse latency and residual molecular signatures: selective IL-17A blockade (secukinumab, ixekizumab, brodalumab `NCT01708590` [terminated Phase 3 withdrawal/retreatment [`Inspected`]]) produces rapid clearance but faster relapse upon withdrawal; dual IL-17A/F blockade (bimekizumab, *JACI* 2026, `PMID:41580158` [`Inspected`]) reverses `IL7R+` `IL17F+` TRM signatures in bulk skin by Week 8; IL-23p19 blockade (guselkumab, risankizumab) yields longer drug-free remission tails (30–52 weeks median) yet still fails to prevent relapse in ~85–90% by Week 100 (`IMMhance`, `KNOCKOUT`); and Dead Sea climatotherapy vs secukinumab leaves distinct IHC/transcriptomic residual "molecular scars" in completely cleared plaques (`PMID:38892277`, `PMCID:PMC11172747` [`Inspected`]).
- **Genetics-to-Relapse Blind Spot:** Large-scale GWAS (`Open Targets MONDO_0005083`, `FINNGEN_R12_L12_PSORIASIS` N=494,941; *Nature Communications* 2025 psoriasis GWAS meta-analysis `PMID:40021644` [`Inspected`]) highlight both epithelial-intrinsic (`CARD14`, `IL36RN`, `AP1S3`, `TRAF3IP2`, `AHR`) and immune (`IL12B`, `IL23R`, `IL23A`, `TYK2`, `IFIH1`) risk loci, yet no framework connects human genetic susceptibility to post-withdrawal relapse latency across drug classes.

---

## 2. Four Sharp Discovery Questions (Options 1 to 4 — Strictly Mechanism-Neutral)

Ranked from most practical/immediately actionable (`Option 1`) to most unconventional (`Option 4`):

- **Option 1 (Most Practical — Psoriasis IL-23 Withdrawal & Residual Relapse Biomarker/Target Discovery):**
  > *Why do ~55–89% of plaque psoriasis patients who achieve complete skin clearance (PASI 100) and marked lesional CD8+ TRM reduction under high-induction or standard IL-23p19 blockade (`NCT05283135` KNOCKOUT; `NCT02672852` IMMhance) still relapse at former plaque locations within 52–100 weeks off drug while a minority (~10–15%) remain durably clear—and what cellular, molecular, or spatial tissue states measurable in resolved human skin biopsies distinguish durable drug-free remitters from eventual relapsers?*
  - *Why practical:* Direct access to `GSE305818` (>100,000-cell Week 52 post-withdrawal psoriasis skin scRNA-seq) + `GSE228421` (early IL-23 resolution scRNA-seq) + Open Targets psoriasis GWAS (`MONDO_0005083`), with straightforward IHC/multiplex IF validation in archived human FFPE skin biopsies.

- **Option 2 (High Pharma Blind Spot — Vitiligo Anti-IL-15 Clinical Failure & JAKi Withdrawal Relapse):**
  > *Why did systemic IL-15 neutralization (`NCT04338581`, AMG 714) fail to meet its primary repigmentation endpoint in human vitiligo despite robust efficacy in preclinical TRM mouse models, and what local human skin mechanisms explain why repigmented vitiligo lesions rapidly relapse in a large subset of patients after topical ruxolitinib withdrawal (`NCT04530344`, TRuE-V LTE) while remaining durably stable in others?*
  - *Why high-value:* Directly targets an active >1,000-patient pharma blind spot (`NCT07920211`, `NCT07889492`, `NCT07431177`) backed by `GSE203262` (human vitiligo suction-blister scRNA-seq), Open Targets `MONDO_0008661` genetics-vs-drug discordance, and clinical withdrawal data from `NCT04530344`.

- **Option 3 (Comparative Mechanistic — Drug-Class Divergence in Psoriasis Off-Drug Remission Durability):**
  > *Why do distinct psoriasis therapies that achieve equivalent macroscopic plaque clearance (PASI 100)—including IL-17A inhibitors, dual IL-17A/F inhibitors, IL-23p19 inhibitors, and non-biologic phototherapy/climatotherapy—produce sharply divergent post-withdrawal relapse latencies and residual transcriptomic scars in resolved skin, and what shared or modality-specific tissue states govern the rate of local plaque re-emergence after treatment cessation?*
  - *Why impactful:* Exploits natural perturbation contrasts across drug classes to separate transient symptomatic suppression from true tissue-memory erasure.

- **Option 4 (Most Unconventional — Cross-Disease Cutaneous Tissue Memory & Anatomical Set-Point in Psoriasis + Vitiligo):**
  > *Why do anatomically fixed, site-specific autoimmune skin relapses recur after therapy withdrawal across immunologically distinct cutaneous diseases (type-17 psoriasis and type-1/IFN-γ vitiligo), and how do human genetic risk architectures (`MONDO_0005083`, `MONDO_0008661`) interact with resident structural skin compartments versus immune cells to set a localized relapse threshold detectable in archived FFPE tissue?*
  - *Why unconventional:* Tests whether site-specific cutaneous "memory" reflects a conserved cross-disease tissue-architecture or stromal/epithelial/neurovascular set-point principle rather than disease-specific cytokine memory alone.

---

## 3. Starter Reading & Data Kit

### Pre-Downloaded Open-Access Full-Text PDFs (`Retrieved` into `studies/psoriasis_relapse/data/papers/`)
1. **KNOCKOUT Phase 2 High-Induction Risankizumab Withdrawal Trial (2025)** — *A randomized phase 2 clinical trial to treat moderate-to-severe plaque psoriasis patients with high-induction dosing of risankizumab.* *Nature Communications* (2025).
   - IDs: `PMID:41381642` | `PMCID:PMC12819383` | `DOI:10.1038/s41467-025-67475-0` | Trial: `NCT05283135` | License: `CC BY-NC-ND`
   - URLs: https://europepmc.org/article/PMC/PMC12819383 | https://pubmed.ncbi.nlm.nih.gov/41381642/
   - Local file: [PMC12819383/main.pdf](file:///c:/Users/karki/Desktop/discovery-scientific/studies/psoriasis_relapse/data/papers/PMC12819383/main.pdf) (`Retrieved`)
2. **Francis et al. (2024) — Longitudinal IL-23 Blockade Human Skin scRNA-seq** — *Single-cell analysis of psoriasis resolution demonstrates an inflammatory fibroblast state targeted by IL-23 blockade.* *Nature Communications* (2024).
   - IDs: `PMID:38291032` | `PMCID:PMC10828502` | `DOI:10.1038/s41467-024-44994-w` | License: `CC BY`
   - URLs: https://europepmc.org/article/PMC/PMC10828502 | https://pubmed.ncbi.nlm.nih.gov/38291032/
   - Local file: [PMC10828502/main.pdf](file:///c:/Users/karki/Desktop/discovery-scientific/studies/psoriasis_relapse/data/papers/PMC10828502/main.pdf) (`Retrieved`)
3. **Shiu et al. (2022) — Stable Human Vitiligo Suction-Blister scRNA-seq & Imaging** — *Multimodal analyses of vitiligo skin identify tissue characteristics of stable disease.* *JCI Insight* (2022).
   - IDs: `PMID:35653192` | `PMCID:PMC9310536` | `DOI:10.1172/jci.insight.154585` | License: `CC BY`
   - URLs: https://europepmc.org/article/PMC/PMC9310536 | https://pubmed.ncbi.nlm.nih.gov/35653192/
   - Local file: [PMC9310536/main.pdf](file:///c:/Users/karki/Desktop/discovery-scientific/studies/psoriasis_relapse/data/papers/PMC9310536/main.pdf) (`Retrieved`)

### Additional Verified Supporting Papers & Trial Records (`Inspected`)
- **GUIDE Trial (JAMA Dermatology 2024):** `PMID:39083288` | `PMCID:PMC11292573` | `DOI:10.1001/jamadermatol.2024.2463` | `NCT03818035` | https://pubmed.ncbi.nlm.nih.gov/39083288/
- **Single-Cell Atlas of IL-23 Inhibition in Psoriasis (Science Immunology 2024):** `PMID:38277466` | `DOI:10.1126/sciimmunol.adi2848` | https://pubmed.ncbi.nlm.nih.gov/38277466/
- **Ma et al. (2023) Spatial + scRNA-seq of Psoriasis Keratinocytes/Fibroblasts:** `PMID:37308489` | `DOI:10.1038/s41467-023-39020-4` | https://pubmed.ncbi.nlm.nih.gov/37308489/
- **Secukinumab vs Dead Sea Climatotherapy in Resolved Psoriasis (2024):** `PMID:38892277` | `PMCID:PMC11172747` | `DOI:10.3390/ijms25116086` | https://europepmc.org/article/PMC/PMC11172747
- **Xu et al. (2022) Anatomically Distinct Fibroblasts in Vitiligo (Nature):** `PMID:34912121` | `DOI:10.1038/s41586-021-04221-8` | https://pubmed.ncbi.nlm.nih.gov/34912121/
- **Bimekizumab Long-Term Durability & IL7R+ IL17F+ TRM (JACI 2026):** `PMID:41580158` | `DOI:10.1016/j.jaci.2025.12.1013` | https://pubmed.ncbi.nlm.nih.gov/41580158/
- **Psoriasis GWAS Meta-Analysis (Nature Communications 2025):** `PMID:40021644` | https://pubmed.ncbi.nlm.nih.gov/40021644/

### Verified Public Datasets & API/Portal Leads (Ready for Code-First Test #1 Reanalysis)
1. **NCBI GEO `GSE305818`** (`Discovered` — verified verbatim in retrieved `PMC12819383`): Longitudinal 10x Genomics scRNA-seq (>100,000 cells) of full-thickness human psoriasis skin biopsies at Baseline (lesional & non-lesional) and **Week 52 off-drug (36 weeks post-last risankizumab dose)** from KNOCKOUT (`NCT05283135`). URL: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE305818
2. **NCBI GEO `GSE228421`** (`Discovered` — verified verbatim in retrieved `PMC10828502` XML): Longitudinal 10x Genomics scRNA-seq of human psoriasis skin at Baseline, Day 3, and Day 14 of IL-23 blockade (risankizumab), plus integrated comparators (`GSE222840`). URL: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE228421
3. **NCBI GEO `GSE203262`** (`Discovered` — verified verbatim in retrieved `PMC9310536`): Patient-matched lesional vs non-lesional human stable vitiligo suction-blister scRNA-seq (Shiu et al. 2022). URL: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE203262
4. **Open Targets Platform & FinnGen R12 GWAS Portals** (`Inspected`):
   - Psoriasis: `MONDO_0005083` (`FINNGEN_R12_L12_PSORIASIS`, `N = 494,941`) — https://platform.opentargets.org/disease/MONDO_0005083
   - Vitiligo: `MONDO_0008661` (`FINNGEN_R12_L12_VITILIGO`, `N = 466,064`) — https://platform.opentargets.org/disease/MONDO_0008661
5. **ClinicalTrials.gov Posted Withdrawal/Failure Results** (`Inspected`):
   - `NCT05283135` (KNOCKOUT risankizumab), `NCT02672852` (IMMhance risankizumab withdrawal), `NCT04338581` (REVEAL AMG 714 anti-IL-15 vitiligo), `NCT04530344` (TRuE-V LTE ruxolitinib cream withdrawal).

---

## HUMAN WAIT GATE #1
**STOP.** Please review Options 1–4 above and select which Option (`1`, `2`, `3`, `4`, or a custom mix) you want to investigate before locking `studies/psoriasis_relapse/artifacts/round_1/target_problem.md` and launching Engine 1.

*(Data-source & credential notices: Queries used ClinicalTrials.gov API v2, Open Targets Platform, Europe PMC OA, NCBI PubMed E-utilities, and `paper-finder` PMC S3. Users remain responsible for complying with each database's terms of use and retrieved article licenses. Optional: setting `OPENALEX_API_KEY` via the plugin Accounts tab -> `openalex` and `USER_EMAIL` in `~/.env` improves future bulk paper-download throughput.)*
