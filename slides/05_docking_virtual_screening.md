---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 05 · Docking and Structure-Based Virtual Screening

## Module 3: Docking & Simulation

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**A docking run reports its top pose at -9.6 kcal/mol. What does that number most defensibly tell you?**

- **A)** The compound binds the target with roughly 90 nM affinity
- **B)** This pose ranks better than the others on this scoring function
- **C)** The pose is within 2 A of the true crystal binding mode
- **D)** The compound will be active in a cell assay

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Opener

**A docking run reports its top pose at -9.6 kcal/mol. What does that number most defensibly tell you?**

- **A)** The compound binds the target with roughly 90 nM affinity
- **✓ B) This pose ranks better than the others on this scoring function**
- **C)** The pose is within 2 A of the true crystal binding mode
- **D)** The compound will be active in a cell assay

> Why: A docking score is an ordinal ranking device on one preparation, not a measured affinity or a guarantee of the geometry.

<!--
The whole lecture turns on this. B is right because a Vina number is an empirical score fitted by regression; the only defensible reading is that this pose scores better than another on the same function and the same receptor preparation. A is the classic trap: inverting -9.6 kcal/mol with RT gives about 90 nM, but the function's benchmark error is one to two log units, so that Kd is a number nobody promised. C confuses affinity with pose correctness, which is what DiffDock confidence, not the Vina score, estimates. D forgets that plausible in silico is roughly one hit in ten at the assay. This sets up section 1's argument that posing is easier than scoring.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Trace the structure-based pipeline from a prepared structure to a ranked, defensible hit list
2. Read Fpocket and P2Rank output together and treat druggability as a spectrum, not a label
3. Set a Vina box from a detected pocket and outline the terms the Vina score sums
4. Say what a DiffDock confidence score is, what it is not, and why it is not an affinity
5. Explain why posing is largely solved while scoring is not, and use scores only to rank
6. Build a consensus rank over different feature representations and pick a metric your benchmark supports

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **The Structure-Based Pipeline and Pocket Detection** — *8 slides · 2 quick checks*
2. **Molecular Representations and Classical Docking** — *7 slides · 2 quick checks*
3. **Deep-Learning Docking: DiffDock and EquiBind** — *4 slides · 2 quick checks*
4. **Why Scoring Is the Hard Part, and the Scoring Landscape** — *6 slides · 2 quick checks*
5. **Benchmarks, Consensus Scoring and Enrichment** — *5 slides · 2 quick checks*

<!--
The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 5 · The Structure-Based Pipeline and Pocket Detection

*8 slides · 2 quick checks*

---

## 1

![](img/05_docking_virtual_screening/s07_img01.png)

- SBDD's Core Bet: The Structure Tells You What Binds
- One 3D structure, experimental or predicted, is the whole starting point
- From its shape and chemistry, design molecules that fit the pocket
- Week 2 gave you that reference structure; this week we spend it
- Complementarity is the hypothesis: concavity plus chemistry gives affinity

<!--
Structure-based drug design uses an experimental or predicted 3D structure of a target, an AlphaFold model or a crystal structure, exactly what we have been building since Week 2, to rationally identify or design molecules that bind it. That is a strong bet. It says that if I can see the shape of a cavity and the chemistry lining it, I can reason about which molecules will sit in it. Ask the room what the alternative is: ligand-based design, where you have actives but no structure and you work by analogy. We are in the structure-based regime because Week 1's target-selection criteria required a target with both a structure gap and documented ligands. Everything today is downstream of the reference structure each team curated in Week 2, and if that structure is wrong in the pocket, nothing downstream can repair it. Frame the whole lecture now, because it has one argument running through it. Getting the geometry roughly right, the posing problem, is largely a solved craft. Deciding which of two molecules binds more tightly, the scoring problem, is not solved, and that asymmetry is why a docking score is a ranking device rather than a measured affinity. Note also that the ligand here is drawn small and drug-like on purpose. That assumption fails for the protein binders you designed in Week 4, which is why section 3 ends with a tool-selection matrix rather than a recipe.

Figure caption: The SBDD premise: a concave pocket on a known structure and a ligand that fits it
-->

---

## 1

![](img/05_docking_virtual_screening/s08_img02.png)

- Six Stages From Target Structure to Ranked Hits
- Six stages: prepare, find site, dock, score, rank, then test in vitro
- Docking and scoring are separable problems tools bundle into one number
- It is a loop: assay SAR sends you back with new analogues

<!--
The canonical pipeline is: target structure preparation, binding site identification, virtual screening or docking of candidate ligands, pose and affinity scoring, hit prioritisation, and finally experimental validation. Draw attention to two things. First, it is a loop, not a line: assay results generate structure-activity relationships that send you back to the library with new analogues, and in a real project you go round three or four times. Second, pose prediction and affinity prediction are different tasks that most software reports as one number. A tool can place a ligand almost perfectly and still rank it tenth. We meet that split explicitly in section 4, when we compare Vina's kcal/mol with DiffDock's confidence and then take scoring apart properly. I highlight stage one because structure quality matters disproportionately: garbage in, garbage out is not a slogan here, it is the dominant error term. The same pipeline logic extends to protein and peptide binders such as Week 4's RFdiffusion designs, but the search space, the representation and the scoring all change. One practical note for this afternoon: the first three boxes of this pipeline arrive precomputed in your workshop directory, because a prepared receptor, a pocket and a docked library cannot be produced inside ninety minutes. Your session lives in the last two boxes, where the judgement is.

Note the whole accuracy of the pipeline is bounded at stage one, receptor preparation, not at the fancy scoring stage.
-->

---

## 1

![](img/05_docking_virtual_screening/s09_img03.png)

- Garbage In, Garbage Out: Preparing the Receptor
- Missing loops, wrong protonation, stray waters, alt conformers all propagate
- Protonation is chemistry, not bookkeeping: His tautomers flip H-bond direction
- Waters and alt conformers are judgement calls; make each one consciously

<!--
Four failure modes, each of which I have seen sink a student project. Missing loops: crystal structures routinely omit disordered loops, and if one of them caps your pocket, the docking box leaks into solvent and everything scores implausibly well. Protonation: at pH 7.4 a histidine can be neutral in two tautomers or protonated on both nitrogens, and that changes whether it donates or accepts a hydrogen bond. Waters and ions: crystallographic waters that bridge ligand and protein are effectively part of the pocket, and stripping a catalytic zinc turns a metalloenzyme into a hole. Alternate conformers: PDB files carry altloc A and B side chains, and a rotated gatekeeper side chain can open or close a subpocket entirely. There is no single right answer for each. The point is to make each decision consciously and write it down, because otherwise you cannot explain your own results later. Then keep the compounding picture in mind. Start with a good AlphaFold model at global pLDDT 90; recall from Week 2 that pLDDT is per residue, so a pocket lined by two loops at pLDDT 60 is less certain than the global number suggests. Pocket detection hands you a ranked list of hypotheses. Pose prediction is right for perhaps half of blind cases on good benchmarks. Affinity ranking is worse still. By the time you reach a cell assay, plausible in silico means roughly one hit in ten if you are lucky. Two lessons: never report a single docking score as a measurement, and invest at the left of the pipeline, because an hour spent fixing protonation buys more than a week of extra exhaustiveness.

An hour spent fixing protonation buys more than a week of extra exhaustiveness.
-->

---

## A Pocket Is Concavity Plus Complementary Chemistry

![](img/05_docking_virtual_screening/s10_img04.webp)

<!--
Write the definition down, because both halves matter. Concavity gives you burial: the more of the ligand's surface the protein wraps, the more hydrophobic surface leaves water, and that desolvation term is the biggest single driver of affinity for drug-like molecules. Chemistry gives you specificity: hydrogen-bond donors and acceptors in defined positions are why a kinase inhibitor picks one kinase out of five hundred. A purely hydrophobic groove binds greasy things promiscuously; a purely polar dish binds nothing but water. Two cautions. A pocket is not necessarily a functional site, since allosteric and cryptic pockets are real drug targets and some large cavities are simply structural. And pocket finders are rankers: Fpocket will happily hand you thirty pockets on a 40 kDa protein. Your job is to combine the ranking with what you know about the biology, which for your teams means the documented ligand binding site from the Week 1 literature search. The workshop ships a pocket-annotated receptor, so your first task this afternoon is exactly this act of judgement: does the shipped top pocket coincide with the site the literature describes, and if not, which one do you trust and why.

A pocket is not necessarily a functional site: allosteric and cryptic pockets are real drug targets too.

Summary bullets (moved off-slide): A pocket is concavity plus complementary chemistry, and both halves matter
Hydrophobic burial pays the desolvation; placed donors give the specificity
Detection tools return ranked candidates, never one ground-truth site
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**Fpocket ranks a deep pocket top while P2Rank ranks a shallow surface patch top. What is the most defensible next step?**

- **A)** Trust Fpocket, because geometric methods need no training data
- **B)** Trust P2Rank, because learned methods are always more accurate
- **C)** Compare both against the documented ligand site from the literature
- **D)** Average the two pocket rankings into a single combined score

<!--
QUICK CHECK 1 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 1

**Fpocket ranks a deep pocket top while P2Rank ranks a shallow surface patch top. What is the most defensible next step?**

- **A)** Trust Fpocket, because geometric methods need no training data
- **B)** Trust P2Rank, because learned methods are always more accurate
- **✓ C) Compare both against the documented ligand site from the literature**
- **D)** Average the two pocket rankings into a single combined score

> Why: Pocket finders are rankers, not oracles; the tie-breaker is your Week 1 knowledge of where ligands actually bind.

<!--
C is right because both tools return ranked hypotheses, and the biology, the documented binding site from the literature search, is what decides which pocket to trust when they disagree. A over-trusts geometry: Fpocket is blind to chemistry and will happily rank a deep but polar void that no drug-like ligand tolerates. B over-trusts learning: P2Rank is strong but not infallible, and disagreement often means it found a shallow chemically attractive patch worth weighing, not dismissing. D invents a false operation: the two rankings use different primitives and are not on a common scale to average. This leads into druggability as a spectrum on the next slides.
-->

---

## 1

![](img/05_docking_virtual_screening/s13_img05.png)

- Fpocket and P2Rank: Geometry Versus Learned Sites
- Fpocket is purely geometric: alpha spheres inscribed between atoms
- P2Rank classifies surface points for ligandability with a random forest
- Run both: agreement is a strong signal and disagreement is informative
- Both take seconds, so there is no excuse for running only one

<!--
Fpocket, Le Guilloux, Schmidtke and Tuffery 2009, is the classic geometric detector and worth understanding because the primitive is simple. An alpha sphere touches four or more protein atoms and contains no atom inside it, so it is inscribed in the empty space between atoms. Very small spheres sit inside the protein core where nothing can bind; very large ones sit out in bulk solvent on flat surface. Fpocket keeps a middle band, by default roughly 3.0 to 6.0 angstrom radius, which is precisely the geometry of a cavity that could hold a drug fragment. Neighbouring spheres are clustered, each cluster becomes a pocket, and pockets are ranked by volume, apolar sphere fraction and sphere density. The virtue is that no training data is needed, so it works on a brand-new AlphaFold model of a family nobody has crystallised. The weakness is that it sees geometry only, and cannot tell you a cavity is lined with charges no drug-like ligand will tolerate. P2Rank, Krivak and Hoksza 2018, inverts the logic. It takes points on the solvent-accessible surface, describes each by the chemistry and geometry of its neighbourhood, residue types nearby, hydrophobicity, atom density, protrusion, and trains a random forest to predict whether ligand atoms are usually found there. High-scoring points are clustered and cluster centres become ranked pockets, so cavity geometry is never assumed. Training used curated sets such as CHEN and CryptoSite, so it has learned what real ligand-binding surface looks like. In practice run both. When they disagree, usually P2Rank has found a shallow but chemically attractive patch, or Fpocket a deep but polar void.

Figure caption: Fpocket in four steps, and P2Rank as the supervised alternative beside it
-->

---

## 1

![](img/05_docking_virtual_screening/s14_img06.png)

- Alpha Spheres: How Fpocket Sees a Cavity
- An alpha sphere touches four atoms and contains no atom
- Radius 3.0 to 6.0 Å keeps cleft-sized spheres
- Buried voids are too small, bulk solvent too large

<!--
Alpha spheres are the geometric primitive behind Fpocket. Spheres that touch four atoms with no atom inside come from the Voronoi vertices; only spheres with radius 3.0-6.0 A are kept, which discards tiny buried voids (too small) and open solvent (too large). Kept spheres that neighbour each other are clustered into candidate pockets.
-->

---

## 1

![](img/05_docking_virtual_screening/s15_img07.png)

- How P2Rank Works: Score Points, Then Cluster
- Evenly spaced surface points, 35 features each from atoms within 6 Å
- Protrusion (atoms within 10 Å) is the most important feature
- A 200-tree random forest scores points; clusters rank by summed squared scores

<!--
P2Rank (Krivak & Hoksza, J Cheminform 2018, 10:39) predicts ligand-binding sites with machine learning on points of the solvent-accessible surface. (1) Points are placed regularly on the solvent-accessible surface (double cubic lattice method). (2) Each point gets a feature vector of 35 physico-chemical, geometric and statistical descriptors; atom properties within a 6 A neighbourhood are projected onto the point with a linear distance weight. The most important feature is protrusion: the number of protein atoms within a 10 A sphere around the point (a burial proxy); a protrusion-only variant already performs well. (3) A random forest (default model: 200 trees, no depth limit) predicts a ligandability score for every point. (4) Points with high scores are clustered by single-linkage clustering with a 3 A cut-off; each cluster is one predicted pocket. (5) Pockets are ranked by the sum of squared ligandability scores of their points. Speed: under about 1 s for a protein of ~2500 atoms on one CPU core; command line: prank predict -f protein.pdb. Benchmarks in the paper: trained on CHEN11, tested on COACH420 and HOLO4K, success = pocket centre within 4 A of a ligand atom (top-n and top-n+2); P2Rank outperformed Fpocket, SiteHound, MetaPocket 2.0 and DeepSite. Not shown on the slide because it is in the paper's supplement or code: probe radius, point density, score cut-off and the full feature list. Schematic figure, not real P2Rank output.
-->

---

## 1

![](img/05_docking_virtual_screening/s16_img08.png)

- Druggability Is a Spectrum, Not a Yes or No Label
- Composite score blending volume, enclosure, hydrophobicity and polarity
- A kinase ATP site scores 0.7-0.9; a flat interaction patch under 0.2
- Some proteins have no druggable pocket, and that is a legitimate answer

<!--
Druggability scores combine pocket volume, hydrophobicity, enclosure and polarity to predict whether a pocket can bind a drug-like small molecule with reasonable affinity. Volume has a sweet spot: a 150 cubic angstrom pocket takes a fragment but not a lead, while a 2000 cubic angstrom cavity lets a ligand rattle around, losing entropy without gaining contacts. Enclosure asks how much of the ligand the protein wraps, and it is the strongest correlate of achievable affinity. Hydrophobicity supplies the desolvation driving force. Polar partners supply specificity, but every unsatisfied donor or acceptor you bury costs you. The headline is that this is a spectrum. A pocket at 0.83 is a good bet, at 0.45 a gamble worth trying, at 0.1 you should be thinking about a biologic instead. Make the contrast concrete with two real surfaces. The kinase ATP site is the textbook case: a cleft between the N and C lobes, hydrophobic gatekeeper and hinge walls, hinge backbone donors and acceptors that every Type I inhibitor exploits, roughly 500 cubic angstroms, high enclosure, druggability around 0.8. A typical protein-protein interaction patch is the opposite: one and a half to two thousand square angstroms of flat, solvent-exposed surface, no deep cavity, a polar and charged rim, so detectors rank it far down or fail to call it at all. That is not a tool failure, it is the tools telling you the truth: this surface is not built for a 350 dalton ligand. The right modality there is an antibody, a peptide or a designed binder like your Week 4 outputs.

Volume has a sweet spot: too small binds only fragments, too large lets a ligand rattle and lose entropy.
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**A candidate pocket scores 0.45 on Fpocket druggability. Which reading is most defensible?**

- **A)** A gamble worth trying, between a strong pocket and an undruggable one
- **B)** Undruggable, so the target should be abandoned immediately
- **C)** A certain hit, comparable to a kinase ATP site at 0.8
- **D)** Meaningless, because druggability is really a yes or no label

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 2

**A candidate pocket scores 0.45 on Fpocket druggability. Which reading is most defensible?**

- **✓ A) A gamble worth trying, between a strong pocket and an undruggable one**
- **B)** Undruggable, so the target should be abandoned immediately
- **C)** A certain hit, comparable to a kinase ATP site at 0.8
- **D)** Meaningless, because druggability is really a yes or no label

> Why: Druggability is a spectrum: 0.83 is a good bet, 0.45 a gamble worth trying, 0.1 a case for a biologic instead.

<!--
A is right because the slide frames druggability as a continuum, and 0.45 sits between a confident pocket and an undruggable surface, so it is a reasonable but uncertain bet. B is too pessimistic: 0.45 is well above the roughly 0.2 of a flat interaction patch, so it is not hopeless. C is too optimistic: a kinase ATP site scores 0.7-0.9 with high enclosure, far above 0.45. D denies the whole point of the slide, that the score is a spectrum rather than a binary flag. Bridge: this judgement over pocket quality feeds the representations and docking box we turn to in section 2.
-->

---

<!-- _class: lead -->

## Section 2 of 5 · Molecular Representations and Classical Docking

*7 slides · 2 quick checks*

---

## 2

![](img/05_docking_virtual_screening/s20_img09.png)

- Five Representations, Five Different Jobs
- Five representations, five jobs; you choose by the task at hand
- Only the 3D conformer has coordinates; the others are all topological
- Canonicalise SMILES before you deduplicate, or you dock a compound twice

<!--
Work down the table. SMILES is a compact linear string encoding of a molecular graph, atoms, bonds, rings and stereochemistry, and it is what every chemical database speaks. Two properties matter downstream. It is not unique unless canonicalised, so before you deduplicate a library you must canonicalise, otherwise you dock the same compound four times under four vendor names. And it is topological, not geometric: there are no coordinates in the string, so RDKit's EmbedMolecule plus an MMFF minimisation is a mandatory step before docking, not an optional one. Molecular graphs put atoms as nodes and bonds as edges with features attached, atom type, hybridisation, formal charge, aromaticity, bond order. This is the native input for graph neural networks including EquiBind and DiffDock's ligand encoder, so if you want to know what those models see, it is this plus coordinates. Fingerprints such as ECFP or Morgan, and the 166 MACCS keys, are fixed-length bit vectors over local substructure environments, and they enable fast similarity search and serve as features in classical machine learning and QSAR. Descriptors, molecular weight, logP, TPSA, donor and acceptor counts, rotatable bonds, are scalar physicochemical properties used for filtering and as cheap features. The key intuition is that each step down the table throws information away deliberately. A fingerprint cannot be turned back into a molecule; a descriptor vector cannot even tell you the atom count. That loss is the price of comparing a million compounds in a second, and the workshop's shipped ligand table is exactly this: descriptors plus fingerprints beside each prepared conformer.

DiffDock and EquiBind consume graphs plus geometry, never flat fingerprints.
-->

---

## 2

![](img/05_docking_virtual_screening/s21_img10.png)

- Hashed Atom Environments, Then Tanimoto Similarity
- ECFP4: hash each atom's environment at radius 0, 1, 2 into 1024-2048 bits
- Tanimoto is shared bits over union; about 0.85 means the same scaffold
- Use it to check your library is not four copies of one series

<!--
First how the bits are made. Round zero: identify every atom by element, degree, charge, ring membership and attached hydrogens. Round one: hash each atom's identifier together with the sorted identifiers of its neighbours. Round two: repeat, so each identifier covers two bonds out. Collect all identifiers, hash each modulo the fingerprint length, set that bit. That is ECFP4, where the 4 is the diameter, so radius 2, Rogers and Hahn 2010. Two consequences: different substructures can collide on one bit, frequent but tolerable at 2048 bits, and the hash is one-way, so you cannot read a molecule out of a fingerprint. MACCS keys are the interpretable alternative. Now similarity. Tanimoto, also Jaccard, is intersection over union: A has 62 bits, B has 58, they share 31, union 89, T equals 0.35, probably a shared ring system and nothing more. Calibrate, because intuition is wrong: above about 0.85 means the same scaffold with one substituent changed. This underwrites the similarity principle, that similar structures tend to share activity. Tend to. Activity cliffs, where one methyl costs a hundredfold, are what docking is supposed to catch. Two uses for the rest of the week. Fingerprint similarity is how property-matched decoys are kept topologically distinct from actives, which becomes the central benchmarking trap in section 5. And descriptors are how you order a cascade by cost: computing weight, logP, TPSA and donor and acceptor counts for a hundred thousand SMILES takes RDKit under a minute, while docking them takes CPU-days, so Lipinski-style filters go first as triage, never as a verdict on a molecule.

Folding collides bits and the hash is one-way, so you cannot read a molecule back out of a fingerprint.
-->

---

## 2

![](img/05_docking_virtual_screening/s22_img11.png)

- ECFP: Growing Neighbourhoods Become Bits
- Each atom is described at radius 0, 1 and 2
- Every environment is hashed to one bit position
- Hashes can collide, so the fold size matters

<!--
ECFP4 (Morgan radius 2): start with each heavy atom, then repeatedly add the neighbouring atoms to the environment up to two bonds away. Each environment is hashed to an integer and folded into a bit vector of 1024-2048 positions; different environments occasionally collide on the same bit. Tanimoto similarity then compares the bit sets of two molecules.
-->

---

## Quick Check 3 — Vote (A · B · C · D)

**Two library compounds have an ECFP4 Tanimoto of 0.35. What does this most defensibly indicate?**

- **A)** They are the same scaffold with a single substituent changed
- **B)** They likely share only a ring system, at most a weak analogy
- **C)** They are guaranteed to have essentially identical activity
- **D)** One is simply a non-canonicalised duplicate of the other

<!--
QUICK CHECK 3 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 3

**Two library compounds have an ECFP4 Tanimoto of 0.35. What does this most defensibly indicate?**

- **A)** They are the same scaffold with a single substituent changed
- **✓ B) They likely share only a ring system, at most a weak analogy**
- **C)** They are guaranteed to have essentially identical activity
- **D)** One is simply a non-canonicalised duplicate of the other

> Why: Calibrated on ECFP4, about 0.85 means the same scaffold; 0.35 is a weak analogy, likely just a shared ring system.

<!--
B is right because Tanimoto must be calibrated: on ECFP4 about 0.85 signals the same scaffold, roughly 0.4 a weak analogy, so 0.35 means the molecules share little beyond a ring system. A misreads the scale, mistaking a weak analogy for a near-identical pair. C over-reads the similarity principle: similar structures tend to share activity, but only tend to, and activity cliffs break it outright. D is wrong because a true duplicate would give Tanimoto near 1.0 after canonicalisation, not 0.35. This underwrites the decoy design that becomes the benchmarking trap in section 5.
-->

---

## 2

![](img/05_docking_virtual_screening/s25_img12.png)

- Turning the Top Pocket Into a Vina Search Box
- The box is the only thing pocket detection actually hands to docking
- Centre from the alpha-sphere centroid; size is pocket extent plus a pad
- Get it wrong and every downstream number describes the wrong protein

<!--
This is the arithmetic behind the pocket.conf file you will be handed, so do it once here slowly. Top-ranked pockets define the docking search box, its centre coordinates and its size, for site-specific docking. Fpocket writes out the alpha spheres of each pocket as a PDB-format file, so the centroid is just the mean of those sphere centres, and the extent is the bounding box. Pad by roughly 4 angstroms per side: the ligand centre may be optimally placed slightly off the pocket centre, the molecule needs room to rotate, and real ligands often have a tail out in solvent. Do not overpad, because every extra angstrom of box edge is search space you pay for in runtime and in false positives elsewhere on the surface. Two practical warnings. First, check visually in PyMOL or ChimeraX that the box actually encloses the known ligand site; a thirty-second look catches most disasters, and that check is workshop step one. Second, record the box in your notes, because a docking result without its box is not reproducible. Note the last line of the worked example: a site-specific box is about seventeen times smaller in volume than a blind box round a 40 kDa protein, which is the whole argument for spending your compute on exhaustiveness rather than on searching the entire surface.

A site-specific box is about seventeen times smaller in volume than a blind box round a 40 kDa protein.
-->

---

## 2

![](img/05_docking_virtual_screening/s26_img13.png)

- Why the Vina Box Beats a Blind Search
- Pocket extent plus 4 Å padding sets the box edge
- A 24 Å cube against a protein-sized blind box
- Less search space means fewer wasted poses

<!--
Schematic (not to scale in the left panel): the blind box covers the whole protein (about 62 A per side), the site box is the 24 A cube from the worked example. The volume ratio is about 17-fold, so site-specific docking spends its search effort where the ligand can actually bind. Inset: longest sphere-cluster extent 15.4 A plus 4 A padding on each side gives 23.4 A, rounded up to 24 A.
-->

---

## 2

![](img/05_docking_virtual_screening/s27_img14.png)

- Monte Carlo Restarts Plus BFGS Local Refinement
- Variables: 3 translations, 3 rotations, one angle per rotatable bond
- Coarse enumeration would need about 10^14 poses, some 22 CPU-years
- So Vina samples: perturb, BFGS descent, Metropolis accept, restart
- Report exhaustiveness and seed, or your numbers cannot be reproduced

<!--
Classical docking treats pose prediction as optimisation over ligand translation, rotation and torsions, with the receptor rigid by default. Count the variables for a 350 dalton ligand with six active rotatable bonds: three plus three plus six, twelve continuous degrees of freedom. Now try to enumerate. One angstrom translational steps in a 24 angstrom cube is about 1.4 times ten to the four positions, and a deliberately coarse thirty-degree grid over three Euler angles and six torsions is another five times ten to the nine, so about ten to the fourteen poses for one ligand. At ten microseconds a score that is roughly twenty-two CPU-years, for a grid far too coarse to resolve a hydrogen bond, and you wanted to screen sixty thousand compounds. So no docking program enumerates; they all sample. Vina combines a global stochastic search in the iterated local search family with gradient-based refinement: start from a random pose in the box, perturb translation, orientation and torsions, run a BFGS-like quasi-Newton minimisation using the analytic gradient of the scoring function, accept or reject the new minimum by a Metropolis rule, then restart from a fresh random pose. The figure is exactly that: Monte Carlo jumps between basins, BFGS sliding to the bottom of whichever basin it landed in. Restarts are independent, so they parallelise perfectly. Exhaustiveness is the number of restarts, and the experiment worth internalising is ten seeds at exhaustiveness 8, 16 and 32: the spread of the best score collapses from over two kcal/mol to a couple of tenths while the median barely moves. You buy reproducibility, not better physics. Use 8 for a coarse pass, 32 with several seeds for anything you report.

Figure caption: Vina's search: random Monte Carlo jumps between basins, gradient descent within them
-->

---

## 2

![](img/05_docking_virtual_screening/s28_img15.png)

- The Vina Score: Six Numbers Over Atom Pairs
- Sum over atom pairs of five distance terms, weights fit once on PDBbind
- Repulsion +0.840 dominates; H-bond -0.587 per qualifying pair
- No charges, no explicit water, no H-bond angle, no receptor flexibility

<!--
AutoDock Vina, Trott and Olson 2010, uses an empirical scoring function with steric, hydrophobic and hydrogen-bonding terms fitted to measured affinities. Everything depends only on pairwise surface distance: no explicit solvent, no charges, no H-bond angle. That is why it scores tens of thousands of poses a second, and why it is approximate. The weights were fitted once on PDBbind and are global constants; your target was not in that fit. Look at the magnitudes. Repulsion at +0.840 is largest because clashes must be forbidden. H-bond at -0.587 is large per pair but few pairs qualify, while gauss1 at -0.0356 is tiny per pair and sums over hundreds of contacts, as does hydrophobic at -0.0351, which is why buried apolar surface dominates most Vina scores and why big greasy molecules score well. The denominator stops floppy molecules winning by atom count: dividing by one plus 0.0585 times the active rotatable bonds is the only entropy present. Then ask what is missing. No charge, so a salt bridge scores like a neutral contact. No water, so displacing an ordered water is free. No H-bond angle, so a bad donor scores like a perfect one. No receptor flexibility, so induced fit is invisible. One footnote on charges, because the moment you step outside Vina they reappear: AutoDock4 grid maps, MM-GBSA rescoring and the MMFF minimisation RDKit ran on your ligands all use partial charges, usually assigned silently by Gasteiger. Electrostatics is a product of two modelled charges, so errors multiply, and buried salt bridges start to look free. ACC2 gives fast empirical charges for large structures and alphaCharges is built for AlphaFold models, which is your situation. Report the charge model the way you report exhaustiveness.

Distances are surface distances: the centre distance minus both van der Waals radii, so contact is zero.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**Which limitation is inherent to the AutoDock Vina scoring function as taught in this lecture?**

- **A)** It requires the ligand's measured IC50 as an input
- **B)** It can only ever score a single pose per ligand
- **C)** It needs GPU voxelisation of the pocket to run
- **D)** It ignores charges, explicit water, H-bond angle and flexibility

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 4

**Which limitation is inherent to the AutoDock Vina scoring function as taught in this lecture?**

- **A)** It requires the ligand's measured IC50 as an input
- **B)** It can only ever score a single pose per ligand
- **C)** It needs GPU voxelisation of the pocket to run
- **✓ D) It ignores charges, explicit water, H-bond angle and flexibility**

> Why: Vina depends only on pairwise surface distance, so charges, explicit water, H-bond angle and receptor flexibility are absent.

<!--
D is right because everything in the Vina score depends only on pairwise surface distance, so a salt bridge scores like a neutral contact, displacing an ordered water is free, a bad donor scores like a perfect one, and induced fit is invisible. A is backwards: Vina predicts a score, it does not consume measured affinity. B is false: Vina returns many ranked poses per ligand. C confuses Vina with GNINA, which is the voxelised 3D CNN. This asymmetry between what the score sees and real physics is exactly why section 3 warns that a confidence is not an affinity.
-->

---

<!-- _class: lead -->

## Section 3 of 5 · Deep-Learning Docking: DiffDock and EquiBind

*4 slides · 2 quick checks*

---

## 3

![](img/05_docking_virtual_screening/s32_img16.png)

- Two Ways to Learn Docking: Regress or Sample
- EquiBind regresses one pose straight out; DiffDock samples a distribution
- Both are SE(3)-equivariant: rotate the input and the predicted pose rotates too
- Both drop the explicit optimisation loop Vina spends all its time in

<!--
Contrast the two paradigms carefully, because students conflate them. EquiBind, Staerk et al. ICML 2022, is a single-shot regressor: an SE(3)-equivariant graph network reads the protein graph and the ligand graph, predicts matched keypoints on each partner, and a closed-form Kabsch fit superposes them, so a pose comes out in about a second with no search, no box and no score at all. Its reported top-1 success under 2 angstrom RMSD on the PDBbind time-split holdout is only around 6 per cent, below classical docking, and that is the price of regression: a model trained with an RMSD loss is pulled towards the average of plausible answers, and the mean of two binding modes is a pose in neither, often geometrically strained. DiffDock, Corso et al. ICLR 2023, is a generative sampler: it starts from a random pose and iteratively denoises it, so you run it many times and get a set of poses. A sampler represents multiple modes honestly, and if a ligand could bind two ways you see two clusters. The cost is compute, roughly a minute for forty samples, plus the need to decide which sample to believe, which is what the confidence model is for. One architectural idea underpins both. Equivariance means that if you rotate every coordinate in the PDB file by a matrix R, the predicted pose comes back rotated by exactly R, because messages between nodes depend only on invariant quantities like interatomic distances. Predicted positions and displacements are equivariant; predicted scalars such as a confidence must be invariant. The payoff is sample efficiency, which matters enormously when PDBbind offers on the order of twenty thousand complexes, tiny by deep-learning standards.

EquiBind's RMSD loss pulls it to the average of plausible poses, a pose in neither binding mode; its top-1 success is only about 6 per cent.
-->

---

## 3

![](img/05_docking_virtual_screening/s33_img17.png)

- DiffDock: Reverse Diffusion Over Pose Variables
- Training adds noise to the true pose; inference denoises random back to real
- Noise lives on translation, rotation and torsions, not Cartesian coords
- Sample 10 to 40 times per ligand to get genuinely diverse poses

<!--
This is exactly the diffusion idea from Week 4, moved to a different object. In training, take a true crystal pose and progressively add noise, random translations, random rotations, random torsion changes, until the pose is uniformly random, and train a network to estimate the noise that was added. At inference, start from a genuinely random pose and run that estimate backwards, step by step, conditioned on the protein structure, until you arrive at a plausible pose. The important technical twist compared with image diffusion is where the noise lives. It is not on the ligand's Cartesian coordinates, which would destroy bond lengths and angles. It is on the product space of translation in R3, rotation in SO(3) and the torsion angles, a low-dimensional manifold that preserves the molecule's internal chemistry by construction. Watch the panels: the early reverse steps decide roughly where in the protein the ligand sits, and the late steps resolve torsions and fine placement. Because the start is random, every run differs, which is a feature rather than a bug, since forty samples explore multiple binding modes. This is also where the posing half of today's argument gets its evidence. With forty samples DiffDock roughly doubles classical docking's top-1 success on the standard time-split benchmark, near 38 per cent against 19 to 23 per cent for Vina-family blind docking. Geometry is improving fast. What has not improved at anything like the same rate is the ability to say which ligand binds tighter, and that is section 4.

With 40 samples DiffDock roughly doubles classical blind-docking top-1 success, near 38 per cent.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**In DiffDock's diffusion process, where does the added noise live?**

- **A)** On translation, rotation and torsion angles
- **B)** On the ligand's Cartesian x, y, z coordinates directly
- **C)** On the protein backbone dihedral angles only
- **D)** On the ligand's ECFP4 fingerprint bit vector

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 5

**In DiffDock's diffusion process, where does the added noise live?**

- **✓ A) On translation, rotation and torsion angles**
- **B)** On the ligand's Cartesian x, y, z coordinates directly
- **C)** On the protein backbone dihedral angles only
- **D)** On the ligand's ECFP4 fingerprint bit vector

> Why: Noise lives on the product space of translation, rotation and torsions, which preserves bond lengths and angles by construction.

<!--
A is right because DiffDock diffuses over the low-dimensional manifold of translation in R3, rotation in SO(3) and torsion angles, which keeps the molecule's internal chemistry intact. B is the tempting wrong answer: noising Cartesian coordinates would destroy bond lengths and angles, which is precisely why DiffDock avoids it. C is wrong because the ligand pose, not the protein backbone, is being denoised, and the receptor conditions the process. D confuses a topological descriptor with the geometric pose variables; a fingerprint has no coordinates to denoise. Next we separate this posing success from the confidence score, which does not measure affinity.
-->

---

## Confidence Is Not Affinity, and Never Was

![](img/05_docking_virtual_screening/s36_img18.webp)

<!--
This is the single most consequential misunderstanding of the week, because in the workshop you will have a Vina score and a DiffDock confidence on the same screen. They answer different questions. Vina's number is an approximate binding free energy fitted to affinity measurements: more negative means predicted tighter binding. DiffDock's confidence is the output of a separate classifier-like model asking whether this pose is within 2 angstroms of the truth: bigger means the geometry is probably right. A ligand can get high confidence for a beautifully placed pose and still be a micromolar binder, and a genuine nanomolar binder can get poor confidence because the model has never seen its fold. Practical calibration: a top pose with confidence above 0 is usually near-native, below about -1.5 treat the geometry as a guess. Use it to choose among forty samples, then rescore the survivors with Vina for anything resembling affinity. Both DiffDock and EquiBind were trained on curated protein-ligand complexes, essentially PDBbind, and generalise reasonably to unseen small molecules on holdout benchmarks, but performance degrades on novel folds, cryptic pockets and predicted apo structures far from that distribution: DiffDock on ESMFold receptors falls back to roughly the level of classical docking, about 22 per cent. That row matters because several teams are docking into predicted models rather than crystal structures. The accepted mitigation is exactly what your workshop does: take ML poses, rescore with a different family, and trust agreement between the two.

Confidence above 0 is usually near-native; below about -1.5 treat the geometry as a guess. On ESMFold receptors DiffDock falls back to about classical docking, near 22 per cent.

Summary bullets (moved off-slide): Confidence predicts whether a pose is within 2 A, not how tightly it binds
It ranks poses of one ligand, not ligands against each other
Mitigation: rescore ML poses with Vina, or ensemble the two methods
-->

---

## 3

![](img/05_docking_virtual_screening/s37_img19.png)

- Pick the Tool by Entity and by What You Know
- Two questions decide everything: what is binding, and do you know where
- Small molecule with a known site is the cheap, accurate, validated case
- Protein binders leave the docking quadrant entirely, whatever you know

<!--
Choosing the right tool for the right entity is itself a design skill, and this is the matrix to remember. Bottom right, small molecule and known site: Vina or DiffDock in a box on your top pocket, the best-validated cell, and where your project track sits. Bottom left, small molecule, unknown site: blind docking over the whole surface. Do the arithmetic first. Our site box was a 24 angstrom cube, about 14000 cubic angstroms; a blind box round a 40 kDa protein is roughly 237000, seventeen times the volume, so at default exhaustiveness you sample seventeen times more sparsely, giving worse poses more slowly in a volume full of shallow decoys that score respectably. DiffDock can run blind and is benchmarked that way, but its training assumed an identifiable pocket. You have a documented site from Week 1 and a pocket from today, so spend the compute on exhaustiveness. Top right, binder with a known epitope: HADDOCK or ClusPro with restraints. Top left, no site knowledge: predict the complex with AlphaFold-Multimer and then count interface contacts, which is the route your Week 4 designs need and which appears in this week's extension challenge. Note what is absent from the top row: Vina, DiffDock and EquiBind are not options up there, because a small drug-like ligand entering a concave pocket is baked into their search space, their training data and their scoring, yet people reach for them anyway and are confidently wrong. One more route worth knowing: since 2024, all-atom co-folding models, AlphaFold 3 and the open Boltz-1, Chai-1 and Protenix reimplementations, predict the holo complex directly with no box and no scoring function, and Boltz-2 adds an affinity head. Docking still wins on cheap library ranking, an interpretable score and novel chemistry, and many showcased co-folding successes were in training, so ask about cutoff dates.

Blind docking buys about 17x the box volume and worse accuracy, so go blind only if you must. Co-folding models like AlphaFold 3 and Boltz-2 predict the holo complex with no box.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**A ligand's top DiffDock pose has confidence 0.5, and a Vina rescore of that pose gives -6.0 kcal/mol. What is defensible?**

- **A)** It is a nanomolar binder because the confidence is positive
- **B)** High confidence proves it outranks every other ligand tested
- **C)** The geometry is probably near-native, but the affinity looks weak
- **D)** Confidence and the Vina score can be averaged into one affinity

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 6

**A ligand's top DiffDock pose has confidence 0.5, and a Vina rescore of that pose gives -6.0 kcal/mol. What is defensible?**

- **A)** It is a nanomolar binder because the confidence is positive
- **B)** High confidence proves it outranks every other ligand tested
- **✓ C) The geometry is probably near-native, but the affinity looks weak**
- **D)** Confidence and the Vina score can be averaged into one affinity

> Why: Confidence above 0 means the pose is likely near-native; the weak Vina rescore is the affinity signal, and the two are separate.

<!--
C is right because confidence above 0 indicates a near-native pose, while affinity is a separate question answered here by the Vina rescore, which is weak, so good geometry plus modest predicted binding is the honest reading. A conflates pose correctness with potency: a beautifully placed pose can still be a micromolar binder. B over-reaches: confidence ranks poses of one ligand, never ligands against each other. D mixes incommensurable quantities, an RMSD-correctness score and a pseudo free energy, which cannot be averaged. This confidence-versus-affinity split is the pivot into section 4 on why scoring is hard.
-->

---

<!-- _class: lead -->

## Section 4 of 5 · Why Scoring Is the Hard Part, and the Scoring Landscape

*6 slides · 2 quick checks*

---

## 4

![](img/05_docking_virtual_screening/s41_img20.png)

- Two Rankings That Disagree
- The best-scoring pose here is 6.8 A from the crystal ligand
- The near-native pose, at 0.8 A, sits only fourth on Vina score
- Score order and affinity order are two different orderings

<!--
Put this table up before you say anything else. Six poses from a real site-specific Vina run, sorted by score. Pose A wins on score and is 6.8 angstroms from the crystal ligand, which is not the same binding mode at all. Pose D, the one at 0.8 angstroms, is fourth. And if you knew the true affinity order it would be D, B, E, F, A, C, almost uncorrelated with the score column. That is the pivot of the lecture in one table. The first half taught you to generate geometry, and the honest summary was that posing is largely a solved craft: DiffDock with forty samples gets a third to a half of blind cases within 2 angstroms, and site-specific classical docking does better than that. This half asks a second, largely independent question: does the number attached to that geometry correspond to real, rankable binding affinity? It does not, reliably, and that is why a docking score is a triage device. CASF, the Comparative Assessment of Scoring Functions, formalises the split into four separable powers, and it is worth naming them once. Docking power: given generated poses for one complex, does the function put a near-native one on top. Scoring power: do predicted affinities correlate with measured ones, as Pearson R. Ranking power: within one target, can you order five ligands correctly, as Spearman rho. Screening power: mixed with decoys, does the function push actives to the top, as an enrichment factor. A function can be strong on one and weak on another, and good docking power with poor ranking power is extremely common. Your workshop measures screening power, so hold on to the fourth.

CASF splits scoring into four powers: docking, scoring, ranking and screening; your workshop measures screening power.
-->

---

## 4

![](img/05_docking_virtual_screening/s42_img21.png)

- Pose Accuracy Is Not Rank Accuracy
- Pose A has the best Vina score but sits 6.8 Å from the crystal
- Pose D is 0.8 Å from native yet ranks only fourth
- Check RMSD and rank as two separate questions

<!--
Illustration of the table on the previous slide: the crystal ligand is grey, the docked pose is coloured, and the dashed circle marks the 2 A RMSD success threshold. Pose A (Vina rank 1) is a wrong pose; pose D is near-native but scored fourth. A good score does not guarantee a good geometry, and a good geometry does not guarantee a good rank.
-->

---

## 4

![](img/05_docking_virtual_screening/s43_img22.png)

- Search Error or Scoring Error?
- Pose accuracy and rank accuracy are independent axes of quality
- The dangerous box is right geometry, wrong ranking: fix scoring, not search
- Diagnose which axis failed before you change anything in the pipeline

<!--
Draw the axes before you reveal the labels and ask the class where they would rather be. Everyone says top right, which is fine, but the teaching point is the two off-diagonal boxes. Bottom right, scoring error, is the case where your search worked and your scoring function let you down: the near-native pose exists in your output file and is ranked below three wrong ones. The fix is a better or a different scoring function, not more exhaustiveness. Top left, lucky score, is the more insidious one, because the number looks fine and you will only catch it by opening the pose. That is why every triage step in this course pairs a number with a visual check, and why workshop step five asks you to look at the pose of the candidate you select before you write a word about it. Bottom left is honestly the easiest to live with, because a bad pose with a bad score is a failure you can see. The practical instruction: when a result surprises you, decide which axis broke before you touch a parameter. If exhaustiveness 32 with three seeds keeps returning the same pose and the ranking still looks wrong, more search will not help you and a different scoring family might.

A lucky score on nonsense geometry is the insidious case: the number looks fine and you only catch it by opening the pose.
-->

---

## Quick Check 7 — Vote (A · B · C · D)

**At exhaustiveness 32 with three seeds Vina keeps returning the same pose, yet the ranking still looks wrong. What does this point to?**

- **A)** A search error, so you should raise exhaustiveness further
- **B)** A scoring error, so you should try a different scoring family
- **C)** A canonicalisation error in the input SMILES strings
- **D)** A random-seed bug, so you should rerun with a single seed

<!--
QUICK CHECK 7 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 7

**At exhaustiveness 32 with three seeds Vina keeps returning the same pose, yet the ranking still looks wrong. What does this point to?**

- **A)** A search error, so you should raise exhaustiveness further
- **✓ B) A scoring error, so you should try a different scoring family**
- **C)** A canonicalisation error in the input SMILES strings
- **D)** A random-seed bug, so you should rerun with a single seed

> Why: Convergent search with a wrong ranking is a scoring error; more exhaustiveness will not help, a different scoring family might.

<!--
B is right because a stable pose across seeds and high exhaustiveness means search has converged, so a wrong ranking is a scoring-function failure, and the fix is a different or better scoring family, not more search. A misdiagnoses the axis: adding exhaustiveness cannot repair a scoring error once the pose is already found. C is irrelevant: a SMILES canonicalisation problem would corrupt the docked molecule, not produce a stable pose with a subtly wrong rank. D misreads reproducibility: using more seeds improves confidence, and a single seed would make results less reproducible, not more. This motivates the scoring landscape of families we survey next.
-->

---

## 4

![](img/05_docking_virtual_screening/s46_img23.png)

- A Vina Score Ranks; It Does Not Predict Potency
- Three compounds within 0.5 kcal/mol span 240-fold in measured IC50
- Inverting -9.6 kcal/mol to a 90 nM Kd is a number nobody promised you
- Missing physics: configurational entropy, explicit solvation, induced fit
- Use scores to triage and rank, never as a predicted binding free energy

<!--
Vina outputs ranked poses per ligand with an estimated affinity in kcal/mol, and students read those numbers far too literally. Here are three compounds a docking run ranked first, second and third, separated by half a kcal/mol, inside the noise of the function, whose measured IC50 values are 50 nanomolar, 800 nanomolar and 12 micromolar. A 240-fold spread. Why? The function has no configurational entropy beyond the rotatable-bond fudge, no explicit solvation or desolvation penalty, and no induced fit, since the receptor was rigid, so a compound that requires a side chain to swing out is scored as if it clashed. Be pedantic about the units, because they mislead people for years. A scoring function maps one complex geometry to one number intended to correlate with affinity. Take -9.6 kcal/mol, invert the standard relation with RT of about 0.593 kcal/mol at 298 K, and you get a dissociation constant near 90 nanomolar, which students then write in reports. The function was fitted by regression on a few hundred complexes, treats solvent implicitly, mostly ignores configurational entropy and assumed one protonation state, and a typical benchmark error is one and a half to two log units, a factor of 30 to 100 in Kd. So the honest statement is ordinal: this pose scores better than that one, on this scoring function, on this receptor preparation. There is a further validation trap. Redocking benchmarks put the ligand back into the structure solved with it, which flatters the method enormously; cross-docking into a different conformer, or a novel chemotype with no analogue in PDBbind, is much harder. Use the score to concentrate actives near the top, then get the real answer from an assay.

Figure caption: Three top-ranked compounds whose measured IC50 values span 240-fold despite similar scores
-->

---

## 4

![](img/05_docking_virtual_screening/s47_img24.png)

- Four Families, One Question, Four Weaknesses
- Physics sums force-field terms; empirical regresses on descriptors
- Knowledge-based mines contact statistics; ML learns the form itself
- Learn each family by its failure mode, not by its name

<!--
Notice what the families disagree about: where the functional form comes from. Physics-based scoring is rooted in molecular mechanics, summing the protein-ligand pairwise van der Waals and electrostatic terms plus, in better implementations, a solvation term and an entropy estimate. AutoDock's semi-empirical free-energy function sits here and MM/GBSA rescoring is the expensive end. It is principled and decomposable per residue, but it is slow, so nobody runs it on a million compounds, and it is brutally sensitive to the preparation decisions from section 1: a wrong histidine tautomer or a missing zinc turns the electrostatic term into fiction. Empirical functions are a weighted sum of a few interpretable descriptors, hydrogen-bond count, buried hydrophobic area, a rotatable-bond penalty, with weights fitted to measured affinities. ChemScore, Glide SP and XP and Vina live here. Fast and readable, but the function inherits the chemical diversity of its training set, and the hydrophobic-area term grows with size, so a big greasy molecule collects score almost for free. That is the reason to divide by heavy-atom count: ligand efficiency of about 0.3 kcal/mol per heavy atom is the usual fragment-to-lead guideline, and it routinely reverses a raw-score ranking. Knowledge-based potentials count how often each protein-ligand atom-type pair occurs at each distance and invert the Boltzmann relation to a pseudo-energy. PMF and DrugScore are the examples. Two flaws: the reference state is contested and does real work, and the statistics encode crystallographic fashion, so thirty years of aminopyrimidine kinase hinge binders look wonderfully favourable because they are over-represented. The punchline: no family is strictly superior, so mixing families beats crowning a winner.

No family is strictly superior, which is why mixing families beats crowning a winner. Ligand efficiency, about 0.3 kcal/mol per heavy atom, often reverses a raw-score ranking.
-->

---

## 4

![](img/05_docking_virtual_screening/s48_img25.png)

- ML Scoring: RF-Score and the GNINA CNN
- Both learn nonlinear patterns with no fixed functional form
- RF-Score: a random forest on distance-binned element-pair counts
- GNINA: a 3D CNN over voxelised grids; can dock Vina-style or rescore poses

<!--
ML scoring trains directly on structure plus affinity data and lets the model choose the functional form. RF-Score, Ballester and Mitchell 2010, is deliberately simple: count how many times each protein-ligand element pair occurs within a distance cutoff, bin those counts into thirty-six features, and feed them to a random forest. No physics, and it beat the empirical functions of its day on PDBbind. GNINA 1.0, McNutt et al. 2021, goes the other way: voxelise protein and ligand atoms into a 3D grid of densities and let a convolutional network learn its own features, producing both a CNN pose score, which estimates pose quality, and a CNN affinity. GNINA layers that network on top of a Vina-style search, so you can use it for full docking or purely as a rescorer of poses generated elsewhere, and that second mode is exactly what your workshop consumes. Two cautions carry into section 5. First, the lineage matters: from ChemScore and Vina through RF-Score and GNINA to 2025's co-folded affinity heads such as Boltz-2, every generation bought benchmark accuracy by spending interpretability, and nothing sits in the accurate-and-readable corner, which is why we build consensus committees rather than crown a winner. Second, the more expressive the model, the more training distribution it can memorise. Applicability domain is the idea to keep: PDBbind and CASF are dense in kinases and proteases and thin almost everywhere else, an ML scorer interpolates well inside that slice and extrapolates silently outside it, and a student project target with a handful of documented ligands is exactly the off-domain case. Nothing in the output tells you which regime you are in, so you must say so in the report.

Best in-distribution accuracy, and most likely to memorise artefacts: PDBbind and CASF are dense in kinases and proteases and thin elsewhere, so applicability domain matters.
-->

---

## Quick Check 8 — Vote (A · B · C · D)

**Three top-ranked compounds score within 0.5 kcal/mol but their measured IC50 values span 240-fold. What is the honest conclusion?**

- **A)** The scoring function is measuring true affinity precisely here
- **B)** The best-scoring compound is certainly the most potent one
- **C)** The 240-fold spread proves docking is worthless in practice
- **D)** Docking scores rank for triage; only assays give real potency

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 8

**Three top-ranked compounds score within 0.5 kcal/mol but their measured IC50 values span 240-fold. What is the honest conclusion?**

- **A)** The scoring function is measuring true affinity precisely here
- **B)** The best-scoring compound is certainly the most potent one
- **C)** The 240-fold spread proves docking is worthless in practice
- **✓ D) Docking scores rank for triage; only assays give real potency**

> Why: Scores within function noise cannot resolve a 240-fold IC50 spread; use them to concentrate actives near the top, then assay.

<!--
D is right because 0.5 kcal/mol is inside the function's noise and it lacks configurational entropy, explicit solvation and induced fit, so it cannot resolve a 240-fold potency range; the score triages and the assay decides. A ignores the benchmark error of one to two log units. B over-trusts a ranking that is uncorrelated with potency at this resolution. C over-corrects: the compounds still clustered near the top, which is exactly the triage value docking does provide, so dismissing it wholesale is as wrong as trusting it blindly. This tension carries into how we benchmark scorers honestly in section 5.
-->

---

<!-- _class: lead -->

## Section 5 of 5 · Benchmarks, Consensus Scoring and Enrichment

*5 slides · 2 quick checks*

---

## 5

![](img/05_docking_virtual_screening/s52_img26.png)

- Consensus Scoring: Average the Blind Spots Away
- Combine Vina, the GNINA CNN score and RF-Score into one ranking
- Independent means different features: distances, voxels, pair counts
- Rank averaging is scale-free and the safest default; fix the scheme first
- Consensus reduces variance; it cannot fix a shared wrong input

<!--
Consensus scoring combines several scoring functions to reduce reliance on any single method's blind spots. Our committee is Vina from the empirical family, GNINA's CNN score from the deep-learning family, and RF-Score from a different corner again. The word independent is doing the work, and it means independent in feature representation, not merely different software: Vina sums functions of pairwise surface distances, GNINA convolves over a voxelised density grid, RF-Score counts element pairs in distance bins. Three empirical functions sharing descriptors and training data give you three correlated opinions and a false sense of security. The logic is an ensemble: if errors are partly uncorrelated, averaging cuts variance. How to combine? Rank averaging is the default here because Vina reports kcal/mol, GNINA's CNN affinity is on a pKd-like scale and RF-Score is something else again, so converting to ranks makes them commensurable with no distributional assumptions; its cost is flattening magnitude, so a compound one method loves overwhelmingly gets the same credit as one it merely likes. Z-score averaging keeps magnitude but assumes tidy unimodal distributions and one wild outlier drags the mean. Voting on top-decile membership is robust and least informative. A unanimous rule gives few, safe finalists and often an empty set on a small list. The methodological rule matters more than the choice: fix the scheme before you look at the results, because trying all four and reporting the one with the best enrichment is how you fool yourself, and it is detectable in a report. And repeat the caveat: all three read the same prepared receptor, so a shared preparation error is invisible to consensus.

Figure caption: Consensus scoring: compounds that three independent families all rank highly
-->

---

## 5

![](img/05_docking_virtual_screening/s53_img27.png)

- Reading Enrichment Curves and ROC-AUC
- The curve plots percent of actives recovered against percent of the ranked library screened
- The diagonal is random ordering; a good method rises steeply, then flattens
- A top slice, such as the top 10 %, reads one point off the curve: the enrichment factor, next
- AUC is the area under the curve: the chance a random active outranks a random decoy (presumed inactive); 0.5 random, 1.0 perfect

<!--
Definition first, because every later slide quotes AUC. A decoy is a compound presumed inactive (untested, or property-matched to the actives, as on the benchmarks slide later in this section). Reading the picture: the x axis is how far down the ranked list you have gone, the y axis is the fraction of the known actives collected so far. The shaded area under a curve is its AUC: 0.5 for the random diagonal, 1.0 for a perfect ranking. Equivalent reading: AUC is the probability that a randomly chosen active is ranked above a randomly chosen decoy. Strictly, the ROC curve puts the fraction of decoys (false positives) on the x axis; here the x axis is the whole library, and the two areas are nearly identical when actives are rare. The enrichment curve is the whole picture that EF samples at one point. The x axis is how far down the ranked list you have gone, the y axis is what fraction of the known actives you have collected. The diagonal is random ordering: screen ten per cent of the list, find ten per cent of the actives. A useful method rises steeply and then flattens, and notice that consensus ranking here rises faster than either single method, which is the empirical case for the consensus-scoring slide. EF at one per cent is just the height of the curve at the far left edge, which is exactly why it is noisy on small sets: it reads one point where the curve has barely started. ROC-AUC is the area under this curve, so it uses every compound and every rank and degrades gracefully when N is small, which is why it is the primary metric for your workshop. The trade-off is that AUC weights a decoy at rank 40 the same as one at rank 2, and in screening you only ever buy the top of the list. Use the sample size to choose, and write your choice in the notebook before you look at any ranking. Plenty of compounds and plenty of actives is the textbook case where EF at one per cent and ROC-AUC are both fine, and that is where DUD-E benchmarks sit. Few of both, where most of you are, means ROC-AUC only. A small list with a decent number of actives makes hits-in-top-10 the most honest thing to say, and there is no shame in a blunt metric a reader can verify by eye. A large list with a handful of actives is what BEDROC was designed for.

Figure caption: Enrichment curves for three rankings, with the random diagonal and the 1 percent slice
-->

---

## 5

![](img/05_docking_virtual_screening/s54_img28.png)

- The Enrichment Factor and the 48-Compound Trap
- EF: hit rate in the top slice vs the whole list, one point on that curve
- Ceiling is N over A, so 48 compounds cap EF at 6; top 1% is one compound
- EF at 1% here takes only 6 or 0: fix by enlarging N or changing metric

<!--
This is one point on the enrichment curve from the previous slide: the height of the curve at the chosen slice, divided by the random baseline. Define it properly first. The enrichment factor at the top X per cent is the hit rate inside that slice divided by the hit rate of the full list: a_X over n_X, all over A over N. Two properties to internalise. The random baseline is exactly 1, so an EF of 1.4 is a weak result however an abstract phrases it. And there is a hard ceiling: if every compound in the top slice is active, EF equals N over A. On a million-compound screen with a few hundred actives that ceiling is in the thousands and an EF of 50 is impressive; on a 48-compound benchmark the ceiling is 6 and an EF of 50 is arithmetically impossible. Now the arithmetic on the board, slowly, because it changes behaviour. Eight actives and forty property-matched decoys is what a well-documented but understudied target realistically gives you, and it is exactly the benchmark shipped for your workshop. One per cent of 48 is 0.48, and since you cannot rank half a compound it rounds up to one. So the entire metric is decided by whether one specific compound ranks first. If it is an active you report 6, which is also the mathematical ceiling; if it is a decoy you report 0. There is no intermediate value available. A student reporting EF at 1 per cent equals 6 has reported a coin flip weighted by prior probability, and an honest reader cannot distinguish a great model from a lucky one. Two fixes only. Augment the benchmark with standard property-matched decoys until the top slice holds several compounds, which is the extension challenge. Or change metric: EF at 10 per cent already uses five compounds and gives a stable 3.6 in this example, and ROC-AUC uses all 48.

The random baseline is exactly 1, so an EF of 1.4 is a weak result however it is phrased.
-->

---

## Quick Check 9 — Vote (A · B · C · D)

**On the shipped 48-compound benchmark of 8 actives and 40 decoys, what values can the enrichment factor at 1 per cent actually take?**

- **A)** Any value smoothly between 0 and about 50
- **B)** Only 6 or 0, decided by whether one compound is active
- **C)** Exactly 1, the random baseline, in every case
- **D)** A stable 3.6 regardless of how the list is ranked

<!--
QUICK CHECK 9 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 9

**On the shipped 48-compound benchmark of 8 actives and 40 decoys, what values can the enrichment factor at 1 per cent actually take?**

- **A)** Any value smoothly between 0 and about 50
- **✓ B) Only 6 or 0, decided by whether one compound is active**
- **C)** Exactly 1, the random baseline, in every case
- **D)** A stable 3.6 regardless of how the list is ranked

> Why: One per cent of 48 rounds up to one compound, so EF is 6 if it is active or 0 if not: a weighted coin flip.

<!--
B is right because 1 per cent of 48 is 0.48, which rounds up to one compound, and with a random hit rate of 8/48 the metric is either the ceiling of 6 if that compound is active or 0 if it is a decoy. A ignores both the rounding and the hard ceiling of N over A, which is 6 here. C confuses the random baseline of 1 with the achievable values of this particular metric. D is the value of EF at 10 per cent, which uses about five compounds, not EF at 1 per cent. The fix, a bigger benchmark or a different metric, sets up the final slides.
-->

---

## 5

![](img/05_docking_virtual_screening/s57_img29.png)

- Benchmarks, Decoys and the Artefact They Hide
- CASF-2016: 285 complexes, 57 clusters, the four powers measured apart
- DUD-E: about 100 targets, roughly 50 property-matched decoys per active
- Decoys match weight, logP and charge but are topologically different
- Ablate the protein and a 2D model keeps most of the AUC: an artefact

<!--
(ROC-AUC, the area under the enrichment curve, was explained earlier in this section, before the enrichment factor.) Two benchmark suites in one slide, because you will meet their names and then never run them. CASF-2016, Su et al. 2019, is a curated regression benchmark: 285 high-quality complexes in 57 clusters of five ligands each, so ranking power is computable and kinases cannot swamp the average, with twenty-five scoring functions assessed on all four powers. Its numbers are sobering. The best functions reach Pearson R around 0.7 on predicted against measured affinity, with classical empirical functions nearer 0.6, and an RMSE of one and a half to two log units means a compound you predict at 100 nanomolar could really be anywhere from 3 nanomolar to 3 micromolar. Fine for triage, useless as a quoted potency. DUD-E, Mysinger et al. 2012, made screening power routinely measurable by supplying property-matched decoys, presumed inactive because untested, matched on weight, logP, charge and hydrogen-bond counts while being deliberately topologically dissimilar to the actives. Hold those two facts together and you can predict the artefact. Chen and colleagues, and Sieg, Flachsenberg and Rarey in 2019, showed that such decoys stay separable from actives on ligand features alone: ablate the protein entirely, train on the ligand only, and you reproduce much of the reported screening power of the structure-based model, while both fall towards the sixties on artefact-controlled sets. A scorer with no protein input cannot be doing structure-based recognition. So a high DUD-E AUC is compatible with having learned the decoy generator. It also does not transfer: a benchmark rank is not target performance, because your target and library are a different applicability domain. That is why everything you evaluate this afternoon is measured on your own small benchmark, with its own honest limits, rather than on a suite rank.

Figure caption: A model with no protein information nearly matches a structure-based CNN on DUD-E
-->

---

## 5

![](img/05_docking_virtual_screening/s58_img30.png)

- Small Benchmarks: BEDROC, Top-K, and Bootstraps
- BEDROC weights early recognition without needing a tiny top slice
- Actives in top 10 is a blunt, honest metric anyone can check
- Bootstrap resample the benchmark and report the interval, not a point
- If the interval spans the random baseline, you have no result yet

<!--
This is a bootstrap experiment on the same 48-compound benchmark: resample with replacement a thousand times, recompute each metric, and look at the spread, all four rescaled to zero-to-one so they share an axis. EF at one per cent is the bimodal disaster we just derived, essentially two spikes, drawn here as an enormous spread. EF at ten per cent is usable. BEDROC with alpha 20, Truchon and Bayly 2007, is the designed compromise: it weights early recognition, which is what you care about when you can only buy the top of the list, without needing an arbitrarily small slice. ROC-AUC is the most stable. So report ROC-AUC with a bootstrap interval as your primary number, add BEDROC if you want early-recognition credit, and add hits-in-top-10 because everyone can check it. The decision rule for your report: if your bootstrap interval covers the random baseline, you do not yet have a result, and saying so is a perfectly respectable outcome for a small benchmark. Close the lecture on the posture I want. Any ML score used for triage is a hypothesis-generating heuristic: cross-check it with a scoring function from a different family, inspect the pose for the key contacts from your Week 1 dossier, for clashes and for buried unsatisfied charges, state your target's applicability domain, and report intervals rather than bare point estimates. What is indefensible is ranking on one CNN affinity and calling it a result, quoting a DUD-E AUC as evidence about your own target, converting a docking score into a Kd, or picking the consensus scheme after seeing which one flatters you. And do not overcorrect: dismissing ML scoring wholesale is as wrong as trusting it blindly.

The closing posture: treat every ML score as a hypothesis, cross-check a different family, then open the pose.

Figure caption: Bootstrap spread of four metrics on the same small benchmark, rescaled to compare
-->

---

## Quick Check 10 — Vote (A · B · C · D)

**For a small 48-compound benchmark, which is the most defensible primary metric to report?**

- **A)** ROC-AUC with a bootstrap confidence interval
- **B)** EF at 1 per cent reported as a single point estimate
- **C)** Whichever of four metrics gives the most flattering number
- **D)** A published DUD-E AUC for a related target class

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 10

**For a small 48-compound benchmark, which is the most defensible primary metric to report?**

- **✓ A) ROC-AUC with a bootstrap confidence interval**
- **B)** EF at 1 per cent reported as a single point estimate
- **C)** Whichever of four metrics gives the most flattering number
- **D)** A published DUD-E AUC for a related target class

> Why: ROC-AUC uses every compound and rank and degrades gracefully at small N; a bootstrap interval shows whether you have a result.

<!--
A is right because ROC-AUC integrates the entire ranking, so it survives small samples, and a bootstrap interval tells you whether the result clears the random baseline. B relies on the unstable 6-or-0 metric we just derived, useless as a headline on 48 compounds. C is the cardinal sin of picking the scheme after seeing results, which fools you and is detectable in a report. D transfers a benchmark rank to a different applicability domain, since your target and library are not DUD-E, so a suite number says nothing about your case. This closes the lecture on reporting intervals and cross-checking, not bare point estimates.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ Docking quality is capped by preparation: loops, protonation, waters, charges and the box
- ✓ Fpocket and P2Rank rank sites two different ways; druggability is a spectrum, not a label
- ✓ Posing is largely solved, scoring is not, so a docking score ranks and never measures affinity
- ✓ DiffDock confidence estimates pose correctness; Vina kcal/mol estimates affinity: never compare
- ✓ Consensus over genuinely different feature representations beats trusting the best single score
- ✓ EF at 1 per cent of 48 compounds has two possible values: report ROC-AUC with a bootstrap interval

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 5 Workshop — To the Lab: Compare, Rank, and Defend One Complex

- Everything heavy is shipped: prepared receptor, pocket, poses, docked and rescored benchmark
- Compare the Vina and DiffDock poses before you compare any two numbers
- Build the rank-average consensus over three feature representations, scheme fixed first
- Count your benchmark before you choose a metric, then defend one complex for Week 6

<!--
So: posing is in reasonable shape, scoring is not, and small benchmarks break EF at one per cent. This afternoon you do the interpretation, not the computation. The receptor is already protonated and pocket-annotated, the ligands are already prepared with descriptors and fingerprints, the Vina and DiffDock poses are already computed, and the 48-compound benchmark is already docked and rescored with GNINA and RF-Score. Your ninety minutes go on four judgements: does the shipped pocket match the site your Week 1 dossier documents, do the two docking methods agree on geometry, what does the consensus ranking say once you fix the scheme in advance, and which metric your benchmark can actually support. Then pick one complex, look at its pose, and write the argument, because that complex is what you will simulate in Week 6. Everything we removed from the session, from PDB2PQR through to BEDROC, is in the extension challenge, and it is all reproducible from the manifest you write in step six.
-->

---

## Key References

- Trott, O. & Olson, A.J. (2010). AutoDock Vina: improving the speed and accuracy of docking with a new scoring function, efficient optimization, and multithreading. J Comput Chem 31(2), 455-461.
- Corso, G., Stärk, H., Jing, B., Barzilay, R., & Jaakkola, T. (2023). DiffDock: Diffusion Steps, Twists, and Turns for Molecular Docking. ICLR 2023.
- Krivák, R. & Hoksza, D. (2018). P2Rank: machine learning based tool for rapid and accurate prediction of ligand binding sites from protein structure. J Cheminform 10, 39.
- Le Guilloux, V., Schmidtke, P., & Tuffery, P. (2009). Fpocket: an open source platform for ligand pocket detection. BMC Bioinformatics 10, 168.
- Ballester, P.J., Mitchell, J.B.O. (2010). A machine learning approach to predicting protein-ligand binding affinity with applications to molecular docking. Bioinformatics 26(9), 1169-1175. (RF-Score)
- McNutt, A.T. et al. (2021). GNINA 1.0: molecular docking with deep learning. J Cheminform 13, 43.
- Sieg, J., Flachsenberg, F., Rarey, M. (2019). In Need of Bias Control: Evaluating Chemical Data for Machine Learning in Structure-Based Virtual Screening. J Chem Inf Model 59(3), 947-961.
