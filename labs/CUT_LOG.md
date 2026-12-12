# What the 7-week version cuts, and why

This course also exists as a 10-week version with 120-minute lectures and 120 to 170 minute
workshops. Compressing it to seven 90-minute lectures removes roughly half the contact time, so
material was dropped rather than merely rearranged. This file records every deliberate cut, so
that nobody has to reverse-engineer the decision later, and so that a colleague teaching the
longer version can see exactly what the two differ by.

The ordering principle throughout was: protect the decisions students must be able to make, then
the confidence and limitation content, then the project spine. Sacrifice history and lineage
detail, second-order architecture internals, benchmark-suite specifics, and anything the workshop
no longer touches.

## Week 1 — Foundations: Protein Structure, ML Essentials, and Project Launch

*Built from old Week 1 (Foundations), old Week 0 (Primer).*

- Retired Week 0 as a self-study week: only shapes and shape errors, one nonlinearity, loss and gradient descent, overfitting and the three leaks survive, in section 4's six slides.
- Dropped the primer's learning-type taxonomy, linear and logistic regression build-up, backprop slide and parameter counting; backprop is now one sentence in the loss slide's notes.
- Dropped the embedding, cosine-similarity, latent-space and attention-preview slides from both sources; Week 3 teaches these from scratch, so only a one-hot versus embedding pointer remains.
- Merged the tertiary-versus-quaternary and Gly-versus-Pro slides into the four-levels and Ramachandran slides; the biological-assembly chain-count warning moved into the four-levels notes.
- Dropped the Mol*/PyMOL/SecStrAnnotator viewer tour and the standalone worked-example slide; visualisation is now one py3Dmol cell, and the one-hot lookup argument lives in the network slide's notes.
- Workshop: 15-minute environment build replaced by a 2-minute check on a shipped conda lock file and Colab notebook, with 6LU7 pre-fetched and DSSP output cached, which frees about 20 minutes.
- Workshop: the standalone PyTorch one-hot warm-up and the primer notebook's eight steps compress into step 4's three numerical checks on a pre-written notebook.
- Workshop: the AlphaFold pLDDT versus B-factor comparison and the analogue-leakage simulation move to the extension challenge; omega and cis-proline counting go with them.

## Week 2 — Predicting Structures and Judging Whether to Trust Them

*Built from old Week 2 (Prediction), old Week 3 (Confidence).*

- Cut the five-slide prediction-history section (comparative modelling, threading, ab initio, CASP timeline, CASP14 callouts) to one bracket_map slide; CASP14 numbers survive in notes.
- Cut the alignment primer's Needleman-Wunsch versus Smith-Waterman, BLOSUM log-odds panel and hand-scored 7-mer slides into the notes of one homology slide; Durbin et al. stays as background reading.
- Dropped the DCA Potts-model slide and the coevolution contact-map slide; transitive coupling and the pre-2020 contacts-to-restraints pipeline now live in the coevolution slide's notes.
- Cut the six-slide paradigm comparison (RoseTTAFold three tracks, head-to-head table, 2x2 decision rule, checkpoint, AlphaFold2 genealogy tree, target-difficulty gauges) to one table_grid slide.
- Dropped the AlphaFold-Multimer section except ipTM: paired MSAs, the ranking-score worked example, the over-claiming checklist and the co-folding Venn compress into the pTM slide's notes.
- Dropped Foldseek, AlphaFind, Foldcomp and the CASP-metrics timeline; pairwise TM-align is all the workshop and the project spine need, so database-scale structure search is not taught.
- Workshop no longer runs any prediction. ColabFold and ESMFold outputs are shipped for two targets; live MMseqs2 search and both prediction runs move to the extension challenge.
- Dropped the MSA-subsampling and AF2-Cluster slide; the technique is named in the single-conformation slide's notes and set as the ensemble part of the extension challenge.

## Week 3 — Protein Language Models and Learned Representations

*Built from old Week 4 (PLMs).*

- Cut the five-slide scaling section to one checkpoint-and-cost table; the ESM-1 to ESM-3 timeline, the log-linear scaling curve and the ESM-3 modality Venn survive only in its notes.
- Dropped the encoder-stack slide and the autoregressive-versus-encoder table; transformer internals beyond attention are now notes on the merged bidirectional-stack slide.
- Dropped the coevolution-without-an-MSA slide and its msa_coevolution figure, since Week 2 already teaches coevolution; the distillation argument moved into the contact-prediction notes.
- Dropped the four-families variant-predictor slide; ESM-1v, DeepSequence and AlphaMissense are named in the notes of the constraint-is-not-thermodynamics slide.
- Applications cut to remote homology and binding-site nomination: Foldseek and AlphaFind are gone, and the linear-probe slide survives as notes on the triangulation slide.
- Dropped the synthesis section's three-signals recap and the CSV hand-off slide; the recap is now the workshop bridge and the hand-off is folded into the shortlist slide and step 6.
- Workshop runs no inference: embeddings at two layers, the full L by 20 score matrix and both contact maps are shipped, so 8 steps become 6 and setup and extraction disappear.
- Dropped the workshop's own ESM-2 run on the team's sequence and the whole-chain wild-type-marginal scan; both are the extension challenge, along with the frozen-embedding probe.

## Week 4 — Generative Design: Diffusion, Sequence Design and Biosecurity

*Built from old Week 5 (Generative design).*

- Cut the VAE ELBO slide and the GAN minimax slide into one table_grid slide; the reparameterisation trick and mode collapse now live in that slide's notes.
- Dropped the x0-prediction-and-re-noising equation slide; RFdiffusion's reverse-step parameterisation is now a paragraph of the inference-loop notes.
- Dropped the design-tool landscape bracket_map and the LigandMPNN slide; the three-box taxonomy and the empty-pocket failure sit in the ProteinMPNN notes.
- Merged motif scaffolding and symmetric assembly into one compare_columns slide; binders keep their own slide because the workshop judges designed binders.
- Dropped the standalone validated-binder statistics slide; the picomolar affinities and validated target classes from Watson et al. 2023 move to the binder-mode notes.
- Dropped the genealogy tree of design lineages; BindCraft and BoltzDesign1 are named in the pass-rate notes as the routes with higher hit rates than ours.
- Dropped the conditioning-mode checkpoint quiz; the surviving checkpoint is the scRMSD-versus-pLDDT one that the workshop's ordering decision depends on.
- Workshop runs neither RFdiffusion nor ColabFold: backbones, sequences and refolds are shipped, live batch and overnight job are gone, and generating your own is the extension.

## Week 5 — Docking and Structure-Based Virtual Screening

*Built from old Week 6 (Docking), old Week 7 (Virtual screening).*

- Dropped the CASF-2016 and DUD-E benchmark-suite section to one slide keeping only the decoy artefact; enrichment is now taught solely on the team's own 48-compound benchmark.
- Cut the screening-at-scale material: production funnel, RDKit curation pipeline, curation-error stack and the ligand-efficiency worked example, which survives as two sentences of notes.
- Cut the case-study section, the success timeline and the PDBbind kinase/protease skew gauge; the applicability-domain lesson is folded into the ML-scoring and benchmark notes.
- EquiBind reduced to one compare-columns column plus notes; its keypoint-regression pipeline slide and the SE(3)-equivariance equation slide are gone, with equivariance kept in notes.
- Dropped the protein-binder track entirely: two_body_interface, the contact-count code slide and AlphaFold-Multimer are now extension-challenge only, since 90 minutes holds one track.
- Molecular representations cut from four slides to two: kept the representation table and ECFP4 with Tanimoto; SMILES parsing and the Rule-of-Five funnel remain only in notes.
- Cut the partial-charge slide (ACC2, alphaCharges), the exhaustiveness box plot and the three checkpoint quiz slides; charges and exhaustiveness became paragraphs in the docking notes.
- Workshop cut from 17 source steps to 6: protonation, pocket detection, ligand prep, Vina, DiffDock, benchmark assembly and both rescorings are shipped precomputed or moved to the extension.

## Week 6 — Molecular Dynamics and Machine-Learned Potentials

*Built from old Week 8 (MD foundations), old Week 9 (ML sampling).*

- Boltzmann generators cut from 3 slides to a bullet and notes: the flow Jacobian and importance-weight algebra go, since neither is production practice for a solvated complex.
- Learned CVs cut from 2 slides to bullets on the bad-CV slide; the VAMPnet slowness versus autoencoder variance distinction survives because it is the actionable part.
- MSM section cut from 6 slides to 1: TICA scatter, CK-test equation and two checkpoints go, but the warning that a toy MSM on a short run is a demo not a model is kept verbatim.
- Thermostat and barostat menagerie compressed to one OpenMM NPT code slide; Andersen, Nose-Hoover, Parrinello-Rahman and the NVE/NVT/NPT table now live in speaker notes only.
- MLFF case-study section (5 slides) folded into speaker notes on the hybrid ML/MM and stacking slides; replica exchange keeps one note, as the workshop only runs metadynamics.
- Industry trust-and-validation section (5 slides) folded into the free-energy caveats: three questions, UQ routes and the ligand-binder asymmetry survive as notes on two slides.
- Dropped the MLIP genealogy tree, the active-learning cycle and three checkpoint quizzes; training-distribution dependence survives as bullets on the model-comparison slide.
- Workshop: system building, solvation, minimisation, equilibration and all three production runs are shipped precomputed; running them is the extension challenge with exact commands.

## Week 7 — Integrative Capstone: Assembling and Defending the Pipeline

*Built from old Week 10 (Capstone).*

- Rebuilt the reconnection narrative around three modules and six weeks: every slide, table, figure and note that said four modules is rewritten, and no old week number survives anywhere.
- Industry-integration section (6 slides) folded into speaker notes: the 10M-to-6 funnel, the stage compute budget and the human-gate quadrant rule now live in the loops and attrition slides' notes.
- Future directions and multimodal foundation models cut from 5 slides to 1: ESM3, AF3 co-folding and the shared denoising machinery are bullets, and the four open problems are notes.
- Dropped the time-split quiz slide; its three distractor misconceptions are merged into the leakage timeline notes, leaving the honest-headline checkpoint as the week's only quiz.
- Merged the binder-evaluation slide into the conduct checklist: interface-and-PAE not docking, and the one-page ethics brief, survive as notes, since that section is assessed.
- Workshop: five hand-built figure panels become three template panels, one per module, with layout, axes and captions shipped and only the team's file slots left to fill.
- Workshop: report writing and figure polishing moved to the take-home extension so the 90 minutes hold the dossier and the assessed peer-review exchange.
- Kept intact: all 6 uncertainty-propagation slides, the pin-seed-snapshot contract as four named files, and the 5-slide ethics section, now tested by a cross-team regeneration step.
