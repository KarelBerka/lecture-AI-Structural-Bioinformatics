---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 02 · Predicting Structures and Judging Whether to Trust Them

## Module 1: Structure Prediction & Confidence

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**An AlphaFold model shows a 40-residue stretch coloured orange, very low confidence. What is the most defensible first reading?**

- **A)** The prediction failed there, so the run should simply be repeated
- **B)** The backbone there is roughly right, but the side chains are not
- **C)** It may be real disorder, a hard fold or a failure: diagnose it
- **D)** The alignment was too shallow, so a deeper search will fix it

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Opener

**An AlphaFold model shows a 40-residue stretch coloured orange, very low confidence. What is the most defensible first reading?**

- **A)** The prediction failed there, so the run should simply be repeated
- **B)** The backbone there is roughly right, but the side chains are not
- **✓ C) It may be real disorder, a hard fold or a failure: diagnose it**
- **D)** The alignment was too shallow, so a deeper search will fix it

> Why: Low confidence has several causes, and genuine disorder is a correct prediction, so diagnose before you trim or re-run.

<!--
Take hands before explaining; most rooms split between A and D. C is right: a sustained low-confidence stretch can be intrinsic disorder, where no single structure exists and the low score is the correct answer, a folded region the model could not get, or a region that folds only on binding a partner. A catches the belief that low confidence always means failure; re-running with the same inputs changes little. B confuses the bands: below 50 you should not interpret the coordinates at all, backbone included. D names one real cause but asserts it without evidence; if the region is disordered, no search will improve it. We will earn the tools to tell these apart, starting from the evolutionary signal every predictor reads: alignment and homology.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Explain why contacting residues coevolve and why a coupled column pair is a 3D restraint
2. Trace AlphaFold2 from MSA to coordinates and state what the Evoformer's two-way exchange does
3. Choose between an MSA-based predictor and ESMFold for a given target and justify it
4. Read pLDDT as per-residue and PAE as pairwise confidence, and say why you must not average them
5. Decide whether a low-confidence region is real disorder, a hard fold, or a failure, and validate geometry with MolProbity
6. Choose between RMSD and TM-score and defend one fixed reference structure in writing

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **Alignment, homology and coevolution as a distance signal** — *4 slides · 2 quick checks*
2. **Inside AlphaFold2, and the MSA-free alternative** — *5 slides · 2 quick checks*
3. **Reading confidence properly: pLDDT, PAE, pTM** — *5 slides · 2 quick checks*
4. **Validation, and when low confidence is correct** — *5 slides · 2 quick checks*
5. **Failure modes, structural comparison, and the reference structure** — *5 slides · 2 quick checks*

<!--
The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 5 · Alignment, homology and coevolution as a distance signal

*4 slides · 2 quick checks*

---

## Solving 3D Structures Is Still Difficult…

- The gap between numbers of experimental structures and sequences is increasing over time

![](img/02_structure_prediction/s07_img02.webp)
![](img/02_structure_prediction/s07_img03.webp)
<span class="cite">Epoch AI (CC BY 4.0)</span>

- https://epochai.org/blog/biological-sequence-models-in-the-context-of-the-ai-directives
- PDB
- protein structures
- UniprotKB
- protein sequences
- MGNify metagenomics
- 9,605
- 13,786
- Berka, Nov 2024

<!--
MgnifyUniprot PDB
-->

---

## Sequence to predict 3D structure?

![](img/02_structure_prediction/s08_img04.webp)
<span class="cite">Ribonuclease A ribbon — Wikimedia Commons (CC BY-SA 3.0)</span>

- but how to predict structure from sequence?
- Ribonuclease A
- wikipedia

![](img/02_structure_prediction/s08_img06.webp)
<span class="cite">Christian B. Anfinsen — NIH 1969 / Wikimedia Commons (Public Domain)</span>

- Levinthal paradox (1969)
- 100 residues = 99 peptide bonds = 198 angles φ, ψ; if 3 stable states each, $3^{198} \approx 10^{94}$ conformations.
- Sequential sampling of all the possible conformations, => longer than the age of the universe (4.35 × 10¹⁷ s)
- → folding proceeds via guided pathways, not random search
- Anfinsen Nobel prize in Chemistry (1972)
- for describing the relationship between sequence and structure
- "The native conformation is determined by the totality of interatomic interactions and hence by the amino acid sequence, in a given environment.”
- C.B. Anfinsen
- C. Levinthal

![](img/02_structure_prediction/folding_funnel_3d_landscape.png)
<span class="cite">Own 3D folding energy landscape schematic (CC BY 4.0)</span>

---

## Principles of Structure Prediction from Sequence

![](img/02_structure_prediction/s17_img26.webp)
![](img/02_structure_prediction/homology_modeling_workflow.svg)
<span class="cite">Own template-based homology modeling workflow (CC BY 4.0)</span>

- https://www.unil.ch/pmf/en/home/menuinst/technologies/homology-modeling.html
- Template-based Covariance
- JOHN MOULT
- CO-FOUNDER AND CHAIR OF CASP, UNIVERSITY OF MARYLAND
- NEED for VALIDATION
- CASP - critical assessment of protein structure prediction
- since 1994 biannually
- compare with experimentally solved structures in PDB

![](img/02_structure_prediction/s09_img12.webp)
<span class="cite">Helen M. Berman — Wikimedia Commons (Public Domain)</span>

- HELEN BERMAN PHILIP BOURNE
- former PDB directors

![](img/02_structure_prediction/s09_img13.webp)
<span class="cite">Philip E. Bourne — Scotty Bourne / Wikimedia Commons (CC BY-SA 3.0)</span>

- http://spdbv.vital-it.ch/modeling_tut.html

---

## How to Compare Structures? CASP1–CASP12

![](img/02_structure_prediction/casp1_12_accuracy_trends.png)
<span class="cite">Own schematic summary of CASP1–CASP12 Prediction Center trends (CC BY 4.0)</span>

- https://predictioncenter.org/casp14/doc/presentations/2020_11_30_CASP14_Introduction_Moult.pdf
- GDT_TS = Global distance test - total score (max 100%)
- The conventional GDT_TS total score in CASP is the average result of cutoffs at 1, 2, 4, and 8 Å falling within experimental position
- After precision growth CASP1(1994) -> CASP6(2006) protein prediction field was stuck

---

## CASP13 (2018) — AlphaFold 1 Enters

![](img/02_structure_prediction/casp13_alphafold1_trend.png)
<span class="cite">Own schematic summary of CASP13 AlphaFold1 trend (CC BY 4.0)</span>

- https://predictioncenter.org/casp14/doc/presentations/2020_11_30_CASP14_Introduction_Moult.pdf

![](img/02_structure_prediction/s11_img18.webp)
<span class="cite">Demis Hassabis (2024 Nobel Week) — John Sears / Wikimedia Commons (CC BY-SA 4.0)</span>

- DEMIS HASSABIS
- DEEPMIND, former Bullfrog Productions (Theme Park)
- DeepMind: 1st company to ever attend CASP
- ! not open model (too expensive to use)

---

## CASP14 (2020) — AlphaFold 2 Wins

![](img/02_structure_prediction/casp14_alphafold2_trend.png)
<span class="cite">Own schematic summary of CASP14 AlphaFold2 trend (CC BY 4.0)</span>

- https://predictioncenter.org/casp14/doc/presentations/2020_11_30_CASP14_Introduction_Moult.pdf

![](img/02_structure_prediction/casp14_gdt_extremes.png)
<span class="cite">Own summary of CASP14 AlphaFold2 GDT_TS range; cf. Jumper et al., Nature 2021 (CC BY 4.0)</span>

- GDT_TS = 96.5
- GDT_TS = 44.6

---

## Homology Is Inferred; Similarity Is Measured

![](img/02_structure_prediction/s13_img24.webp)

<!--
Ten minutes of revision, fast and concrete, because everything today rests on quantifying evolutionary relatedness. Needleman-Wunsch and Smith-Waterman are the same dynamic programme over three moves, consume a residue from each sequence or open or extend a gap, differing only in boundary conditions: Needleman-Wunsch forces a corner-to-corner global alignment, Smith-Waterman clamps negative cells to zero and reports the best sub-region. Database search is local in spirit, because real proteins are mosaics of domains. Substitution matrices replace naive identity scoring with empirical log-odds, S_ab equals one over lambda times log of q_ab over p_a p_b: positive means the pair survives selection more often than chance. PAM fits a Markov model and extrapolates, so higher PAM means more divergence; BLOSUM counts substitutions in blocks clustered at a given identity, so higher BLOSUM means less. Aspartate to glutamate is near free, aspartate to tryptophan is catastrophic, and tryptophan to tyrosine actually scores plus two because both are bulky aromatics. Then the slide's own point, which is the one students get wrong on exams: similarity is measured, homology is inferred. The bit score normalises the raw score across matrices; the E-value converts it into the expected number of chance alignments this good in a database of this size, so the same alignment is less impressive against nr than against one proteome. Flag orthologs versus paralogs now, because it decides whether transferring functional annotation is reasonable. Durbin, Eddy, Krogh and Mitchison is the background reading, not examinable.

A common E-value cutoff is 1e-5. And because homology is a yes-or-no inference, the phrase percent homologous is meaningless.

On-slide points (now shown in the card): Alignment maximises a score summed over matches, mismatches and gaps | BLOSUM62 is log-odds: W against Y scores positive, D against W does not | Similarity is measured by E-value; homology is a yes-or-no inference
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**An alignment scores E = 1e-8 against one bacterial proteome. You repeat the search against nr, a far larger database. What happens to E?**

- **A)** It stays at 1e-8, because the alignment score is unchanged
- **B)** It rises, because more chance hits are expected in more sequences
- **C)** It falls, because more sequences give more statistical support
- **D)** It becomes undefined until the substitution matrix is changed

<!--
QUICK CHECK 1 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 1

**An alignment scores E = 1e-8 against one bacterial proteome. You repeat the search against nr, a far larger database. What happens to E?**

- **A)** It stays at 1e-8, because the alignment score is unchanged
- **✓ B) It rises, because more chance hits are expected in more sequences**
- **C)** It falls, because more sequences give more statistical support
- **D)** It becomes undefined until the substitution matrix is changed

> Why: E-value counts expected chance hits this good in a database of this size, so a bigger database means a larger E.

<!--
B is correct: the E-value is the expected number of chance alignments at least this good given the database size, so the same raw and bit score becomes less impressive against nr than against one proteome. A catches students who think E is a property of the alignment alone; the bit score is, the E-value is not. C inverts the logic by treating database size as supporting evidence rather than more opportunities for chance matches. D confuses the matrix, which sets the raw score, with the search-space correction. Next, we scale pairwise alignment up to a whole family and see what a single column tells us.
-->

---

## From Two Sequences to a Whole Family

- An MSA stacks homologs so that each column is one ancestral position
- Low column entropy means conserved; conserved usually means load-bearing
- Conservation is a per-column signal; 3D structure needs pairs of columns

![](img/02_structure_prediction/s16_img25.webp)

<!--
A multiple sequence alignment is just the machinery from the primer scaled up: many pairwise-related sequences aligned together so that each column represents one position in the family's common ancestor. Once you have that, the first thing you can read off is conservation. Columns that are highly conserved across the family typically mark functionally or structurally critical positions, because selection removes anything else. The logo shows this quantitatively: stack height is information content in bits, maxing out near 4.3 bits for a fully fixed column in a 20-letter alphabet. Here positions 42, 45, 46 and 50 are essentially invariant, and that pattern, a histidine, an aspartate and a serine held rigid with a glycine for backbone flexibility, is what a catalytic site looks like in an alignment. But note the limit stated in the last bullet, because it sets up the rest of the section. Conservation is a per-column statistic. It tells you a position matters; it tells you nothing about which other position it sits next to in three dimensions. For that you need to look at pairs of columns.

Catalytic residues and buried-core positions are what dominate the tallest stacks in a logo like this.
-->

---

## Coevolution: Contacting Residues Change Together

- A destabilising mutation can be rescued by a compensatory one at a contact
- Charge swaps are the classic case: D-K becomes K-D, but never D-D
- A correlated column pair is a 3D distance restraint hidden in a 1D file

![](img/02_structure_prediction/s17_img26.webp)

<!--
This is the conceptual bridge from alignment to deep learning, so take your time. Coevolution is the observation that pairs of residues in physical contact often show correlated substitution patterns across a family, because compensatory mutations preserve stability. A salt bridge makes it concrete: aspartate at position 30 pairs with lysine at 95, a lineage mutating 30 to lysine now has two positive charges jammed together, so it is selected against unless 95 mutates to something negative. Sample enough species and you see D-K and K-D rows, maybe E-R, but essentially never D-D. A statistical pattern in a text file is telling you two residues touch, and that signal exists whether or not anyone solved a structure. One complication you should know about but that no longer gets its own slide: raw column covariance is confounded by transitive correlations, because A couples to B and B to C, so A looks coupled to C even though they never touch. Direct Coupling Analysis fixes this by fitting one global Potts model over whole sequences, with per-position fields for conservation and pairwise couplings e_ij, so that the A-C correlation is already explained by e_AB and e_BC in series and e_AC is driven towards zero. Morcos and colleagues in 2011 showed that this recovers native contacts across many families, which proved MSAs alone carry real 3D information years before AlphaFold2. Ranking the top L couplings and feeding them as restraints to a folding engine gave crude but topologically correct models, and that pipeline was state of the art from 2011 to 2020. The most important sentence: AlphaFold2 runs no DCA or Potts fit anywhere. It learns to extract the same kind of signal end to end from the raw alignment. Keep that reframing for the Evoformer.
-->

---

## Before AlphaFold2: Templates, Threading and CASP

- Homology models track template identity; threading works below 30 percent
- Early Rosetta assembled fragments, but only for small single-domain folds
- CASP14, 2020: AlphaFold2 median GDT_TS 92.4 vs about 75 for the next best

![](img/02_structure_prediction/s18_img27.webp)

<!--
Tell fifty years as one arc in five minutes: three partial methods, three failure modes, incremental progress, then a discontinuity. Comparative modelling aligns the target to a solved homolog, copies the conserved backbone and rebuilds loops and side chains; SWISS-MODEL and MODELLER are still in daily use. Accuracy tracks identity to the best template, roughly one angstrom above 60 percent, three angstroms at 30 to 40 percent, and below 30 percent the dominant error is the alignment itself. No template means no model. Threading answered the twilight zone: folds are far fewer than sequence families, so fit the sequence onto each candidate fold and score environmental compatibility with knowledge-based potentials rather than letter matching. I-TASSER is the name. It raised the floor but could only ever return a fold someone had already solved. Physics-based fragment assembly, early Rosetta with 3-mers and 9-mers under a knowledge-based energy function, genuinely worked for small single-domain folds but needed enormous sampling. CASP is why we can date the change precisely: run blind and biennially since 1994, experimentalists donate solved but unreleased structures, independent assessors score submissions with GDT_TS, and nobody grades their own homework. In CASP14, 2020, AlphaFold2 posted median GDT_TS 92.4 where about 90 is the level at which two experiments on the same protein agree, and median backbone RMSD under one angstrom; the best other group sat near 75. The gap between AlphaFold2 and the rest of the field exceeded the gap between the rest of the field and nothing. Two caveats to carry into the confidence half of the lecture: median is not worst case, and CASP scores single chains, not complexes, ligands or conformational states. Kryshtafovych et al. 2021 has the raw numbers.

This is all the history we cover; only the 2020 discontinuity is examinable.
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**In a family MSA, columns 30 and 95 show D-K and K-D pairs across species but essentially never D-D or K-K. What is the best inference?**

- **A)** Both positions are invariant, so each is a catalytic residue
- **B)** The two columns are misaligned and should be realigned first
- **C)** Positions 30 and 95 must be adjacent in the primary sequence
- **D)** Residues 30 and 95 are probably in contact in the folded protein

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 2

**In a family MSA, columns 30 and 95 show D-K and K-D pairs across species but essentially never D-D or K-K. What is the best inference?**

- **A)** Both positions are invariant, so each is a catalytic residue
- **B)** The two columns are misaligned and should be realigned first
- **C)** Positions 30 and 95 must be adjacent in the primary sequence
- **✓ D) Residues 30 and 95 are probably in contact in the folded protein**

> Why: The substitutions are correlated: a charge swap keeps the salt bridge, so the pair acts as a 3D distance restraint.

<!--
D is correct: the pattern is compensatory, a salt bridge preserved by swapping charges, and correlated substitution between two columns is exactly the coevolution signal that marks a physical contact. A confuses coevolution with conservation; neither column is invariant, since each flips between D and K. B treats a strong, biologically sensible pattern as an artefact. C forgets that 30 and 95 are 65 residues apart, so the restraint is valuable precisely because it is long-range in sequence. Mention that raw covariance can also reflect transitive chains, which is why DCA-style global models were needed. Next: how AlphaFold2 learns to read this signal end to end.
-->

---

<!-- _class: lead -->

## Section 2 of 5 · Inside AlphaFold2, and the MSA-free alternative

*5 slides · 2 quick checks*

---

## AlphaFold 1 vs. AlphaFold 2

- Alphafold 1
- i) co-evolutionary analysis
- to map residue co-variation in protein sequence to physical contact in protein structure, (ii) deep neural networks
- to identify patterns in protein sequence and co-evolutionary couplings and convert into distance-wise contact maps.
- (iii) make structure from these contacts
- Alphafold 2
- i) co-evolution stands (MSA)
- ii) deep neural networks exchanged for transformer - Evoformer
- contact maps exchanged for triangles
- iii) structure module with MD optimization

![](img/02_structure_prediction/af1_vs_af2_pipeline.svg)
<span class="cite">Own schematic comparing AlphaFold 1 vs. AlphaFold 2 (CC BY 4.0)</span>

---

## AlphaFold 2

- Input: sequence
- extended by MSA (at least 30 sequences) + structural templates (UniRef30 PDB-trained self distillation)
- Evoformer and Structure model (w Amber MD simulation)
- plDDT - predicted local confidence prediction
- 23

![](img/02_structure_prediction/s23_img29.png)
<span class="cite">Jumper et al., Nature 2021;596:583–589 (CC BY 4.0)</span>

- https://www.nature.com/articles/s41586-021-03819-2

<!--
Fig. 1: AlphaFold produces highly accurate structures.
a, The performance of AlphaFold on the CASP14 dataset (n = 87 protein domains) relative to the top-15 entries (out of 146 entries), group numbers correspond to the numbers assigned to entrants by CASP. Data are median and the 95% confidence interval of the median, estimated from 10,000 bootstrap samples. b, Our prediction of CASP14 target T1049 (PDB 6Y4F, blue) compared with the true (experimental) structure (green). Four residues in the C terminus of the crystal structure are B-factor outliers and are not depicted. c, CASP14 target T1056 (PDB 6YJ1). An example of a well-predicted zinc-binding site (AlphaFold has accurate side chains even though it does not explicitly predict the zinc ion). d, CASP target T1044 (PDB 6VR4)—a 2,180-residue single chain—was predicted with correct domain packing (the prediction was made after CASP using AlphaFold without intervention). e, 

Model architecture. Arrows show the information flow among the various components described in this paper. Array shapes are shown in parentheses with s, number of sequences (Nseq in the main text); r, number of residues (Nres in the main text); c, number of channels.

https://www.nature.com/articles/s41586-021-03819-2/figures/1
-->

---

## The Evoformer: Two Representations Talking

- Row attention reads along a sequence; column attention across homologs
- The outer-product mean pushes MSA information into the pair track
- Pair-biased row attention pushes geometry back into the MSA rows
- Remember one thing today: that exchange runs both ways, 48 times
- One Evoformer block: MSA-to-pair and pair-to-MSA updates, stacked 48 deep

![](img/02_structure_prediction/s24_img30.webp)

<!--
The Evoformer is a stack of blocks that jointly and repeatedly refines the MSA representation and the pair representation, passing information back and forth between them. Walk the block from the bottom. MSA row attention runs along one homolog, letting residues in that sequence attend to each other, and critically its attention logits are biased by the current pair representation, so geometry the network already believes constrains how it reads the alignment. MSA column attention runs down a column across homologs, which is where per-position conservation and, implicitly, cross-column coupling are computed. Then the outer-product mean converts MSA content into an update on every pair entry: this is the MSA-to-pair direction. The last three blocks operate purely within the pair representation. So information flows MSA to pair by outer product and pair to MSA by attention bias, every block, 48 times. This two-way exchange is the single most important architectural idea to remember, because it is what lets AlphaFold2 use coevolutionary signal geometrically rather than merely statistically. Contrast it with what came before, since this is the standard exam trap. AlphaFold2 does not run DCA and then fold a contact map; it does not thread the sequence through template folds; and it does not predict a distance matrix that a separate optimiser then reconstructs, which is a fair description of AlphaFold1 in CASP13 and of most 2018-era methods. The load-bearing word is co-refine: neither representation is a fixed feature set for the other, each is rewritten in light of the other, 48 times, and then the whole thing recycles. The difference between the two-stage design and this one is precisely the difference between CASP13 and CASP14.
-->

---

## EvoFormer

- mixing MSA and pairs via updates
- graph inference problem in 3D space
- edges = residues in proximity
- updates per each block (48 blocks) separately (AF1 updated all network at once)
- using triangles (instead of just pairs from contact map)
- 25

![](img/02_structure_prediction/s25_img31.png)
<span class="cite">Jumper et al., Nature 2021;596:583–589 (CC BY 4.0)</span>

- https://www.nature.com/articles/s41586-021-03819-2

---

## Structure Module: Invariant Point Attention

![](img/02_structure_prediction/s26_img32.webp)

<!--
The structure module converts the refined representations into explicit 3D coordinates using Invariant Point Attention on per-residue reference frames, rather than predicting distances and reconstructing a model separately. The authors' mental image is a residue gas: every residue is an independent rigid body with a rotation and a translation, all initialised at the origin, with no chain connectivity imposed. Eight shared-weight layers then update those frames. IPA is what makes this work: queries, keys and values include 3D points expressed in each residue's own local frame, so comparing residue i's query point with residue j's key point requires mapping both into a common frame. Every attention logit therefore depends only on relative geometry, the module is invariant to global rotation and translation, and the network never wastes capacity learning that a rotated protein is the same protein. Backbone frames plus predicted side-chain torsions give all atoms, and because coordinates come out directly the loss, FAPE, is a genuine structural loss differentiable end to end. One piece of machinery inside the Evoformer that I am skipping but you should recognise by name: triangle updates. An arbitrary matrix of pairwise numbers is usually not realisable by any set of points in three dimensions, and the simplest necessary condition is the triangle inequality, d_ik at most d_ij plus d_jk. Each pair entry i,j is therefore updated using every possible third residue k as a witness, in outgoing and incoming multiplicative variants plus triangle self-attention. That is an all-triples operation costing order N cubed, which is why sequence length is the binding memory constraint in AlphaFold2. Nothing is hard-enforced; the network is given an inductive bias towards geometric consistency and learns to use it.

On-slide points (now shown in the card): Each residue is a rigid frame, all starting at the origin: a residue gas | Eight layers move the frames into place; side chains follow from torsions | Direct coordinates give a real, differentiable structural loss
-->

---

## Structure model

- prioritize backbone positions+orientations
- residue gas - free floating rigid body rotations and translation
- updates
- IPA (invariant point attention) - neural activations only in rigid 3D
- equivariant update using updated activations
- later fix backbone geometry
- avoid loop closure problem)
- sidechain final refinement:
- OpenMM with Amber 99sb forcefield
- 27

![](img/02_structure_prediction/s27_img33.png)
<span class="cite">Jumper et al., Nature 2021;596:583–589 (CC BY 4.0)</span>

- https://www.nature.com/articles/s41586-021-03819-2

---

## AlphaFold 2 vs. AlphaFold 3

- AF2
- AF3
- Abramson, J., Adler, J., Dunger, J. et al. Accurate structure prediction of biomolecular interactions with AlphaFold 3. Nature 630, 493–500 (2024). https://doi.org/10.1038/s41586-024-07487-w

![](img/02_structure_prediction/s28_img34_jumper_nobel.webp)
<span class="cite">John Jumper (2024 Nobel Week) — John Sears / Wikimedia Commons (CC BY-SA 4.0)</span>
![](img/02_structure_prediction/af2_vs_af3_architecture.svg)
<span class="cite">Own schematic comparing AlphaFold 2 vs. AlphaFold 3 (CC BY 4.0)</span>

- Jumper, J., Evans, R., Pritzel, A. et al. Highly accurate protein structure prediction with AlphaFold. Nature 596, 583–589 (2021). https://doi.org/10.1038/s41586-021-03819-2

---

## AF3

- diffusion module - enables to build ligands
- - denoising towards structure
- shortening MSA module -> speeding up calculations
- 29

![](img/02_structure_prediction/s29_img37.png)
<span class="cite">Abramson et al., Nature 2024;630:493–500 (CC BY 4.0)</span>

---

## ESMFold: One Sequence In, Coordinates Out

- A lightweight folding trunk replaces AlphaFold2's 48-block Evoformer
- The structure module, including IPA, is borrowed from AlphaFold2
- No search step: about 14 seconds for 384 residues on a single V100 GPU

![](img/02_structure_prediction/s30_img38.webp)

<!--
Start with why anyone wanted this. The MSA route is a chain of weak links: the search dominates runtime and needs terabyte-scale databases; orphan proteins, fast-evolving viral proteins and de novo designs have no homologs to find at all; and a thin alignment still produces a confident-looking model, so the ceiling on accuracy may be set by the data rather than the architecture. Hence the question: all that evolutionary information sits in public databases regardless of which query you ask, so what if a model absorbed it once during training? ESM-2 does exactly that. It is trained on hundreds of millions of individual, never-aligned sequences with a masked-token objective, hide about 15 percent of residues and predict them from context, with no structural supervision and no family label. To do that well it must internalise which substitutions are tolerated where and which positions depend on which others. Project the resulting per-residue embeddings and they organise by secondary structure, fold class, membrane versus soluble and ordered versus disordered, and attention maps yield residue-residue contacts from a tiny supervised head, all from a model that has seen zero structures. Week 3 is a whole lecture on how that works. ESMFold then bolts a lightweight folding trunk and an AlphaFold2-style structure module, frames plus IPA, straight onto ESM-2, so it needs one sequence: no MSA, no templates. Compare the two pipeline diagrams: the first box changed and the 48-block Evoformer shrank, because the heavy evolutionary reasoning already happened inside the language model. It still emits pLDDT, so your workflow for judging models is unchanged. About 14 seconds for 384 residues on a V100, against minutes to hours for a full AlphaFold2 pipeline.
-->

---

## AlphaFold2, RoseTTAFold and ESMFold in One Table

- AlphaFold2 quality depends on MSA depth, not just on the architecture
- ESMFold moves the evolutionary data dependency from query to training time
- Thin MSA and high stakes: deepen the search before you blame the model

![](img/02_structure_prediction/s31_img39.webp)

<!--
This is the synthesis table; photograph it. AlphaFold2 is MSA and template based with the Evoformer and IPA, generally highest average accuracy, but both its cost and its quality depend heavily on MSA search and depth. RoseTTAFold, Baek et al. 2021, appeared within weeks of AlphaFold2 and converged independently on much of the same insight; its three tracks map onto what you already know, the 1D track is the MSA representation, the 2D track is the pair representation, and the genuine difference is that explicit coordinates live inside the network throughout, updated by SE(3)-equivariant layers and fed back, rather than emerging only at the end. It is also MSA-dependent, so it inherits the same bottleneck, and its real distinction is extensibility: it generalised to complexes and is the ancestor of the RFdiffusion design tools in Week 4. ESMFold is single-sequence and fastest by a wide margin, at a modest accuracy cost that grows with difficulty: on CAMEO it averages about 0.83 TM-score against 0.88, but on the deliberately hard CASP14 set the gap opens to 0.68 against 0.85. The legacy homology-model row shows how far the goalposts moved. Read the last column across: nobody escaped needing evolutionary data, they only moved when they pay for it. The decision rule you can carry out of the room: plentiful homologs and accuracy needed, use ColabFold or RoseTTAFold; high-throughput or orphan screening, ESMFold every time; and in the awkward quadrant where you need accuracy and the MSA is thin, work on the alignment with deeper databases such as BFD or MGnify rather than switching model, because the limitation is the data. If either would do, use the cheap one. Divergence between two methods on the same target is itself a confidence signal, which is why the workshop ships both.

Running both methods and comparing them is often cheaper than deciding which one to run.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**You need an accurate model of a target with a thin MSA, and the result will drive months of work. What is the most defensible first move?**

- **A)** Switch to ESMFold, because it needs no MSA at query time
- **B)** Raise num_recycles until the mean pLDDT stops improving
- **C)** Deepen the MSA with larger databases such as BFD or MGnify
- **D)** Use RoseTTAFold, whose third track removes the MSA dependence

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 4

**You need an accurate model of a target with a thin MSA, and the result will drive months of work. What is the most defensible first move?**

- **A)** Switch to ESMFold, because it needs no MSA at query time
- **B)** Raise num_recycles until the mean pLDDT stops improving
- **✓ C) Deepen the MSA with larger databases such as BFD or MGnify**
- **D)** Use RoseTTAFold, whose third track removes the MSA dependence

> Why: In the thin-MSA, high-accuracy quadrant the limit is the data, so improve the alignment before changing the model.

<!--
C is correct: the decision rule from the table says that when you need accuracy and the MSA is thin, work on the alignment with deeper databases, because the limitation is the data rather than the architecture. A is the right call for high-throughput or orphan screening, but ESMFold trades some accuracy, and the gap widens on hard targets. B buys a little effective depth, yet most gains arrive by the third pass and recycling cannot add missing evolutionary information. D is wrong on the facts: RoseTTAFold is also MSA-dependent and inherits the same bottleneck. Next: why a finished-looking model is not yet evidence of anything.
-->

---

<!-- _class: lead -->

## Section 3 of 5 · Reading confidence properly: pLDDT, PAE, pTM

*5 slides · 2 quick checks*

---

## Coordinates Are Not Evidence: Two Questions

- A PDB or mmCIF file looks equally finished however wrong it is
- Two independent questions: is the network confident? Is geometry valid?
- A model can pass one and fail the other; only both earn per-atom claims

![](img/02_structure_prediction/s35_img40.png)

<!--
Reset expectations here, because the second half of this lecture is the part the course is actually built on. The prediction machinery we just covered returns a clean, confident-looking cartoon with every bond in place, and that visual polish is the trap: a badly predicted loop renders just as crisply as a perfectly predicted helix. Nothing about the picture tells you which parts are trustworthy. Modern predictors are unusual among machine learning systems in shipping calibrated per-residue and per-pair confidence alongside the coordinates, but only if you go looking for it. So hold two orthogonal questions apart for the rest of the session. First, how confident was the model in its own prediction: pLDDT, PAE, pTM and ipTM, all from the network's own confidence head. Second, is the geometry physically valid: Ramachandran and clash analysis, built from decades of crystallographic statistics that know nothing about the training objective. Walk the quadrants. Top right is the only place you may make per-atom claims. Top left, clean geometry with low confidence, is the classic disordered loop: stereochemically fine coordinates that are a placeholder. Bottom right, confident but strained, is rare in deep-learning models and usually means a clash after a template graft or a bad relaxation. Bottom left you re-predict. Students routinely collapse both axes into a single vague sense that the model looks good. Rank your evidence explicitly when you write this up: agreement with an experimental structure is strongest but rarely available, independent geometry checks are always available and cheap, and self-confidence is universally available, well calibrated on average, and least trustworthy exactly where you need it most, on out-of-distribution targets. Report the weakest link, not the most flattering number.
-->

---

## pLDDT: The Model's Predicted lDDT, Per Residue

![](img/02_structure_prediction/s36_img41.webp)

<!--
Let's get precise about the first workhorse metric. pLDDT descends from lDDT, the local distance difference test, which is a superposition-free accuracy measure: instead of globally aligning two structures, it asks whether the set of interatomic distances around each residue is reproduced. AlphaFold2 was explicitly trained to predict its own expected lDDT per residue, which is why you should treat the colour-coded cartoon, blue for high confidence and red for low, as a genuine accuracy forecast rather than decoration. Jumper et al. 2021 demonstrated the correlation with true CA-lDDT on CASP14 targets. It is written into the B-factor column of the output file, which is why colouring by B-factor in PyMOL or ChimeraX gives you an instant confidence map, and it is also why the same trick works on ESMFold output. Three clarifications worth making out loud. First, it is a self-assessment, so pLDDT can be confidently wrong. Second, it is not a probability; 70 does not mean a 70 percent chance of being right. Third, and this is the one that bites, pLDDT is myopic. It is computed locally and cannot tell you whether domain A sits at the correct angle relative to domain B, because that requires reasoning about long-range residue pairs rather than single residues. Hold that thought; it is exactly what PAE exists to fix, and the pair of them is the reason this week merges prediction and confidence into one session.

On-slide points (now shown in the card): pLDDT descends from lDDT, a superposition-free local accuracy measure | AF2 predicts its own expected CA-lDDT, so the colours are a forecast | It is stored in the B-factor column of the output PDB or mmCIF file
-->

---

## Reading a pLDDT Trace: Bands and Boundaries

- Plot pLDDT against residue index before you look at the cartoon
- Above 90 licenses docking; 70 to 90 trusts the backbone, not rotamers
- 50 to 70 permits qualitative claims only; below 50 is disordered or wrong
- Judge sustained stretches, and report your region's minimum and mean
- A typical trace: confident core, low-confidence termini and one soft inter-domain linker

![](img/02_structure_prediction/s37_img42.webp)

<!--
Always plot the trace, do not just eyeball the coloured cartoon. This synthetic example has the shape you will see over and over: a broad confident plateau in the high 80s, two collapsed termini, and one soft patch around residues 150 to 182 that turns out to be an inter-domain linker. Learn the four canonical bands, because they are the shared vocabulary of the field and, more importantly, because each one changes what you are allowed to do next. Above 90 is very high confidence and side-chain positions are generally reliable, which is the bar you want for anything you will dock into. From 70 to 90 the backbone is reliable, so fold and topology are safe to reason about, but individual rotamers deserve scepticism. From 50 to 70 you may say a region is helical or extended, but you may not measure a distance from it and report it. Below 50 usually means disordered or simply wrong, and the coordinates should not be interpreted at all. These are conventions from the AlphaFold Database, not physical constants, so 71 and 69 are not different worlds. Three reading habits. Judge stretches, not points: one residue at 68 in a confident helix is noise, whereas thirty consecutive residues below 60 is a finding. The boundaries of low regions are where you make decisions, so record actual residue numbers, because those ranges go straight into your write-up and into whatever you trim. And report the minimum as well as the mean over the region you care about: a protein with mean pLDDT 85 sounds fine until you notice the catalytic loop sits at 52. In the workshop you generate this exact plot from the per-residue B-factor column of the shipped ColabFold and ESMFold models.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**Mean pLDDT over your protein is 85, but the 12-residue catalytic loop sits between 52 and 60. What may you claim about the loop?**

- **A)** Its side chains are reliable enough to dock ligands into
- **B)** It is fine, because the mean pLDDT is well above 70
- **C)** It is certainly disordered, so it should be trimmed now
- **D)** Its rough conformation only; do not measure distances there

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 5

**Mean pLDDT over your protein is 85, but the 12-residue catalytic loop sits between 52 and 60. What may you claim about the loop?**

- **A)** Its side chains are reliable enough to dock ligands into
- **B)** It is fine, because the mean pLDDT is well above 70
- **C)** It is certainly disordered, so it should be trimmed now
- **✓ D) Its rough conformation only; do not measure distances there**

> Why: The 50-70 band permits qualitative claims such as helical or extended, never distances; and the mean hides the loop.

<!--
D is correct: the loop sits in the 50 to 70 band, where you may say a region is helical or extended but must not measure distances from it and report them. A needs pLDDT above 90, the bar for docking. B is the averaging trap: a whole-protein mean of 85 hides exactly the region you care about, which is why you report the minimum over the region of interest. C over-reads the number; the loop is above 50, and even sustained low confidence needs a disorder cross-check before you trim. pLDDT is also blind to how distant parts are arranged, which is what PAE fixes, next.
-->

---

## PAE: Expected Error for Every Residue Pair

- An N x N matrix of expected positional error, in Angstroms
- Entry (x, y): error at residue x when superposed on residue y
- Block-diagonal: rigid domains with an uncertain relative arrangement
- High pLDDT with high inter-domain PAE is real, not a contradiction
- A block-diagonal PAE matrix: two confident domains whose relative orientation is not

![](img/02_structure_prediction/s40_img43.webp)

<!--
PAE, the predicted aligned error, supplies what pLDDT structurally cannot. For every pair of residues x and y it estimates the error in the position of x if you aligned the structure using y as the reference frame. That framing is the point: error is always relative to a chosen alignment frame, so a pairwise matrix is the natural object. Read the figure. The two dark diagonal blocks say that within residues 1 to 58, and separately within 59 to 120, expected errors are a few Angstroms, so each domain is internally well predicted. The bright off-diagonal quadrants say that if you align on domain one, residues in domain two are off by 25 to 30 Angstroms. That signature means two rigid, well-predicted domains whose relative orientation is a coin flip: study either domain, but measure nothing spanning the two. Now the division of labour, which is examinable and which the whole week turns on. pLDDT is per-residue and blind to domain packing; PAE is per-pair and blind to side-chain detail. They answer different questions, so high pLDDT everywhere with high inter-domain PAE is a real and common result rather than a contradiction. Which gives the rule I want you to leave with: never average them, and never collapse either one into a single project-level number. A mean pLDDT hides the catalytic loop at 52, and a mean PAE hides exactly the block structure you are looking at. Both are learned confidence heads, calibrated on average across a benchmark rather than on your target, which is why the validation section that follows is not optional.
-->

---

## pTM and ipTM: What One Number Hides

- pTM collapses the whole PAE matrix into one global sanity check
- ipTM uses only cross-chain pairs; above about 0.8 suggests a real interface
- ColabFold ranks by 0.8 ipTM + 0.2 pTM: triage with it, never quote it alone

![](img/02_structure_prediction/s41_img44.webp)

<!--
Now scale up from residues to whole models and then to complexes. pTM, the predicted TM-score, compresses the entire PAE matrix into a single number approximating how well the prediction would TM-align to the truth: the TM-score formula from later today, with predicted errors substituted for real distances and a maximisation over alignment frame, so it reports the most favourable superposition. As a fast global triage that is useful, 0.85 says the network expects the topology to be right and 0.35 says it does not. But notice what averaging costs. A two-domain model whose domains are individually perfect and whose arrangement is a coin flip posts a middling pTM, and the number cannot tell you whether the problem is local quality or global arrangement. pTM hides exactly the domain-orientation structure you just learned to read in the PAE matrix. ipTM is computed the same way but restricted to residue pairs spanning different chains, so it measures confidence in the quaternary arrangement rather than each fold. Two rules of thumb from the AlphaFold-Multimer literature: above about 0.8 suggests a confident and likely-correct interface, while low ipTM with high per-chain pLDDT usually means the chains do not interact as modelled and often do not interact at all. ColabFold's composite ranking score is 0.8 ipTM plus 0.2 pTM, so a model with ipTM 0.84 and pTM 0.88 scores 0.848 while one with ipTM 0.42 and pTM 0.91 scores 0.518: the interface deliberately dominates by a factor of four. Report ipTM, pTM and per-chain pLDDT separately and let the reader reconstruct the ranking. And treat high ipTM as necessary, not sufficient: networks confidently hallucinate contacts between non-partners, especially with shallow MSAs or transient complexes, so screening many pairs and keeping the top scorers is a procedure that manufactures false positives.

Use these scores to triage models, never to justify one.
-->

---

## When ipTM Misleads: ipSAE and Interface Scores

- ipTM is one whole-complex number; large or disordered regions and extra chains dilute it
- For a specific interface, read a per-interface score, not the global ipTM
- ipSAE (Dunbrack, 2025) applies a PAE and Cα-distance cutoff and scores each chain pair
- Also pDockQ / pDockQ2, LIS and actifpTM; AlphaBridge visualises the same interfaces

![](img/02_structure_prediction/s42_img45.png)

<!--
ipTM collapses a whole complex into one number, so a genuinely good two-chain interface can score low simply because the construct is large, floppy or has extra chains (Dunbrack's 'construct artifact'). To judge a specific interface, use a per-interface score. ipSAE keeps only interchain residue pairs below a PAE cutoff and within a Cα-distance cutoff, then computes a pTM-style score per ordered chain pair — far more discriminating and robust to disorder. pDockQ/pDockQ2 (Elofsson), the Local Interaction Score, and actifpTM do similar jobs; AlphaBridge shows the same interfaces visually. Rule: for a binder or complex, report an interface score, not just the AlphaFold ipTM.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**All residues have pLDDT > 90, but PAE between residues 1-150 and 200-340 averages 28 A. What can you legitimately claim?**

- **A)** The whole structure is accurate, since pLDDT is above 90 everywhere
- **B)** Each domain is well modelled; their relative orientation is unreliable
- **C)** The model is wrong throughout and should be discarded
- **D)** PAE contradicts pLDDT, so both metrics must be miscalibrated here

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 6

**All residues have pLDDT > 90, but PAE between residues 1-150 and 200-340 averages 28 A. What can you legitimately claim?**

- **A)** The whole structure is accurate, since pLDDT is above 90 everywhere
- **✓ B) Each domain is well modelled; their relative orientation is unreliable**
- **C)** The model is wrong throughout and should be discarded
- **D)** PAE contradicts pLDDT, so both metrics must be miscalibrated here

> Why: pLDDT is local; only PAE speaks about pairs of residues far apart in space, such as across two domains.

<!--
Give the class ninety seconds and take a show of hands. B is correct: each domain is internally well predicted, but their relative arrangement is uncertain. A is the trap most groups pick first, because uniformly high pLDDT feels like a certificate for the whole model, yet pLDDT is blind to domain packing. C over-corrects; discarding two well-predicted domains is wasteful. D confuses disagreement with malfunction: the metrics answer different questions and can both be right. Next steps: treat the domains as separate rigid bodies, check whether the linker is low pLDDT, seek SAXS or crosslinking data, and measure nothing across the pair. Next section: independent geometry validation.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**All residues have pLDDT > 90, but PAE between residues 1-150 and 200-340 averages 28 A. What can you legitimately claim?**

- **A)** The whole structure is accurate, since pLDDT is above 90 everywhere
- **B)** Each domain is well modelled; their relative orientation is unreliable
- **C)** The model is wrong throughout and should be discarded
- **D)** PAE contradicts pLDDT, so both metrics must be miscalibrated here

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 6

**All residues have pLDDT > 90, but PAE between residues 1-150 and 200-340 averages 28 A. What can you legitimately claim?**

- **A)** The whole structure is accurate, since pLDDT is above 90 everywhere
- **✓ B) Each domain is well modelled; their relative orientation is unreliable**
- **C)** The model is wrong throughout and should be discarded
- **D)** PAE contradicts pLDDT, so both metrics must be miscalibrated here

> Why: pLDDT is local; only PAE speaks about pairs of residues far apart in space, such as across two domains.

<!--
Give the class ninety seconds and take a show of hands. B is correct: each domain is internally well predicted, but their relative arrangement is uncertain. A is the trap most groups pick first, because uniformly high pLDDT feels like a certificate for the whole model, yet pLDDT is blind to domain packing. C over-corrects; discarding two well-predicted domains is wasteful. D confuses disagreement with malfunction: the metrics answer different questions and can both be right. Next steps: treat the domains as separate rigid bodies, check whether the linker is low pLDDT, seek SAXS or crosslinking data, and measure nothing across the pair. Next section: independent geometry validation.
-->

---

<!-- _class: lead -->

## Section 4 of 5 · Validation, and when low confidence is correct

*5 slides · 2 quick checks*

---

## Confidence Is an Opinion; Validation Is Evidence

- pLDDT and PAE report what the network believes about itself
- Ramachandran and clash checks use priors from real crystallography
- A region needs to pass both before you trust it
- Predictors learned PDB stereochemistry, so a wrong fold can score clean
- Confidence and validation overlap only where both agree, and that is the trustworthy set

![](img/02_structure_prediction/s48_img46.webp)

<!--
Confidence metrics and structural validation answer different questions and you need both. pLDDT and PAE tell you what the network believes about its own prediction. Ramachandran and clash analysis tell you whether the coordinates obey stereochemistry, which has nothing to do with the training objective. That independence is the point of this section: geometry checks were built by crystallographers from decades of high-resolution structures, and will happily fail a model the network likes, or pass one it distrusts. Neither circle alone is enough. Validation without confidence gives you a stereochemically perfect but possibly wrong fold; confidence without validation gives you a region the network likes that may contain impossible contacts, as happens after template grafting or a botched relaxation. Only the intersection licenses a per-atom claim. Set expectations, though, because this is the honest caveat that students find deflating and should hear anyway: AlphaFold2 and ESMFold trained on the PDB and internalised correct stereochemistry, so an AlphaFold2 region with pLDDT below 50, which you must not interpret, still posts a clashscore near 3 and Ramachandran outliers near 0.3 percent, like a refined 2 Angstrom crystal structure. Clean geometry means plausible, never correct. Where validation earns its keep is on files that have been touched: trimmed models, grafted loops, minimised or relaxed structures, anything you build for simulation in Weeks 5 and 6. Run it on every model you commit to, and record the numbers rather than the impression.
-->

---

## Ramachandran and Clashscore: Geometry Checks

- Each residue's backbone is a phi/psi pair in allowed or forbidden zones
- Glycine and proline are scored against their own reference maps
- Clashscore: overlaps beyond 0.4 A per 1000 atoms; lower is better
- A non-glycine outlier in a confident region is usually an error
- The phi/psi map with alpha, beta and left-handed alpha basins; glycine roams freely

![](img/02_structure_prediction/s49_img47.webp)

<!--
Every residue's backbone conformation reduces to its phi and psi dihedral angles, and decades of high-resolution crystallography have mapped which combinations are favoured, allowed or essentially forbidden. Plotting your model's residues on that map instantly flags backbone geometry no real protein would adopt. Orient the class: the lower-left basin is right-handed alpha helix, the upper-left is beta sheet and extended conformations, and the small basin at positive phi is left-handed alpha, populated mostly by glycine and a handful of functionally important non-glycine residues in turns. The forbidden regions are forbidden because the backbone carbonyl and the side chain would occupy the same space. Glycine has no side chain beyond a hydrogen, so it is scored against its own much more permissive reference distribution, which is why validation tools separate glycine, proline and pre-proline. Clashscore complements this at the level of non-bonded atom pairs: 1000 times the number of clashes divided by the number of atoms, so proteins of different sizes compare directly. State the threshold, because it matters: MolProbity flags a clash when two non-bonded atoms overlap by more than 0.4 Angstroms relative to their van der Waals contact distance, which is deliberately generous so that thermal motion and modest coordinate error do not count. Hydrogens are added by the tool before counting, since predicted models omit them and hydrogen positions are where many real clashes live. For scale, a well-refined 2 Angstrom crystal structure typically posts single digits and AlphaFold2 models often below 5. A clashscore of 40 means either a genuinely broken model or a file that was edited, grafted or minimised badly, and that is worth ten minutes of investigation before anything else.

Deep-learning models usually post clashscores in the single digits. A non-glycine outlier in a confident region is occasionally interesting, but far more often an error.
-->

---

## Quick Check 7 — Vote (A · B · C · D)

**An AlphaFold2 region with pLDDT 42 posts clashscore 3 and 0.3 percent Ramachandran outliers. Which conclusion is defensible?**

- **A)** Its geometry is plausible, but its coordinates are not trustworthy
- **B)** Its clean geometry shows that the low pLDDT was too pessimistic
- **C)** It is well predicted, so distances can be measured across it
- **D)** Its clean geometry proves that the region is intrinsically disordered

<!--
QUICK CHECK 7 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 7

**An AlphaFold2 region with pLDDT 42 posts clashscore 3 and 0.3 percent Ramachandran outliers. Which conclusion is defensible?**

- **✓ A) Its geometry is plausible, but its coordinates are not trustworthy**
- **B)** Its clean geometry shows that the low pLDDT was too pessimistic
- **C)** It is well predicted, so distances can be measured across it
- **D)** Its clean geometry proves that the region is intrinsically disordered

> Why: Predictors internalised PDB stereochemistry, so clean geometry means plausible, never correct; pLDDT below 50 still rules.

<!--
A is correct: AlphaFold2 and ESMFold learned correct stereochemistry from the PDB, so even a region you must not interpret posts crystal-like clash and Ramachandran numbers. Geometry and confidence are independent axes, and this is the top-left quadrant: clean but low confidence. B and C both let a necessary check stand in for a sufficient one; passing geometry cannot promote a region to trustworthy. D confuses the two diagnostics; geometry says nothing about disorder, which needs a dedicated disorder predictor. Validation earns its keep on files you have edited, grafted or minimised. Next: how MolProbity bundles these checks into one report card.
-->

---

## Reading a MolProbity Report Card

- MolProbity bundles Ramachandran, rotamers and clashscore in one report
- The combined MolProbity score summarises them all; lower is better
- Built for crystallography, it applies to predictions: quote every number

![](img/02_structure_prediction/s52_img48.webp)

<!--
MolProbity packages Ramachandran analysis, clash detection and side-chain rotamer checks into a single report and a single MolProbity score. It was originally designed to help crystallographers, following Chen et al. 2010 and the expanded reference data of Williams et al. 2018, and it is now standard practice for validating any atomic model, predicted or experimental. Read the five gauges left to right. Percent Ramachandran favoured should sit above 98 for a model you are proud of. Ramachandran outliers should be essentially zero, and every one you keep needs a justification. Rotamer outliers below about 1 percent. Clashscore in the single digits. The combined MolProbity score is calibrated so that a lower value corresponds to the quality you would expect from a higher-resolution structure, which is convenient shorthand but hides which component is failing. So lift all five numbers into your write-up rather than the summary alone; these are exactly the columns of this afternoon's decision matrix. One warning about this figure: bar lengths encode a fraction of a bad-case scale, so read the printed values, not the bars. And one practical note for the workshop, since the web server queue is unpredictable: a local mmtbx.clashscore plus your own Biopython Ramachandran plot gets you four of these five numbers in under a minute.
-->

---

## When Low Confidence Is Correct: Real Disorder

- Disordered regions are ensembles, so low pLDDT there can be correct
- Ruff and Pappu 2021: low AF confidence tracks annotated disorder
- The distributions overlap, so no single cutoff at 50 or 70 settles it
- The extended ribbon drawn there is a placeholder, not a real state
- pLDDT for ordered, linker and annotated disordered residues, with overlapping tails

![](img/02_structure_prediction/s53_img49.webp)

<!--
This is the subtlety that trips up almost every group, and it is the reason the course insists that confidence is a scientific reading rather than a filter. A stretch of low pLDDT is not automatically a model error. It can be the network correctly telling you that the underlying biology has no single fixed structure to find. Intrinsically disordered regions do not adopt a stable 3D structure in solution, existing instead as rapidly interconverting ensembles: linkers between folded domains, low-complexity activation domains in transcription factors, phosphorylation-rich signalling tails. Roughly a third of eukaryotic residues sit in such regions. Get the ontology straight, because three different things produce identical-looking low-confidence stretches. Unresolved density in a crystal is an observation about one experiment, with causes including radiation damage and low occupancy. A folded domain the predictor got wrong is a model failure. An IDR is a property of the molecule itself. Ruff and Pappu, writing shortly after AlphaFold2's release, showed that low AlphaFold confidence maps remarkably well onto regions independently classified as disordered, strongly enough that per-residue confidence is now a de facto disorder predictor, free with every run you already did. Now look at the overlap, which is the honest part of the picture: ordered residues pile up in the confident bands and annotated IDRs pile up below 50, but the linker group straddles the boundary and the tails cross, so any single threshold misclassifies in both directions. Never let a hard cutoff be your only argument. Disagreements are informative: a residue a sequence predictor calls ordered but AlphaFold scores at 45 is either a hard fold or a region that folds on binding. And resist over-interpreting the extended coil drawn in the model. It was never a populated conformation, so do not measure across it and do not restrain it.
-->

---

## Three Causes of a Low-Confidence Region

- Three causes: genuine disorder, folded but hard, or folds only on binding
- Cross-check with IUPred, flDPnn or metapredict before you trim anything
- Then trim, flag or re-predict, and record the residue ranges in the report

![](img/02_structure_prediction/s54_img50.webp)

<!--
The harder judgement call is telling genuine disorder apart from a folded domain the model simply could not predict, perhaps because the MSA was shallow, the fold is novel, or the domain only adopts structure upon binding a partner, a coupled folding-and-binding scenario common in signalling proteins. Always distinguish these three, because they look identical in the coordinate file and call for completely different responses. Genuine disorder means you flag the region as expected to be disordered and move on; nothing will improve it because there is nothing to find. A folded but hard-to-predict region is worth revisiting: rebuild the MSA with a deeper search, try templates, try another method, and if it is central to your project this is where effort pays. A disorder-to-order region is the scientifically interesting case, because the isolated-chain prediction is answering the wrong question, and if the partner is known you should be predicting the complex instead. Here is the workflow you run this afternoon, and the order matters: take any range with sustained pLDDT below 50 for at least five residues, cross-check it against a dedicated disorder predictor such as IUPred, flDPnn or metapredict, or against composition and low-complexity filters, classify the cause, and only then decide. Trimming is often right for terminal tails and makes downstream docking and simulation cleaner and cheaper, but it is a decision you document, because the residues you removed still exist in the real protein. Flagging is right for internal IDRs you cannot remove without breaking the chain. Re-predicting is right when the diagnosis says hard rather than disordered. Whatever you choose, the residue ranges go into the written assessment, because in Week 6 you will need to know exactly which residues your simulation system does and does not contain.
-->

---

## Quick Check 8 — Vote (A · B · C · D)

**A 35-residue internal segment has pLDDT below 50, yet IUPred and metapredict both call it ordered. What is the most defensible reading?**

- **A)** It is genuine disorder, so flag the range and move on
- **B)** It behaves like a terminal tail, so trim it before docking
- **C)** It is likely a hard fold or folds on binding, so investigate
- **D)** The disorder predictors are wrong, since AlphaFold outranks them

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 8

**A 35-residue internal segment has pLDDT below 50, yet IUPred and metapredict both call it ordered. What is the most defensible reading?**

- **A)** It is genuine disorder, so flag the range and move on
- **B)** It behaves like a terminal tail, so trim it before docking
- **✓ C) It is likely a hard fold or folds on binding, so investigate**
- **D)** The disorder predictors are wrong, since AlphaFold outranks them

> Why: Low confidence where disorder predictors say ordered points to a hard fold or disorder-to-order region, not genuine disorder.

<!--
C is correct: a disagreement between a sequence-based disorder predictor and AlphaFold is informative, and the two remaining causes are a folded but hard region, worth a deeper MSA, templates or another method, or a region that folds on binding, where you should predict the complex if the partner is known. A applies the response for genuine disorder without the evidence for it. B is wrong twice: the segment is internal, so it cannot be trimmed without breaking the chain, and trimming needs a diagnosis first. D treats AlphaFold confidence as ground truth, the opposite of cross-checking. Next section: the failure modes that remain even for confident models.
-->

---

<!-- _class: lead -->

## Section 5 of 5 · Failure modes, structural comparison, and the reference structure

*5 slides · 2 quick checks*

---

## Failure Mode One: One Static Model, Many States

- Mainstream methods commit to one static answer per run
- Open and closed states cannot both appear in a single prediction
- Seeds and recycles hint at variability; no output names the state
- MSA subsampling and AF2-Cluster probe alternatives in GPU minutes
- A real protein populates several basins; a single prediction reports one of them

![](img/02_structure_prediction/s58_img51.webp)

<!--
It is worth cataloguing where these methods break down, both so you read today's results sceptically and so you can defend your reference-structure choice later. Four failure modes, and they are the four things the assessors still see top CASP groups get wrong. First, conformational heterogeneity. Almost every mainstream method commits to one static answer per run, so if the real protein toggles between open and closed states, or a loop is genuinely multi-conformational, a single prediction captures one of them. Multiple seeds and recycles hint at this, and models that disagree about a loop are telling you something, but they are not a rigorous ensemble and are not Boltzmann-weighted populations. Look at the landscape: the prediction is a single dot on it, and nothing in the output says which basin you landed in or how populated it is. Is one prediction all you can have? No. AlphaFold2's answer is conditioned on the MSA you hand it, so perturbing the alignment changes the output. Subsample to 8, 16 or 32 sequences and run many seeds, and the predictions spread out; del Alamo and colleagues in 2022 pulled inward- and outward-facing states out of transporters and GPCRs this way. AF2-Cluster, Wayment-Steele and colleagues in 2024, splits the MSA into sequence clusters and predicts from each, recovering states a full alignment averages away, including fold switchers. SPEACH_AF masks alignment columns to the same end. The honest limit, which I want in your write-ups: what comes back is a set of plausible conformations, not an ensemble. No populations, no free energies, no kinetics, no guarantee a state is real. It costs GPU minutes, so it is the cheap test of whether the expensive sampling in Weeks 5 and 6 is warranted, and if every subsampled run agrees, that agreement is itself a result. For now, note in your assessment which functional state you believe your reference represents.
-->

---

## Failure Modes Two and Three: Thin MSAs, Novel Folds

- Shallow MSAs degrade accuracy and the calibration of confidence heads
- Usually visible as low pLDDT and wide PAE, but it can fail silently
- The PDB prior can snap a novel fold into a plausible familiar one
- Check Neff first, and say in writing if your fold space is sparse
- Model quality versus effective MSA depth: the steep part is where orphan targets sit

![](img/02_structure_prediction/s59_img52.webp)

<!--
Second failure mode. AlphaFold2 and Multimer lean heavily on coevolutionary signal, so targets with few homologs, recent horizontal transfer or poorly sequenced clades get systematically worse and less reliable predictions, degrading both accuracy and the calibration of the confidence estimates. The curve shape is the teaching point: going from two effective sequences to fifty buys enormous improvement, while going from one thousand to five thousand buys almost nothing. So the first thing to check on a disappointing prediction is Neff, the effective number of sequences after redundancy weighting, which ColabFold reports and which is recorded in the alignment files shipped to you today. Depth alone is not enough either, because a thousand near-identical strains are one observation, which is exactly what Neff down-weights. Then the nuance that matters most: usually degradation shows up as lower pLDDT and wider PAE, and that is genuinely good news because the model warns you, but it can also fail silently, producing a confident wrong answer that no metric in the output catches. Third failure mode, which is the silent one made concrete. Any method trained on the existing PDB carries a prior over known folds, and that prior can pull an ambiguous sequence towards a superficially plausible but wrong fold class, especially where templates are absent or misleading. Immunoglobulin folds, TIM barrels and Rossmann folds are hugely over-represented in training data; if your target genuinely belongs in the sparse region, the prior does most of the work. The symptom is a textbook-looking fold with moderate pLDDT and no clear region of failure, which is far harder to catch than a low-confidence blob. Defences: check whether the family has any solved structures at all, check whether reported templates are real homologs, and be honest in the write-up when you are in sparse territory.
-->

---

## Quick Check 9 — Vote (A · B · C · D)

**A disappointing prediction came from an MSA of 3,000 sequences, but ColabFold reports Neff = 6 (number of effective sequences). What is the best reading?**

- **A)** The MSA is deep, so the architecture must be the limitation
- **B)** Neff stops mattering once raw depth exceeds a thousand
- **C)** The low confidence must mean the protein is disordered
- **D)** Near-duplicate sequences add little; the effective MSA is thin

<!--
QUICK CHECK 9 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 9

**A disappointing prediction came from an MSA of 3,000 sequences, but ColabFold reports Neff = 6 (number of effective sequences). What is the best reading?**

- **A)** The MSA is deep, so the architecture must be the limitation
- **B)** Neff stops mattering once raw depth exceeds a thousand
- **C)** The low confidence must mean the protein is disordered
- **✓ D) Near-duplicate sequences add little; the effective MSA is thin**

> Why: Neff (number of effective sequences) down-weights redundancy: 3,000 near-identical strains are about six observations, on the steep part of the curve.

<!--
D is correct: Neff is the effective number of sequences after redundancy weighting, and a thousand near-identical strains count as one observation, so this target sits on the steep part of the quality-versus-depth curve. A reads raw depth instead of effective depth and blames the model for a data problem. B misreads the plateau, which is in Neff, not in raw sequence count. C jumps to disorder without a disorder predictor; a thin MSA lowers confidence on folded regions too, and can even fail silently with a confident wrong answer. Next: the fourth failure mode, that base predictions are apo.
-->

---

## Failure Mode Four: Base Predictions Are Apo

- Unless you use a specialised pipeline, you get an unmodified apo chain
- Metals, cofactors, ligands, PTMs and membrane context are all absent
- So a metal site may look collapsed and a lipid-facing helix odd
- Experiment moved on: it now confirms the one model a claim rests on
- The apo assumption: the site your project cares about is empty in the prediction

![](img/02_structure_prediction/s62_img53.webp)

<!--
Fourth failure mode, and the one that most directly affects your project. These are apo, ligand-free, cofactor-free, unmodified predictions unless you use specialised pipelines. Consequences you will actually meet. A zinc site predicted without its zinc often shows the coordinating residues roughly in place but with distorted geometry, because nothing is holding them. A phosphorylation-dependent conformational switch is predicted in whichever state the training data favoured. A transmembrane helix bundle predicted in vacuum may show polar side chains pointing where lipid should be. And a binding pocket may be partially collapsed, because apo and holo pocket shapes genuinely differ. That last point matters for the docking weeks: you will dock into a pocket that was never predicted with a ligand in it, so induced fit is something you handle deliberately rather than something the reference structure gave you. The 2024-25 co-folding generation, AlphaFold 3 plus the open-weight relatives Boltz, Chai-1 and Protenix, folds protein with DNA, RNA, ligands and ions in one pass, so you get holo rather than apo, and confidence bookkeeping extends to per-chain and per-entity scores while PAE remains the only output speaking about relative placement. But a co-folded pose is a prediction, not a measurement, and you still get one static structure. So answer the question students always ask. Prediction genuinely replaced the starting model and homology-scale hypotheses; a morning's work now gives a backbone good enough to reason about fold, domain boundaries, surface and a plausible pocket. It did not replace a ligand-bound state, a conformational ensemble, resolution-limited detail, or anything turning on metals, modifications or novel chemistry. Experiment moved from how we get a structure to how we confirm the one structure a claim rests on.
-->

---

## RMSD or TM-score: One Tail Changes the Story

- RMSD squares deviations, so one disordered tail can dominate the number
- Always state which atoms you superposed and how many actually aligned
- TM-score is length-normalised and saturating: above 0.5 is the same fold

![](img/02_structure_prediction/s63_img54.webp)

<!--
Once you have two structures you need a principled way to say how similar they are. RMSD after optimal superposition is the classic metric and its appeal is that it is in Angstroms, so 1.5 means something physical. Two problems: it is not scale-invariant, so a 600-residue protein posts a larger RMSD than a 100-residue one at the same quality, and it is exquisitely sensitive to outliers because deviations are squared. Work the example on the board. A 190-residue model whose 180-atom core sits 1.2 Angstroms from experiment and whose ten-residue tail, which you already know from the pLDDT trace is disordered, points 18 Angstroms away. The core contributes 259.2, the tail contributes 3240, so 5 percent of the residues supply 93 percent of the squared deviation. Global RMSD 4.29, core-only RMSD exactly 1.20. Identical coordinates, opposite conclusions, and this is the single most common way RMSD is misreported in student projects and in papers. Note that N is a choice you must state. Zhang and Skolnick fixed both weaknesses with TM-score: normalise by a length-dependent scale d0, and give each residue a saturating weight so a far-away outlier contributes nearly zero instead of dominating. Above about 0.5 means the same fold, above 0.9 near-identical, and TM-align does the alignment and the scoring together, so it handles a model spanning residues 24 to 311 against a crystal covering 30 to 305 with gaps. Read both numbers side by side and read the aligned length too, because TM-align reports RMSD only over residues it managed to align: TM-score 0.42 with RMSD 2.1 Angstroms is not a contradiction, it is a small shared substructure superimposing nicely while the folds differ. Finally, most teams have no experimental structure, so they compare AlphaFold2 against ESMFold. That is legitimate but weak: two methods share training data and can be wrong together, so agreement is evidence, not validation.

TM-align aligns and scores in one step, even when chain lengths differ. And two predictions agreeing is usable evidence, but it is never validation.
-->

---

## Quick Check 10 — Vote (A · B · C · D)

**Your model against experiment gives TM-score 0.42 and RMSD 2.1 A over the aligned residues. Which conclusion is defensible?**

- **A)** Near-identical structures, since the RMSD is only about 2 A
- **B)** Different folds; only a small substructure superposes well
- **C)** Same fold, since a TM-score of 0.42 is close enough to 0.5
- **D)** The metrics contradict each other, so one must be miscomputed

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 10

**Your model against experiment gives TM-score 0.42 and RMSD 2.1 A over the aligned residues. Which conclusion is defensible?**

- **A)** Near-identical structures, since the RMSD is only about 2 A
- **✓ B) Different folds; only a small substructure superposes well**
- **C)** Same fold, since a TM-score of 0.42 is close enough to 0.5
- **D)** The metrics contradict each other, so one must be miscomputed

> Why: TM-align reports RMSD only over residues it aligned; TM-score below 0.5 says the folds differ despite a flattering RMSD.

<!--
B is correct: TM-score above about 0.5 means the same fold, and 0.42 is below it, while the RMSD is computed only over the residues TM-align managed to align, so a small shared substructure can superpose nicely while the folds differ. A reads RMSD without the aligned length, the most common misreport. C treats the 0.5 threshold as negotiable and ignores the saturating, length-normalised design that makes TM-score the fold-level verdict. D mistakes two numbers answering different questions for a contradiction. Always report TM-score, RMSD and aligned length together. Next: committing to one reference structure and defending it in writing.
-->

---

## Committing to One Reference Structure

![](img/02_structure_prediction/s66_img55.webp)

<!--
This is the deliverable, so be precise. By the end of this afternoon you will have written a short quality assessment and picked one specific file as the fixed reference your team commits to. The documentation matters as much as the choice: file name, model rank, chain, residue range kept or trimmed, mean and minimum pLDDT, the PAE block structure if there is any, clashscore and Ramachandran numbers, and any TM-score against experiment. Two teams with the same target can legitimately choose differently; an undocumented choice is what is unacceptable. Rank your evidence honestly in the memo. Agreement with an experimental structure is the strongest line and is simply unavailable for many targets; independent geometry validation is always available and cheap; self-confidence is always available and weakest exactly on the out-of-distribution targets where you need it most. Use all three and report the weakest link rather than the most flattering number. Now the reason a merged lecture ends here. Everything downstream inherits this one file. If a binding-site loop is modelled at pLDDT 55, the pocket shape is wrong by a couple of Angstroms, the docking in Weeks 5 and 6 optimises poses into a pocket that does not exist, the simulations faithfully equilibrate a wrong starting structure, and the capstone reports false precision. Uncertainty compounds and never shrinks. That is also why you freeze it: change the reference in Week 6 and every earlier analysis silently refers to different coordinates. If you must change it, do so deliberately, say so in writing, and re-run what depends on it.

On-slide points (now shown in the card): One file, one chain selection, documented provenance, frozen for Weeks 3-6 | Not the best-looking model, but the one your written assessment defends | Docking, design and simulation inherit it, so its errors set the ceiling
-->

---

<!-- _class: lead -->

## Section 6 of 5 · Alphafoldology hacks

---

## Where to Generate a Model: Five Routes

- Check AlphaFold-DB first: 200M+ precomputed models, coloured by pLDDT
- ColabFold on Google Colab: fast MMseqs2 MSA, many model types
- AF3 server (alphafoldserver.com): proteins, ligands, nucleic acids, ions; 20 jobs/day
- Foldify on e-INFRA / MetaCentrum, or ChimeraX and Rowan for local and co-folding runs

![](img/02_structure_prediction/s68_img56.webp)
<span class="cite">AlphaFold Protein Structure Database, EMBL-EBI / Google DeepMind (CC BY 4.0)</span>

<!--
AlphaFold-DB holds a precomputed model for most UniProt sequences, coloured by pLDDT; look there before you run anything. When you must predict: ColabFold is the fast MMseqs2 route on Colab; the AF3 server at alphafoldserver.com co-folds proteins with ligands, nucleic acids and ions but caps you at 20 jobs/day; Foldify runs on the Czech e-INFRA/MetaCentrum; ChimeraX (AlphaFold/ESMFold/Boltz) and Rowan (Chai-1, Boltz) cover local GPU and co-folding.
-->

---

## Foldify

- On metacentrum
- https://foldify.cloud.e-infra.cz

![](img/02_structure_prediction/s69_img57.webp)

---

## Co-folding: Complexes, Ligands, Ions, Nucleic Acids

- AF3, Boltz and Chai co-fold the whole assembly in one run
- Boltz-2 also predicts a binding affinity alongside the pose
- Co-folding several ligands can rank which one binds, and where
- Confirm against known actives: a confident pose is not proof of binding

![](img/02_structure_prediction/s70_img58.webp)
<span class="cite">Own AlphaFold Server prediction run (Google DeepMind)</span>

<!--
The AF3 generation co-folds the whole assembly at once — protein chains, ligands, ions and nucleic acids together — rather than docking into a rigid pocket. Boltz-2 adds a predicted affinity next to the pose, and co-folding a handful of ligands can triage which binds and in which pocket. Treat all of it as a hypothesis to check against known actives and chemistry.
-->

---

## Context Matters: Supply Ions and Lipids

- Missing cofactors give wrong or low-confidence models
- A G-quadruplex needs K+: adding the ions raises confidence sharply
- Membrane proteins model better when lipids are present (AF3)
- Tell the model the biological context; do not assume it infers it

![](img/02_structure_prediction/s71_img59.webp)

- Without K+ ions With K+ ions – higher confidence

![](img/02_structure_prediction/s71_img60.webp)

<!--
The model only sees what you give it. A G-quadruplex folded without K+ is low-confidence and often wrong; add the potassium ions and confidence jumps. Membrane proteins behave better when lipids are supplied (Ovchinnikov, for AF3). Encode the biological context explicitly rather than hoping the network supplies the missing cofactor.
-->

---

## Add Lipids! — AlphaFold 3 Membrane Context

![](img/02_structure_prediction/s72_img61_berka_af3_lipids.webp)
<span class="cite">Own AF3 CYP2E1 + lipid membrane tests — K. Berka (CC BY 4.0); micellization effect cf. F. J. Enguita (2024)</span>

---

## AF3 + lipids

![](img/02_structure_prediction/af3_lipids_domain_separation.svg)
<span class="cite">Own schematic illustrating lipid-context domain separation; cf. S. Ovchinnikov (2024) (CC BY 4.0)</span>

- Sergey Ovchinnikov - Boston Protein Design and Modeling Club - https://www.youtube.com/watch?v=qjFgthkKxcA

---

## Hacks: Linkers and Multi-Ligand Co-folding

- A poly-Ser linker can coax single-chain tools to model a dimer
- BioEmu emulates MD-like ensembles, but only one chain at a time
- Multi-ligand co-folding triages candidate pockets
- Watch ligand stereochemistry in every co-folded pose
- https://colab.research.google.com/github/sokrypton/ColabFold/blob/main/BioEmu.ipynb
- Sarah Lewis et al. Scalable emulation of protein equilibrium ensembles with generative deep learning. Science 389, eadv9817(2025). DOI:10.1126/science.adv9817

![](img/02_structure_prediction/s74_img67.png)
<span class="cite">BioEmu mascot — Microsoft Research / ColabFold (MIT)</span>

<!--
Two field tricks. A poly-serine linker joins two copies into one chain so a single-chain tool (e.g. BioEmu, which emulates MD ensembles) is forced to model the dimer interface. And co-folding several ligands at once lets the model rank candidate pockets. Both are hacks around tool limits, so check the stereochemistry of every co-folded ligand before trusting the pose.
-->

---

## Beware Ligand Hallucinations

- Co-folded ligands can be placed confidently yet be chemically wrong
- Hard-ligand benchmark sets (Dehaen, LiH) expose the failures
- Always check bonds, stereochemistry and the known binding mode
- Treat a co-folded complex as a hypothesis, not a result

![](img/02_structure_prediction/ligand_hallucination_boltz.png)
<span class="cite">Own RDKit schematic illustrating co-folding ligand hallucinations; cf. W. Dehaen LiH benchmark (CC BY 4.0)</span>

<!--
Co-folding will happily place a ligand with high apparent confidence in a pose that is chemically impossible: wrong connectivity, inverted stereocentres, or a binding mode no experiment supports. Wim Dehaen's 'hard ligand' (LiH) set collects cases that break current tools. Always inspect bonds and stereochemistry and compare to the known binding mode.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ Coevolving MSA column pairs are 3D distance restraints; the Evoformer learns to read them both ways
- ✓ ESMFold moves the evolutionary data dependency from query time to training time, at a modest cost
- ✓ pLDDT is per-residue and PAE is pairwise; never average them into one project-level number
- ✓ Low pLDDT can be correct biology, so diagnose disorder with IUPred or metapredict before trimming
- ✓ Confidence is opinion and geometry is evidence, and a clean model can still be a wrong fold
- ✓ Your reference structure choice today sets the accuracy ceiling for Weeks 3 to 6

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 2 Workshop — Workshop: Judge the Models, Then Fix Your Reference

- Prediction is precomputed today: ranked AF2 models, PAE JSONs and ESMFold models are shipped
- Read pLDDT and PAE properly, then cross-check every low-confidence stretch against a disorder predictor
- Validate geometry with Ramachandran and clashscore, and score similarity with TM-align
- Leave with one frozen reference structure per target and the memo that defends it

<!--
So: coevolution became something a network learns for itself, and confidence became something you have to read rather than average. This afternoon you do the reading. We are not running any prediction, because a live MMseqs2 queue plus five AlphaFold2 models does not fit in ninety minutes and the interesting work is not the waiting. You get ranked models with their scores JSONs and an ESMFold model for the demo protein, and the same bundle for a second, harder target so each team has something of its own to judge. Six steps: build the confidence table, plot the trace and the PAE matrix, cross-check the low-confidence ranges against metapredict, run Ramachandran and clashscore, run TM-align against experiment and between the two methods, and then build the decision matrix and commit. The last step is the one that matters, because the file you name today is the file that docking, design and simulation all inherit, so record the residue ranges you trim and the numbers behind the choice. Running your own full-length target end to end is the take-home extension.
-->

---

## Key References

- Jumper, J. et al. (2021). Highly accurate protein structure prediction with AlphaFold. Nature, 596, 583-589.
- Lin, Z. et al. (2023). Evolutionary-scale prediction of atomic-level protein structure with a language model. Science, 379, 1123-1130.
- Mirdita, M. et al. (2022). ColabFold: making protein folding accessible to all. Nature Methods, 19, 679-682.
- Williams, C.J. et al. (2018). MolProbity: More and better reference data for improved all-atom structure validation. Protein Science, 27, 293-315.
- Ruff, K.M. & Pappu, R.V. (2021). AlphaFold and Implications for Intrinsically Disordered Proteins. Journal of Molecular Biology, 433, 167208.
- Zhang, Y. & Skolnick, J. (2004/2005). Scoring function for automated assessment of protein structure template quality / TM-align. Proteins.
- Morcos, F. et al. (2011). Direct-coupling analysis of residue coevolution captures native contacts across many protein families. PNAS, 108, E1293-E1301.
