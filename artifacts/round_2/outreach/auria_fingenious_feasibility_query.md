# Auria Biobank (Turku) / Fingenious FFPE Feasibility Query Sheet

Use this sheet to submit an initial **feasibility query** via **Fingenious** (`https://site.fingenious.fi/`) selecting **Auria Biobank (TYKS / Southwest Finland)**—and optionally **Helsinki Biobank (HUS)** or **Tampere Biobank**—to verify exact archived FFPE block counts *before* or alongside meeting a TYKS/University of Turku clinical co-PI.

> **Important Note on Cost & Eligibility (FINBB / Fingenious):** Under the Finnish Biobank Act, a formal **Tissue Access Application** requires a Principal Investigator / institutional research organization and ethics/biobank review. On Fingenious, **Simple** feasibility queries (standard ICD-10 counts) and owner-affiliated academic queries are typically free, whereas custom **Basic/Advanced** queries involving free-text pathology parsing (`beard` / `barbae`) or EHR prescription washout filters may be quoted separately (confirm fee/eligibility in the portal before submitting custom filters).

---

## 1. Study Short Title
**Spatial Mapping of Epithelial `VTCN1` (`B7-H4`), Membrane `IL-15RA`, and Perifollicular `TPSAB1+ IL-10+` Mast Cells in Archived Human Scalp and Beard Alopecia Areata FFPE Biopsies (Stage 1 Pilot)**

---

## 2. Requested Sample Type & Anatomical Specifications
- **Specimen Type:** Archived Formalin-Fixed Paraffin-Embedded (FFPE) skin punch/excisional biopsy blocks (or unstained `4–5 μm` serial sections on Superfrost Plus slides suitable for RNAscope + multiplex immunofluorescence).
- **Minimum Depth / Histologic Requirement:** Full-depth (`>= 4 mm`) skin biopsies reaching deep reticular dermis / subcutis so that pathology screening can verify **`>= 2` intact `KRT35+` anagen VI hair bulbs** per donor block.
- **Oversampling Request for Feasibility:** Screen ~30–40% above final target `n` to accommodate lesional AA bulb miniaturization (`KRT35+` attrition).

---

## 3. Target Cohorts & ICD-10 / Pathology Query Criteria

| Cohort | ICD-10 Filter | Anatomical Site | Sex / Age Criteria | Target Analyzable `n` (Feasibility Target w/ Oversampling) |
| :--- | :--- | :--- | :--- | :--- |
| **1A. Scalp AA (Lesional)** | `L63.0`, `L63.1`, `L63.2`, `L63.8`, `L63.9` | Scalp | Adults (`>= 18 yr`), any sex | `n = 15` donors (`~20–22` blocks screened) |
| **1B. Scalp AA (Paired Non-Lesional, if available)** | Same donors as Cohort 1A | Non-lesional scalp | Same donors as Cohort 1A | `n = 10` paired donors (optional subset if archived) |
| **1C. Healthy Scalp Controls** | Non-inflammatory / benign surgical excision margins (e.g., nevus/cyst margin, no alopecia/autoimmune skin disease) | Scalp | Age- (`+/- 5 yr`) and sex-matched to Cohort 1A | `n = 15` donors (`~20` blocks screened) |
| **2A. Beard AA (Alopecia Barbae / AU w/ beard)** | `L63.1`, `L63.8`, `L63.9` with free-text pathology/clinical site = `beard` / `barbae` / `cheek` / `chin` / `jawline` | Male beard area | Adult males (`>= 18 yr`) | `n = 12` donors (`~16–18` blocks screened) |
| **2B. Healthy Male Beard Controls** | Non-inflammatory / benign facial excision margins (no alopecia/scarring dermatosis) | Male beard area | Adult males, age-matched (`+/- 5 yr`) to Cohort 2A | `n = 12` donors (`~16` blocks screened) |

---

## 4. Clinical & Histopathologic Exclusion Criteria (To Flag in EHR / Pathology Metadata)
1. **Scarring Alopecia & Beard Mimics (Exclude):**
   - **Frontal fibrosing alopecia (FFA)** / lichen planopilaris (`ICD-10 L66.1`; perifollicular fibrosis or lichenoid interface dermatitis on H&E; Melián-Olivera A et al. 2025, `PMC11942993`).
   - Other cicatricial alopecias (`L66.*`), tinea barbae (`B35.0` / PAS-positive fungal hyphae), trichotillomania (`F63.3`), or secondary syphilis (`A51.3`).
2. **Recent Immunomodulatory Therapy (Washout Filter via EHR Prescription Records if Available):**
   - Exclude donors with documented systemic JAK inhibitors, systemic immunosuppressants, or intralesional triamcinolone acetonide within **`12 weeks`** prior to biopsy, or topical corticosteroids/calcineurin/JAK inhibitors at the biopsy site within **`4 weeks`** prior to biopsy.
3. **Metadata Fields Requested (De-Identified):**
   - Donor age (5-year bin), biological sex, anatomical biopsy site (scalp vs. beard), biopsy date/year (to assess FFPE RNA integrity for RNAscope), disease duration (`< 12 months` acute/subacute vs. `>= 12 months` chronic), and documented pre-biopsy AA treatments.

---

## 5. Short Feasibility Question Text (Copy-Paste into Fingenious / Auria Portal)
> *"We are planning an academic dermatopathology pilot study (in collaboration with a clinical PI) mapping epithelial `VTCN1` (`B7-H4`), membrane `IL-15RA`, and perifollicular `TPSAB1+ IL-10+` mast cells by multiplex RNAscope/IF in archived human alopecia areata FFPE biopsies. Could you please provide an initial feasibility count of unique adult donors (`>= 18 yr`) with archived FFPE skin biopsies (`>= 4 mm` depth, ideally collected within the last 5–10 years for RNAscope integrity) coded under `ICD-10 L63.*` (alopecia areata), stratified by (a) scalp site and (b) male beard/facial site, excluding scarring alopecia (`L66.*`), tinea barbae/capitis (`B35.0`), trichotillomania (`F63.3`), and secondary syphilis (`A51.3`)? We would also like to confirm availability of age/sex-matched non-inflammatory scalp and male beard FFPE control margins."*
