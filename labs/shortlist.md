# Week 1 Target Shortlist — MOGHE galactosylation supply chain

Pick one target in Week 1 and carry it to the Week 7 capstone. Re-verify both criteria yourself — databases move.

- **A — prediction adds value:** no high-confidence experimental structure of the disease-relevant human form.
- **B — a pocket with ligands:** a defined site with at least a cognate ligand to dock.

All three targets are one pathway: SLC35A2 imports **UDP-galactose** into the Golgi; UGT8 and the B4GALTs consume it. None has a solved human structure; all dock the same cognate ligand, UDP-Gal. Accessions/ChEMBL IDs checked Sep 2026.

---

## 1. SLC35A2 — UDP-galactose transporter (the MOGHE driver)

- **UniProt** P78381 · ~396 aa · 10-TM nucleotide-sugar transporter, Golgi · ChEMBL `CHEMBL3430867`.
- **Disease:** brain somatic LoF variants define MOGHE; germline → SLC35A2-CDG. Loss starves the Golgi of UDP-Gal.
- **A:** no human structure (AlphaFold only); template = yeast Vrg4, PDB 5OGE.
- **B:** cognate substrate UDP-Gal (antiported for UMP); no drug-like actives → substrate docking, not enrichment.
- **Task:** predict the transporter, dock UDP-Gal/UMP, map LoF residues onto the pocket.

## 2. UGT8 — UDP-Gal:ceramide galactosyltransferase (the myelin arm)

- **UniProt** Q16880 · ~541 aa · GT1 / GT-B fold, ER · ChEMBL `CHEMBL4739855`.
- **Disease:** makes galactosylceramide, the main myelin glycolipid — the mechanistic effector behind the oligodendroglial phenotype (not itself a Mendelian MOGHE gene).
- **A:** no human structure (AlphaFold only).
- **B:** cognate donor UDP-Gal + acceptor ceramide; few small-molecule actives → substrate docking.
- **Task:** predict the GT-B fold, dock UDP-Gal + a ceramide fragment.

## 3. B4GALT2 / B4GALT3 — β-1,4-galactosyltransferase, brain paralog (the N-glycan arm)

- **UniProt** B4GALT2 Q9UBV7 or B4GALT3 O60512 (confirm in Week 1) · GT-A fold, Mn²⁺-dependent, Golgi.
- **Template:** B4GALT1 (P15291, ChEMBL `CHEMBL4384`) — ~19 PDBs with UDP-Gal + Mn²⁺ (e.g. 2FY7, 4EE4).
- **Disease:** terminal N-glycan galactosylation; its failure = the agalactosylated N-glycans seen in MOGHE tissue.
- **A:** B4GALT1 solved, but the brain paralogs are not — model the paralog, test AlphaFold vs template-based modelling.
- **B:** cognate UDP-Gal + Mn²⁺ + GlcNAc acceptor; B4GALT1 inhibitors seed a small docking set.
- **Task:** template-based prediction of the paralog + dock UDP-Gal and a GlcNAc acceptor.

---

## Also considered

- **AKT3** (Q9Y243) — the enrichment-capable alternative: somatic AKT3 drives HME/FCD, only ~2 AKT3 PDBs, rich ATP-competitive chemistry (`CHEMBL4816`; staurosporine ~10 nM). Take this for a full docking-and-enrichment pipeline.
- **HMGA1** (P17096) **+ MYC–MAX** (P01106/P61244) — hard-target pair (disorder + PPI) on the proliferation angle.
- **DEPDC5** (O75140) — GATOR1 mTOR brake; prediction/interface target, no druggable pocket.
- **SLC6A1** (P30531), **KCNT1** (Q5JUK3) — epilepsy genes solved by cryo-EM (2022–23); the shrinking structure gap.

## Week 1 Target Charter

For the chosen target: UniProt accession; length + domain architecture; the region lacking a structure with its AlphaFold pLDDT; the pocket; the ligand evidence (cognate substrate — UDP-Gal, plus ceramide for UGT8 or GlcNAc for the B4GALT paralog); and one sentence on the question the team will answer.
