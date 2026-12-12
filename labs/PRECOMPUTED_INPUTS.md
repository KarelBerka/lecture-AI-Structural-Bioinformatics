# Pre-computed inputs to prepare before each workshop

A 90-minute lab cannot both run a job and interpret it. Every workshop in this version therefore
ships heavy inputs already computed, and the session time goes on reading what they contain and
defending the decisions taken from them. Generating them yourself is set as the optional
extension challenge at the end of each notebook, with the commands supplied there.

Prepare these before the semester, host them where students can fetch them, and check the paths
in each notebook's setup cell match.

## Week 1 — Parse a Structure, Check the Numbers, Choose Your Target

- week1_env.yml conda lock file plus an equivalent week1_colab.ipynb, both with Biopython 1.83, PyTorch 2.x, matplotlib, mkdssp and py3Dmol already installed and importable
- structures/6lu7.cif and structures/pdb6lu7.ent, pre-fetched from RCSB and shipped in the repo, so no student downloads anything during the session
- structures/6lu7_dssp.tsv, the cached DSSP output for 6LU7 chain A, as the fallback if a local mkdssp call fails
- week1_numerics.ipynb with the synthetic data generator, the deliberately broken matmul cell and the training loop skeleton pre-written, so step 4 is reading and fixing rather than typing
- shortlist.md: five instructor-vetted candidate targets, each with UniProt accession, a note on the missing structural region, and a ChEMBL target ID with two or three named actives and their measured potencies

*Session runs 90 minutes across 6 steps.*

## Week 2 — Reading Confidence and Fixing the Project's Reference Structure

- week02/af2/demo_target_rank_00{1..5}.pdb plus demo_target_scores_rank_00{1..5}.json (per-residue plddt, NxN pae, ptm), from a ColabFold run on a precomputed MMseqs2 alignment
- week02/esmfold/demo_target_esmfold.pdb, with pLDDT already written into the B-factor column
- The identical two bundles for a second, harder target (week02/af2/target_B_*, week02/esmfold/target_B_esmfold.pdb): two domains, a long disordered tail and a shallower alignment, so every team has a model of its own to judge
- week02/reference/demo_target_exp.pdb and target_B_homolog.pdb, already fetched from the PDB, plus week02/msa/*.a3m with the recorded Neff for each target
- Lab image with TMalign, metapredict, Biopython, mmtbx (for clashscore) and py3Dmol preinstalled, so no step waits on an install or a web queue

*Session runs 90 minutes across 6 steps.*

## Week 3 — Reading ESM-2 Signals and Nominating Binding-Site Residues

- week03/esm/<target>_emb_layer33.pt: dict with 'residue' (L x 1280, CLS and EOS already stripped) and 'protein' (1280-d mean-pooled), from esm2_t33_650M_UR50D on the Week 2 frozen reference sequence
- week03/esm/<target>_emb_layer24.pt: the same two tensors read from layer 24 of the same forward pass, so the layer-choice question can be tested rather than asserted
- week03/esm/<target>_masked_marginal_full.csv: the complete L by 20 masked-marginal matrix (columns fasta_idx, wt, mut, score) from one masked forward pass per residue, wild-type cells exactly zero
- week03/esm/<target>_contacts.npy, the L x L attention-head contact probabilities, and <target>_true_contacts.npy, Ca-Ca distance under 8 A from the Week 2 reference structure
- Lab image with torch, transformers, scikit-learn, umap-learn, biotite, pandas and matplotlib preinstalled, and week02/REFERENCE.md with the frozen reference PDB and FASTA mounted read-only

*Session runs 90 minutes across 6 steps.*

## Week 4 — Judging Generated Binders: Backbones, Self-Consistency and What to Order

- week04/rfdiffusion/binder_00{0..5}.pdb: six binder backbones generated in binder mode against the Week 2 reference structure, target as chain A and designed binder as chain B, lengths sampled from 50 to 75 residues
- week04/rfdiffusion/hotspots.json and rfdiffusion_batch.log: the documented hotspot set (chain A residues 31, 54 and 58), the contig string, the seeds and the wall-clock cost of the run you are not doing
- week04/mpnn/binder_00{1,3,4}_seqs.fa: eight ProteinMPNN sequences for each of the three best backbones at sampling temperature 0.1, with per-sequence score and global_score in the FASTA headers
- week04/colabfold/*_rank_001.pdb with *_scores_rank_001.json for the top nine designed sequences, plus week04/colabfold/selfconsistency.csv holding scRMSD and mean pLDDT for every one of them
- Lab image with Biopython, DSSP, pandas, matplotlib and py3Dmol or PyMOL preinstalled, so no step waits on an install, a GPU queue or a download

*Session runs 90 minutes across 6 steps.*

## Week 5 — From Poses to One Defensible Complex: Pose Comparison, Consensus Ranking and Enrichment

- receptor_protonated.pdb and receptor.pdbqt: the Week 2 reference structure run through PDB2PQR at pH 7.4, plus p2rank_out/ and fpocket_out/pockets/ and a pocket.conf giving the Vina box centre and size
- ligands_prepared.sdf plus ligand_descriptors.csv: 12 candidate ligands with ETKDG conformers, MMFF minimisation, RDKit descriptors and ECFP4 fingerprints
- vina_poses/ and diffdock_poses/: top Vina pose and log per ligand at exhaustiveness 32 with three seeds, and 40-sample DiffDock runs with per-pose confidence values
- benchmark_docked_rescored.csv: 8 documented actives plus 40 property-matched decoys, docked into the same box and rescored with GNINA CNN and RF-Score, with labels and compound IDs

*Session runs 90 minutes across 6 steps.*

## Week 6 — Comparing Classical and ML/MM Trajectories, GBSA and a Biased Run

- week5_complex_equil.pdb plus equil_state.xml: the solvated, neutralised, NPT-equilibrated Week 5 top complex (TIP3P, 0.15 M NaCl, PME, HBonds constrained)
- classical_prod.dcd plus classical_state.csv: 500 ps NPT production, ff14SB and GAFF2 ligand, 4 fs with HMR, frames every 5 ps, speed column logged
- mlmm_prod.dcd plus mlmm_state.csv: matched 500 ps production from the same equilibrated coordinates, ligand region on mace-off23-small via MLPotential.createMixedSystem, 1 fs
- metad_prod.dcd plus metad_bias/ and metad_cv.csv: 1 ns well-tempered metadynamics on the pocket-ligand centroid distance, biasFactor 8, height 1 kJ/mol, frequency 500
- ligand.sdf plus system_notes.md recording every setting shared by the three runs, so you can verify only the potential changed

*Session runs 90 minutes across 6 steps.*

## Week 7 — Capstone Assembly: Three Panels, the Uncertainty Dossier and Peer Review

- figure_template/panels_template.py plus report.qmd: matplotlib and Quarto scaffolds with the three module panels laid out, axes, sub-panel letters and caption slots written, and every team file path marked as a SLOT to fill
- report_skeleton.md: the full report structure with the dossier table stub, the limitations prompts and the assessed ethics-section prompts already written
- peer_review_rubric.md plus rubric.json: five criteria (rigour, uncertainty handling, reproducibility, clarity, ethics) with the scoring anchors and the two-strengths, two-actions fields
- demo_artefacts/: a complete instructor artefact set for the demo target (REFERENCE.md, hotspots.csv, self_consistency_verdicts.csv, consensus_ranking.csv, week6_evidence.csv) so any missing team file can be substituted and labelled
- capstone_manifest_check.py: asserts that every required week01 to week06 file exists, names what is missing, and writes run/manifest.json

*Session runs 90 minutes across 6 steps.*
