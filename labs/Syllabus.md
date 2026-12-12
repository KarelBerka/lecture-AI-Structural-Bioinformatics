# AI in Structural Bioinformatics — Syllabus

*A 7-week project-driven course: 90-minute lecture plus 90-minute workshop each week. Compiled from the delivered lecture decks and workshop notebooks.*

Three two-week modules plus a capstone. Each lecture runs five sections and 24 or 25 content slides in 90 minutes, opens with an ABCD warm-up question and carries two ABCD quick checks per section (eleven in all, each with an answer slide); each workshop runs six steps in 90 minutes and ships pre-computed heavy inputs so the time goes on interpretation rather than on waiting for jobs. The course delivers 170 lecture content slides, 77 ABCD questions and 42 workshop steps.


## Weekly schedule

| Wk | Module | Lecture | Workshop |
|---|---|---|---|
| 1 | M1: Structure Prediction & Confidence | Foundations: Protein Structure, ML Essentials, and Project Launch | Parse a Structure, Check the Numbers, Choose Your Target |
| 2 | M1: Structure Prediction & Confidence | Predicting Structures and Judging Whether to Trust Them | Reading Confidence and Fixing the Project's Reference Structure |
| 3 | M2: Representation & Generative Design | Protein Language Models and Learned Representations | Reading ESM-2 Signals and Nominating Binding-Site Residues |
| 4 | M2: Representation & Generative Design | Generative Design: Diffusion, Sequence Design and Biosecurity | Judging Generated Binders: Backbones, Self-Consistency and What to Order |
| 5 | M3: Docking & Simulation | Docking and Structure-Based Virtual Screening | From Poses to One Defensible Complex: Pose Comparison, Consensus Ranking and Enrichment |
| 6 | M3: Docking & Simulation | Molecular Dynamics and Machine-Learned Potentials | Comparing Classical and ML/MM Trajectories, GBSA and a Biased Run |
| 7 | Capstone | Integrative Capstone: Assembling and Defending the Pipeline | Capstone Assembly: Three Panels, the Uncertainty Dossier and Peer Review |


---

## Week 1 — Foundations: Protein Structure, ML Essentials, and Project Launch

**Module:** Module 1: Structure Prediction & Confidence  
**Sessions:** lecture 90 min (5 sections, 24 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Name the four levels of protein structure and the forces that stabilise each, with the 5-15 kcal/mol margin
2. Identify phi and psi from their four atoms and read a Ramachandran plot, including the Gly and Pro exceptions
3. Pick the right experimental method from a sample-state clue and read resolution and R-free off a PDB entry
4. Use UniProt and the PDB together to state a protein's structural coverage gap for a named region
5. Reason about tensor shapes, fix a shape error, and say what a loss, a gradient step and a training curve show
6. Recognise overfitting and the three leakage patterns, then apply both target-selection criteria in your charter

**Lecture sections**

1. Course roadmap and the project spine (4 slides, 2 quick checks)
2. Protein structure, chemistry and the Ramachandran plot (5 slides, 2 quick checks)
3. What experiment sees, and the PDB/UniProt coverage gap (5 slides, 2 quick checks)
4. ML essentials: tensors, networks, loss, and how generalisation fails (6 slides, 2 quick checks)
5. Choosing a target you can carry to the capstone (4 slides, 2 quick checks)

**Key takeaways**

- Side-chain chemistry decides burial; phi and psi decide the local backbone conformation
- Folding wins by only 5-15 kcal/mol, so many weak forces and no dominant one
- Lower resolution number is better: 1.5 A is excellent, 3.5 A is coarse, and read R-free too
- PDB says which structures exist, UniProt says what the protein does; coverage is uneven
- Proteins are tensors: L x 20, N x 3, L x L. A network is linear layers plus a nonlinearity
- Leakage beats overfitting for damage: split by homology, by scaffold and by date

**Workshop — Parse a Structure, Check the Numbers, Choose Your Target**

In ninety minutes, on a pre-built environment and a pre-fetched structure, each student parses a real mmCIF file, computes backbone dihedrals and plots their own Ramachandran diagram, assigns secondary structure with DSSP and looks at the bound ligand in the pocket, then runs three compact numerical checks in PyTorch (a shape error read and fixed, a loss curve, an overfit caught by a validation split). Each team then selects its term-long target from the instructor-vetted shortlist, verifies both mandatory criteria itself, and submits a one-page Target Charter.

*Supplied pre-computed:*

- week1_env.yml conda lock file plus an equivalent week1_colab.ipynb, both with Biopython 1.83, PyTorch 2.x, matplotlib, mkdssp and py3Dmol already installed and importable
- structures/6lu7.cif and structures/pdb6lu7.ent, pre-fetched from RCSB and shipped in the repo, so no student downloads anything during the session
- structures/6lu7_dssp.tsv, the cached DSSP output for 6LU7 chain A, as the fallback if a local mkdssp call fails
- week1_numerics.ipynb with the synthetic data generator, the deliberately broken matmul cell and the training loop skeleton pre-written, so step 4 is reading and fixing rather than typing
- shortlist.md: five instructor-vetted candidate targets, each with UniProt accession, a note on the missing structural region, and a ChEMBL target ID with two or three named actives and their measured potencies

*Steps:*

1. Two-minute environment check, then parse the pre-fetched structure
2. Backbone dihedrals and your own Ramachandran plot
3. DSSP secondary structure and one look at the pocket
4. Three numerical checks: a shape error, a loss curve, an overfit
5. Choose your target and verify both criteria yourselves
6. Write and submit the one-page Target Charter

*Deliverable:* Every student leaves with one executed notebook containing a parsed mmCIF structure, their own Ramachandran plot in which glycine scatters and proline sits near phi -60, a DSSP secondary-structure table that agrees with it, one rendered image of the ligand in its pocket, a shape error read and fixed by transpose, three loss curves showing a healthy, a divergent and a stalled run, and two MSE pairs showing an overfit on twenty points and the same model rescued by a validation split with early stopping. Every team leaves with an instructor-approved one-page Target Charter naming its term-long target, the specific residue range that lacks a high-confidence experimental structure with its AlphaFold pLDDT, and a ChEMBL or BindingDB target ID with named actives and measured potencies. That charter is the input Week 2 opens first, and the same target carries through Week 5 docking, Week 6 simulation and the Week 7 capstone.

*Extension:* Two optional take-homes, in priority order. First, confidence calibration on your own target: fetch its AlphaFold DB model, read the per-residue pLDDT out of the B-factor column, and compare it with the experimental B-factors of the closest available homologue or domain structure at structurally equivalent positions; write one paragraph on where they disagree most and what that implies for docking into that region in Week 5. Second, simulate analogue leakage yourself: generate 300 synthetic molecules in 20 series of 15, where members of a series share a base descriptor vector plus small perturbations and the target depends mostly on the base vector, then train the same MLP twice, once with a random 80/20 split over molecules and once holding out four whole series. Report both test scores, quantify the gap, and write two sentences on which number you would put in a paper and why. If you want the full geometry practice the session no longer has room for, also compute omega for every residue and count the cis-proline peptide bonds in 6LU7, and rebuild the pocket view in PyMOL or ChimeraX rather than py3Dmol.

*Tools:* Python 3.10+ via the shipped conda lock file, or the shipped Colab notebook, Biopython (Bio.PDB: MMCIFParser, PDBParser, PPBuilder, DSSP), mkdssp (pre-installed; cached DSSP output shipped as fallback), PyTorch (CPU is sufficient) and matplotlib, py3Dmol for in-notebook visualisation (PyMOL or ChimeraX optional), RCSB PDB, UniProt and ChEMBL web resources for target verification

---

## Week 2 — Predicting Structures and Judging Whether to Trust Them

**Module:** Module 1: Structure Prediction & Confidence  
**Builds on:** Week(s) 1  
**Sessions:** lecture 90 min (5 sections, 24 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Explain why contacting residues coevolve and why a coupled column pair is a 3D restraint
2. Trace AlphaFold2 from MSA to coordinates and state what the Evoformer's two-way exchange does
3. Choose between an MSA-based predictor and ESMFold for a given target and justify it
4. Read pLDDT as per-residue and PAE as pairwise confidence, and say why you must not average them
5. Decide whether a low-confidence region is real disorder, a hard fold, or a failure, and validate geometry with MolProbity
6. Choose between RMSD and TM-score and defend one fixed reference structure in writing

**Lecture sections**

1. Alignment, homology and coevolution as a distance signal (4 slides, 2 quick checks)
2. Inside AlphaFold2, and the MSA-free alternative (5 slides, 2 quick checks)
3. Reading confidence properly: pLDDT, PAE, pTM (5 slides, 2 quick checks)
4. Validation, and when low confidence is correct (5 slides, 2 quick checks)
5. Failure modes, structural comparison, and the reference structure (5 slides, 2 quick checks)

**Key takeaways**

- Coevolving MSA column pairs are 3D distance restraints; the Evoformer learns to read them both ways
- ESMFold moves the evolutionary data dependency from query time to training time, at a modest cost
- pLDDT is per-residue and PAE is pairwise; never average them into one project-level number
- Low pLDDT can be correct biology, so diagnose disorder with IUPred or metapredict before trimming
- Confidence is opinion and geometry is evidence, and a clean model can still be a wrong fold
- Your reference structure choice today sets the accuracy ceiling for Weeks 3 to 6

**Workshop — Reading Confidence and Fixing the Project's Reference Structure**

Starting from precomputed AlphaFold2/ColabFold and ESMFold predictions for two targets, read pLDDT and PAE properly, diagnose every low-confidence region against a disorder predictor, validate backbone geometry and clashes, quantify similarity with TM-align, and commit in writing to one fixed reference structure per team that Weeks 3 to 6 will consume unchanged.

*Supplied pre-computed:*

- week02/af2/demo_target_rank_00{1..5}.pdb plus demo_target_scores_rank_00{1..5}.json (per-residue plddt, NxN pae, ptm), from a ColabFold run on a precomputed MMseqs2 alignment
- week02/esmfold/demo_target_esmfold.pdb, with pLDDT already written into the B-factor column
- The identical two bundles for a second, harder target (week02/af2/target_B_*, week02/esmfold/target_B_esmfold.pdb): two domains, a long disordered tail and a shallower alignment, so every team has a model of its own to judge
- week02/reference/demo_target_exp.pdb and target_B_homolog.pdb, already fetched from the PDB, plus week02/msa/*.a3m with the recorded Neff for each target
- Lab image with TMalign, metapredict, Biopython, mmtbx (for clashscore) and py3Dmol preinstalled, so no step waits on an install or a web queue

*Steps:*

1. Load the shipped models and build the confidence table
2. Plot the pLDDT trace and the PAE matrix
3. Diagnose every low-confidence region
4. Validate geometry: Ramachandran and clashscore
5. Compare structures with TM-align
6. Build the decision matrix and commit the reference

*Deliverable:* Each team leaves with, committed under week02/: an annotated pLDDT-and-PAE figure for its target; a table of every sustained low-confidence range with its disorder score, diagnosed cause and action; Ramachandran plots and clashscores for the AlphaFold2 and ESMFold models; TM-align scores against the reference structure and between the two methods; reference_structure_decision_matrix.csv; and REFERENCE.md, a one-page structural quality assessment naming one file, one chain and one residue range as the frozen reference structure, with the residue ranges that remain unreliable listed explicitly. That file and that memo are what Weeks 3 to 6 consume unchanged.

*Extension:* Take your own full-length Week 1 target through the pipeline we did not run today: let colabfold_batch perform its own MMseqs2 search, request five models with three recycles, run ESMFold on the same sequence, then repeat all six steps of this workshop on your own output and record the wall-clock cost of each stage. Three further pieces for a strong student. First, if your target has a plausible partner, run ColabFold in multimer mode and judge the interface on ipTM and the inter-chain PAE block rather than on per-chain pLDDT. Second, generate an empirical ensemble by subsampling the MSA to 16 and 32 sequences across several seeds, compute pairwise TM-scores among the resulting models, and compare that spread against the pLDDT and PAE estimates: where they disagree is where the single static model is least honest. Third, if your reference-structure choice changes as a result, say so in writing and re-run everything downstream of it.

*Tools:* Python 3 / Jupyter notebook, pandas, numpy, matplotlib, Biopython (Bio.PDB), metapredict (IUPred2A web API is an acceptable alternative), TM-align (Zhang lab command-line binary), mmtbx.clashscore from cctbx, or the MolProbity web server if it is responsive, py3Dmol or PyMOL / ChimeraX for colouring by B-factor

---

## Week 3 — Protein Language Models and Learned Representations

**Module:** Module 2: Representation & Generative Design  
**Builds on:** Week(s) 1, 2  
**Sessions:** lecture 90 min (5 sections, 24 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Explain how self-attention lets any two residues interact in a single layer
2. State the masked-language-model objective and why it yields useful representations with no labels
3. Choose between a per-residue and a per-protein embedding, and justify the layer you took it from
4. Compute a masked-marginal score, say what a negative value means, and avoid the averaging pitfall
5. Read a predicted contact map against a solved structure and use contact degree as a burial proxy
6. Triangulate tolerance, contacts and embeddings into a shortlist, and say what the score is not

**Lecture sections**

1. Self-attention and transformers for sequences (5 slides, 2 quick checks)
2. The ESM family and masked language modelling (5 slides, 2 quick checks)
3. Per-residue and per-protein embeddings (5 slides, 2 quick checks)
4. Zero-shot variant scoring and contact prediction (5 slides, 2 quick checks)
5. Applications: homology, function, binding sites (4 slides, 2 quick checks)

**Key takeaways**

- One frozen ESM-2 yields three signals: embeddings, mutation tolerance and predicted contacts
- Masked-marginal score is log P(mutant) minus log P(wild type) at one masked position
- Never average over all 20 amino acids: that never compares the mutant with the wild type
- Pool to one vector only for whole-protein questions; site calls need per-residue vectors
- A likelihood ratio is not a stability or affinity change, and it fits no assay on your protein
- Record checkpoint, layer, pooling and scoring variant or the result is irreproducible

**Workshop — Reading ESM-2 Signals and Nominating Binding-Site Residues**

Starting from shipped ESM-2 650M embeddings, the complete masked-marginal score matrix and an attention-derived contact map for the reference sequence frozen in Week 2, read the per-residue embedding space against known secondary structure and solvent accessibility, curate and defend twelve candidate positions before seeing any score, judge the predicted contact map against the reference structure, and fuse the three signals into a ranked hotspot file, numbered in the PDB frame and headed by its method, that Week 4's generative design session conditions on.

*Supplied pre-computed:*

- week03/esm/<target>_emb_layer33.pt: dict with 'residue' (L x 1280, CLS and EOS already stripped) and 'protein' (1280-d mean-pooled), from esm2_t33_650M_UR50D on the Week 2 frozen reference sequence
- week03/esm/<target>_emb_layer24.pt: the same two tensors read from layer 24 of the same forward pass, so the layer-choice question can be tested rather than asserted
- week03/esm/<target>_masked_marginal_full.csv: the complete L by 20 masked-marginal matrix (columns fasta_idx, wt, mut, score) from one masked forward pass per residue, wild-type cells exactly zero
- week03/esm/<target>_contacts.npy, the L x L attention-head contact probabilities, and <target>_true_contacts.npy, Ca-Ca distance under 8 A from the Week 2 reference structure
- Lab image with torch, transformers, scikit-learn, umap-learn, biotite, pandas and matplotlib preinstalled, and week02/REFERENCE.md with the frozen reference PDB and FASTA mounted read-only

*Steps:*

1. Load the shipped tensors and reconcile the two index frames
2. Project the embeddings and read the map against Week 2
3. Curate twelve positions and justify each one
4. Read your twelve rows of the masked-marginal matrix
5. Judge the contact map against your Week 2 structure
6. Fuse the evidence and package the Week 4 hand-off

*Deliverable:* Each team leaves with, committed under week03/: an embedding projection figure coloured by Week 2 secondary structure and solvent accessibility, with an embedding-outlier set that has been re-checked at layer 24; a curated_positions.csv of twelve positions each carrying a written reason, plus the percentile that says whether that curation beat random position sets; a 12 by 20 mutation heatmap with every wild-type cell verified at zero; a contact-map comparison figure and the precision at the top L/5 long-range predicted contacts against their own frozen reference structure; and hotspots.csv with SITES.md, five to eight residues ranked on mutational intolerance and contact degree, each labelled fix, diversify or hotspot, numbered in the PDB frame of week02/REFERENCE.md and headed by checkpoint, layer, pooling and scoring variant. That file is the conditioning input for Week 4's generative design session.

*Extension:* Three pieces that no longer fit in the session. First, run the model yourself: load esm2_t33_650M_UR50D on a GPU, extract per-residue and per-protein embeddings for your own sequence rather than the shipped reference, run the full masked scan, reproduce the shipped tensors and matrix to floating-point tolerance, and record the wall-clock cost of each stage. Then repeat at layer 24 and at the 150M checkpoint and report whether your shortlist reorders; if it does, name the claim in your report that depended on the layer. Second, implement wild-type-marginal scoring in a single unmasked forward pass over the whole chain, correlate it with the masked-marginal scores at your twelve positions by Spearman, and argue when the cheap variant is good enough, referencing Meier et al. 2021. Third, fit a logistic probe on the frozen per-residue embeddings for catalytic-residue prediction using labels from another family, split by protein rather than by residue, and check whether it independently recovers any of your nominated hotspots.

*Tools:* Python 3 / Jupyter notebook, PyTorch (loading shipped tensors only; no model is instantiated in the session), numpy, pandas, matplotlib, scikit-learn (PCA), umap-learn, biotite (reference PDB, secondary structure, SASA) or Biopython plus DSSP, HuggingFace Transformers, for the extension challenge only

---

## Week 4 — Generative Design: Diffusion, Sequence Design and Biosecurity

**Module:** Module 2: Representation & Generative Design  
**Builds on:** Week(s) 2, 3  
**Sessions:** lecture 90 min (5 sections, 24 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Say why diffusion displaced VAEs and GANs for backbone generation, on training, diversity and conditioning
2. Explain why backbones diffuse as SE(3) rigid frames and what the denoiser inherits from RoseTTAFold
3. Read and write an RFdiffusion contig map and hotspot specification for a binder against a fixed target
4. Choose the conditioning mode that matches a design goal and say why none of them requires retraining
5. Score a design on scRMSD and pLDDT, apply the 2 Angstrom and 80 thresholds, and decide what is worth ordering
6. Apply DNA-synthesis screening thinking to your own designs and say why homology screening cannot see them

**Lecture sections**

1. Generative models: VAEs, GANs, diffusion (4 slides, 2 quick checks)
2. Diffusion on protein backbones (4 slides, 2 quick checks)
3. RFdiffusion: conditioning, and what each mode delivers (5 slides, 2 quick checks)
4. The design-to-validation loop and self-consistency (5 slides, 2 quick checks)
5. Biosecurity, dual use and deciding what to make (6 slides, 2 quick checks)

**Key takeaways**

- Diffusion beat GANs on stable training, sample diversity and cheap inference-time conditioning
- Backbones diffuse as SE(3) rigid frames, and the denoiser is a fine-tuned RoseTTAFold
- All conditioning is inference-time: contigs, hotspots, symmetry, partial diffusion, no retraining
- A design is a hypothesis until an independent refold agrees: scRMSD under 2 A and pLDDT above 80
- In-silico pass rates overstate wet-lab success roughly tenfold, so report ranked hypotheses
- Homology screening cannot see de novo designs, which is why the Common Mechanism exists

**Workshop — Judging Generated Binders: Backbones, Self-Consistency and What to Order**

Starting from six shipped RFdiffusion binder backbones generated against the frozen Week 2 reference structure with a documented hotspot set, plus ProteinMPNN sequences for the best three and ColabFold monomer refolds with their scRMSD and pLDDT values, judge the backbones on interface contacts and geometry, read the self-consistency table against the field's thresholds, commit in writing to the one design your team would pay to have synthesised, and complete the assessed biosecurity screening reflection on those sequences before leaving the room.

*Supplied pre-computed:*

- week04/rfdiffusion/binder_00{0..5}.pdb: six binder backbones generated in binder mode against the Week 2 reference structure, target as chain A and designed binder as chain B, lengths sampled from 50 to 75 residues
- week04/rfdiffusion/hotspots.json and rfdiffusion_batch.log: the documented hotspot set (chain A residues 31, 54 and 58), the contig string, the seeds and the wall-clock cost of the run you are not doing
- week04/mpnn/binder_00{1,3,4}_seqs.fa: eight ProteinMPNN sequences for each of the three best backbones at sampling temperature 0.1, with per-sequence score and global_score in the FASTA headers
- week04/colabfold/*_rank_001.pdb with *_scores_rank_001.json for the top nine designed sequences, plus week04/colabfold/selfconsistency.csv holding scRMSD and mean pLDDT for every one of them
- Lab image with Biopython, DSSP, pandas, matplotlib and py3Dmol or PyMOL preinstalled, so no step waits on an install, a GPU queue or a download

*Steps:*

1. Audit the shipped hotspot set against your own nominated residues
2. Judge the six backbones and shortlist three
3. Read the ProteinMPNN sequences for the shortlist
4. Read the self-consistency table, and verify one number yourself
5. Decide which design would be worth ordering
6. Biosecurity screening reflection, written in the room

*Deliverable:* Each team leaves with, committed under week04/: backbone_judgement.csv scoring all six shipped backbones on hotspot contacts, secondary structure, packing and clashes, with the three-backbone shortlist and the reason each rejected backbone was rejected; mpnn_sequences.csv for the twenty-four designed sequences with their ProteinMPNN scores, composition and charge; a reproduced scRMSD value and selfconsistency.png showing all nine designs against the 2 Angstrom and pLDDT 80 thresholds with a pass column; ORDER.md naming the single design the team would pay to synthesise, with its four numbers, its weakest line of evidence and the two things still unmeasured; and a submitted biosecurity screening reflection per student or pair. The named design and its evidence become the design chapter of the Week 7 capstone, and the documented hotspot set and target patch carry into the Week 5 docking work on the same target.

*Extension:* Run the generation we shipped rather than reading it. Take the hotspot residues your own team nominated in Week 3, write the contig map yourself, and launch RFdiffusion binder mode against your frozen Week 2 reference structure with inference.num_designs=20, then ProteinMPNN at temperature 0.1 with eight sequences per shortlisted backbone, then colabfold_batch monomer refolds of the survivors. Record the wall-clock cost of every stage and compare your pass rate at scRMSD under 2 Angstroms and pLDDT above 80 against the shipped set, then say in writing whether your hotspot choice or ours produced better designs and how you can tell. Two further pieces for a strong student. First, for your single best design run one AlphaFold2-Multimer complex prediction on a paired binder-target FASTA and judge it on ipTM and the cross-chain PAE block rather than on monomer self-consistency, then say what the complex check revealed that the monomer check could not. Second, rerun generation with inference.symmetry='C3' to design a symmetric homo-oligomer instead of a binder, and compare the diversity and quality of the backbones to the binder run.

*Tools:* Python 3 / Jupyter notebook, pandas, numpy, matplotlib, Biopython (Bio.PDB, ShrakeRupley, DSSP, NeighborSearch, Superimposer), py3Dmol or PyMOL / ChimeraX for looking at backbones against the target, RFdiffusion, ProteinMPNN and ColabFold, read from the shipped logs today and run only in the extension

---

## Week 5 — Docking and Structure-Based Virtual Screening

**Module:** Module 3: Docking & Simulation  
**Builds on:** Week(s) 2, 3  
**Sessions:** lecture 90 min (5 sections, 25 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Trace the structure-based pipeline from a prepared structure to a ranked, defensible hit list
2. Read Fpocket and P2Rank output together and treat druggability as a spectrum, not a label
3. Set a Vina box from a detected pocket and outline the terms the Vina score sums
4. Say what a DiffDock confidence score is, what it is not, and why it is not an affinity
5. Explain why posing is largely solved while scoring is not, and use scores only to rank
6. Build a consensus rank over different feature representations and pick a metric your benchmark supports

**Lecture sections**

1. The Structure-Based Pipeline and Pocket Detection (6 slides, 2 quick checks)
2. Molecular Representations and Classical Docking (5 slides, 2 quick checks)
3. Deep-Learning Docking: DiffDock and EquiBind (4 slides, 2 quick checks)
4. Why Scoring Is the Hard Part, and the Scoring Landscape (5 slides, 2 quick checks)
5. Benchmarks, Consensus Scoring and Enrichment (5 slides, 2 quick checks)

**Key takeaways**

- Docking quality is capped by preparation: loops, protonation, waters, charges and the box
- Fpocket and P2Rank rank sites two different ways; druggability is a spectrum, not a label
- Posing is largely solved, scoring is not, so a docking score ranks and never measures affinity
- DiffDock confidence estimates pose correctness; Vina kcal/mol estimates affinity: never compare
- Consensus over genuinely different feature representations beats trusting the best single score
- EF at 1 per cent of 48 compounds has two possible values: report ROC-AUC with a bootstrap interval

**Workshop — From Poses to One Defensible Complex: Pose Comparison, Consensus Ranking and Enrichment**

Working from precomputed inputs, judge the shipped pocket against your Week 1 dossier, compare the Vina and DiffDock poses for your ligand set, build a rank-average consensus over three independent scoring representations, evaluate enrichment on the team's 48-compound benchmark with a metric that benchmark can support, and select and document one receptor-ligand complex for the Week 6 molecular dynamics workshop.

*Supplied pre-computed:*

- receptor_protonated.pdb and receptor.pdbqt: the Week 2 reference structure run through PDB2PQR at pH 7.4, plus p2rank_out/ and fpocket_out/pockets/ and a pocket.conf giving the Vina box centre and size
- ligands_prepared.sdf plus ligand_descriptors.csv: 12 candidate ligands with ETKDG conformers, MMFF minimisation, RDKit descriptors and ECFP4 fingerprints
- vina_poses/ and diffdock_poses/: top Vina pose and log per ligand at exhaustiveness 32 with three seeds, and 40-sample DiffDock runs with per-pose confidence values
- benchmark_docked_rescored.csv: 8 documented actives plus 40 property-matched decoys, docked into the same box and rescored with GNINA CNN and RF-Score, with labels and compound IDs

*Steps:*

1. Audit the shipped pocket and box
2. Compare Vina and DiffDock poses
3. Build the consensus ranking
4. Evaluate enrichment with a metric the benchmark supports
5. Select and document the complex Week 6 will simulate
6. Write the run manifest and the risk statement

*Deliverable:* Each team leaves with pose_comparison.csv (Vina versus DiffDock RMSD, score and confidence per ligand with an agreement verdict), consensus_ranking.csv (rank-average consensus over Vina, GNINA CNN and RF-Score for 48 benchmark compounds plus 12 candidates), an enrichment report giving ROC-AUC with a bootstrap interval plus EF at 10 per cent and actives-in-top-10 together with the written reason EF at 1 per cent was not reported, and week6_handoff/ containing one selected receptor-ligand complex, the candidate shortlist, a multi-metric written justification and run_manifest.json. That handoff directory is the input to the Week 6 molecular dynamics workshop.

*Extension:* Reproduce every precomputed input from scratch, which is the substantive work the 90 minutes could not hold: protonate the Week 2 structure with PDB2PQR at pH 7.4 and convert to PDBQT, run P2Rank and Fpocket and derive pocket.conf yourself, prepare the ligand set in RDKit with ETKDG conformers, descriptors and ECFP4 fingerprints, dock with Vina at exhaustiveness 8 and 32 over three seeds and quantify the spread, run DiffDock with 40 samples per complex, then assemble the benchmark yourself by pulling actives from ChEMBL or BindingDB and generating property-matched decoys with DecoyFinder or the DUD-E service, and rescore with GNINA in score-only mode and with RF-Score via ODDT. Then push past the session: enlarge the benchmark past 100 compounds and check whether EF at 1 per cent becomes reportable, implement BEDROC with alpha 20 and ask whether early recognition changes which method looks best, compare Z-score and voting consensus schemes against rank averaging, and for the Week 4 designed binder predict the target-binder complex with ColabFold in AlphaFold-Multimer mode and evaluate it by counting interface heavy-atom contacts under 5 angstroms, never with Vina or DiffDock.

*Tools:* RDKit, pandas, scikit-learn, NumPy, PyMOL or ChimeraX, Biopython, AutoDock Vina (inspection only), GNINA and RF-Score outputs via ODDT (inspection only)

---

## Week 6 — Molecular Dynamics and Machine-Learned Potentials

**Module:** Module 3: Docking & Simulation  
**Builds on:** Week(s) 5  
**Sessions:** lecture 90 min (5 sections, 25 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Explain why a docked or predicted structure is a hypothesis and what an ensemble adds
2. Write the classical potential energy function and say what an ML potential replaces
3. Explain equivariant ML potentials and set up a hybrid ML/MM run on a solvated complex
4. Separate the sampling problem from the accuracy problem and match each to its tool
5. Read a metadynamics free-energy surface and say what a badly chosen CV hides
6. Compute an end-point GBSA score and state its caveats before the number is quoted

**Lecture sections**

1. From Static Structures to Ensembles (5 slides, 2 quick checks)
2. The Potential Energy Function and Its Limits (5 slides, 2 quick checks)
3. Machine-Learned Interatomic Potentials (5 slides, 2 quick checks)
4. The Sampling Problem and Enhanced Sampling (6 slides, 2 quick checks)
5. Binding Free Energy, Uncertainty and Trust (4 slides, 2 quick checks)

**Key takeaways**

- A docked pose is a hypothesis; MD turns it into a Boltzmann-weighted ensemble
- Classical U(r) is springs, cosines, Lennard-Jones and Coulomb on fixed charges
- ff14SB protein terms are strong; GAFF2 and AM1-BCC ligand parameters are the weak link
- An MLIP learns E from QM data and takes forces as -dE/dr; equivariance buys data efficiency
- Sampling and accuracy are different failures: bias fixes coverage, MLIPs fix forces
- A GBSA number ranks analogues under identical settings; alone it is not an affinity

**Workshop — Comparing Classical and ML/MM Trajectories, GBSA and a Biased Run**

Working entirely from pre-computed OpenMM output for the Week 5 top-ranked protein-ligand complex, compare a classical AMBER ff14SB/GAFF2 production run against a matched hybrid ML/MM run in which the ligand sits on MACE-OFF23 or ANI-2x, quantify stability with RMSD, RMSF and contact persistence, compute an OpenMM-native GBSA end-point binding free energy with a block-averaged error, read the free-energy surface from a short well-tempered metadynamics run, and leave with a trust-graded evidence table for the capstone. No simulation is launched during the session; generating every shipped file is the extension challenge, with the exact commands provided.

*Supplied pre-computed:*

- week5_complex_equil.pdb plus equil_state.xml: the solvated, neutralised, NPT-equilibrated Week 5 top complex (TIP3P, 0.15 M NaCl, PME, HBonds constrained)
- classical_prod.dcd plus classical_state.csv: 500 ps NPT production, ff14SB and GAFF2 ligand, 4 fs with HMR, frames every 5 ps, speed column logged
- mlmm_prod.dcd plus mlmm_state.csv: matched 500 ps production from the same equilibrated coordinates, ligand region on mace-off23-small via MLPotential.createMixedSystem, 1 fs
- metad_prod.dcd plus metad_bias/ and metad_cv.csv: 1 ns well-tempered metadynamics on the pocket-ligand centroid distance, biasFactor 8, height 1 kJ/mol, frequency 500
- ligand.sdf plus system_notes.md recording every setting shared by the three runs, so you can verify only the potential changed

*Steps:*

1. Load the shipped runs and verify one variable changed
2. Stability metrics: RMSD, RMSF and pocket residues
3. Did the potential change the answer?
4. OpenMM-native GBSA end-point free energy
5. Read the metadynamics free-energy surface
6. Write the caveats and grade the evidence

*Deliverable:* Each team leaves with a single notebook and a week6_evidence.csv containing: matched stability profiles for the Week 5 top complex under a classical AMBER/GAFF2 potential and a MACE-OFF hybrid ML/MM potential, with plateau RMSD, pocket RMSF, contact occupancies and ns/day for both; a written verdict on whether the potential changed any reportable conclusion or only the cost, including an explicit judgement about whether the ligand chemistry lies inside the ML potential's training domain; an OpenMM-native GBSA end-point binding free energy with a block-averaged standard error and its caveat paragraph written before the number; a plot of the metadynamics free-energy surface against the CV range explored by unbiased dynamics, with a stated refusal to quote a barrier height from 1 ns of bias; and a trust-graded evidence table whose binder row is explicitly empty and explained. That table is the input the Week 7 capstone quotes from.

*Extension:* Generate every shipped file yourself, in this order. (1) Build and equilibrate: PDBFixer on the Week 5 complex, register a GAFFTemplateGenerator or SMIRNOFFTemplateGenerator for ligand.sdf on a ForceField('amber14-all.xml','amber14/tip3p.xml'), Modeller.addSolvent(padding=1.0*nanometer, ionicStrength=0.15*molar), createSystem(nonbondedMethod=PME, nonbondedCutoff=1.0*nanometer, constraints=HBonds, hydrogenMass=3*amu), minimizeEnergy(), 50 ps NVT with restraints on the solute, then 100 ps NPT with MonteCarloBarostat(1*bar, 300*kelvin, 25). (2) Classical production: LangevinMiddleIntegrator(300*kelvin, 1/picosecond, 4*femtoseconds), 125000 steps, DCDReporter every 1250 steps, StateDataReporter with speed=True. (3) Hybrid ML/MM: lig=[a.index for a in top.atoms() if a.residue.name=='LIG']; mixed=MLPotential('mace-off23-small').createMixedSystem(top, mm_system, lig); rerun from the same equilibrated state with a 1 fs timestep and 500000 steps. (4) Metadynamics: wrap a CustomCentroidBondForce('distance(g1,g2)') on pocket and ligand groups in a BiasVariable(minValue=0.2*nm, maxValue=1.6*nm, biasWidth=0.05*nm), then Metadynamics(system, [bv], 300*kelvin, biasFactor=8.0, height=1.0*kilojoule_per_mole, frequency=500, biasDir='./bias') and meta.step(simulation, 500000). Then push further: repeat the hybrid run with the ML region extended to every residue with an atom within 5 Angstrom of the ligand and report what the larger region costs in ns/day and changes in ligand RMSD; stack the two ML routes by handing the mixed System to the same Metadynamics object and compare the surface with the classical one; and, if your team has a Week 4 binder-target complex, run the classical pipeline on it to create the dynamics evidence that row of your table currently lacks.

*Tools:* OpenMM (openmm, openmm.app, openmm.app.metadynamics) for GBSA rescoring and bias reading, openmm-ml (openmmml.MLPotential) for the extension challenge only, MDAnalysis (Universe, rms.RMSD, rms.RMSF, atom selections, contact analysis), mdtraj (optional cross-check of trajectory I/O), numpy, pandas, matplotlib

---

## Week 7 — Integrative Capstone: Assembling and Defending the Pipeline

**Module:** Capstone  
**Builds on:** Week(s) 1, 2, 3, 4, 5, 6  
**Sessions:** lecture 90 min (5 sections, 24 content slides, 11 ABCD questions) · workshop 90 min

**Learning outcomes** — by the end of the week a student can:

1. Trace how each module's output became the next module's input in your own project, loops included
2. Build a stage-by-stage confidence dossier instead of quoting one final number
3. Pin versions, log seeds and snapshot databases so a peer can regenerate your headline figure
4. Name which benchmark a quoted number came from and what that benchmark does not test
5. Explain dual-use risk in your own generative design and say which guardrails would catch a retargeting
6. Place your capstone inside multimodal all-atom models and name one open problem worth a thesis

**Lecture sections**

1. From Sequence to System: Reconnecting the Three Modules (5 slides, 2 quick checks)
2. Uncertainty Propagation Across Pipeline Stages (5 slides, 2 quick checks)
3. Reproducibility and Benchmarking in Practice (5 slides, 2 quick checks)
4. Ethics and Biosecurity of AI-Driven Design (5 slides, 2 quick checks)
5. Assembling and Defending Your Own Pipeline (4 slides, 2 quick checks)

**Key takeaways**

- The pipeline is a graph with feedback loops; every stage inherits the errors of the one before it
- Confidence compounds multiplicatively, so the honest headline names your weakest link
- Report a stage-by-stage dossier plus one robustness check with seeds or duplicate runs
- Pin versions, log seeds, snapshot databases: a peer must regenerate your figure, and it is graded
- Generative design is dual-use; benign targets only, and report concerns rather than probing them
- Success is attrition avoided, not benchmark AUC, in industry and in your own report

**Workshop — Capstone Assembly: Three Panels, the Uncertainty Dossier and Peer Review**

Consolidate six weeks of your own artefacts into one capstone repository, fill the shipped three-panel figure template with them, compose and caption the graphical abstract, write the uncertainty dossier that composes the stage confidences into one honest headline claim, test the reproducibility contract by regenerating another team's panel from their repository alone, and complete the assessed peer-review exchange. No figure is designed from scratch and no long job is launched: the layout, the report skeleton and the rubric are shipped, and polishing the panels and writing the report are the take-home extension.

*Supplied pre-computed:*

- figure_template/panels_template.py plus report.qmd: matplotlib and Quarto scaffolds with the three module panels laid out, axes, sub-panel letters and caption slots written, and every team file path marked as a SLOT to fill
- report_skeleton.md: the full report structure with the dossier table stub, the limitations prompts and the assessed ethics-section prompts already written
- peer_review_rubric.md plus rubric.json: five criteria (rigour, uncertainty handling, reproducibility, clarity, ethics) with the scoring anchors and the two-strengths, two-actions fields
- demo_artefacts/: a complete instructor artefact set for the demo target (REFERENCE.md, hotspots.csv, self_consistency_verdicts.csv, consensus_ranking.csv, week6_evidence.csv) so any missing team file can be substituted and labelled
- capstone_manifest_check.py: asserts that every required week01 to week06 file exists, names what is missing, and writes run/manifest.json

*Steps:*

1. Consolidate six weeks into one capstone tree
2. Drop your artefacts into the three panel slots
3. Compose and caption the graphical abstract
4. Write the uncertainty dossier across the stages
5. Regenerate a neighbour team's panel
6. Peer-review exchange and five-minute defence

*Deliverable:* Each team leaves with capstone/ containing: run/manifest.json, run/seeds.json and run/capstone_lock.txt, with any artefact substituted from the demo bundle explicitly labelled and the MSA snapshot named; three filled panels, one per module, generated from the shipped template using the team's own week02 to week06 files, with the binder dynamics sub-axis explicitly hatched as not measured; graphical_abstract.png with a 40 to 60 word caption that quotes no number the dossier later qualifies, checked for legibility at 25 percent zoom; report/uncertainty_dossier.csv with one row per stage giving metric, value, rescaled confidence, justification and what the metric is silent about, plus the joint product, the named weakest link, the correlated-error note and the single cheapest check that would raise the joint number; report/REPRO_NOTES.md recording whether another team's panel regenerated from their repository alone; and both peer reviews, given and received, on the five-criterion rubric with two strengths and two actionable comments each, plus revision_notes.md from the live instructor Q and A. Those files are the evidence base and the argument; the report itself is written from report_skeleton.md as the take-home extension.

*Extension:* Four pieces, in the order a strong capstone would do them. First, write the report: fill report_skeleton.md from your dossier and panels, then render it with Quarto so the figures are regenerated by the render rather than pasted, and make the ethics section specific, naming your own capability class, what an adversarial retargeting of your exact pipeline would change at the level of inputs, which of the four guardrails would and would not catch it, and what you deliberately did not attempt. Second, polish the panels to publication quality: replace the template's defaults with a colour-blind-safe palette, unify fonts and tick densities across the three panels, set every sub-panel to the same physical width, and add per-panel captions that stand alone. Third, automate the dossier: write a function that ingests the pLDDT and PAE JSON, the design scores, the docking score distribution and the RMSD or free-energy standard errors, returns a rescaled confidence and a traffic-light grade per stage plus the compounded estimate, then use it to re-rank your top three candidates and state in the report whether the re-ranking changes your conclusion. Fourth, close the reproducibility loop properly: clone your own repository into an empty directory, rebuild the environment from capstone_lock.txt or a container you build yourself, regenerate the graphical abstract end to end, and record every difference you observe and its cause, including any that is genuine GPU nondeterminism.

*Tools:* python 3.11 with matplotlib (gridspec, image), pandas and numpy, the shipped figure_template package (panels_template.py, report.qmd), Quarto or nbconvert for rendering the report skeleton (extension only), pymol2, optional, only for the pre-wired cartoon render helper in panel A, git plus conda for the lockfile, seeds file and cross-team regeneration check

