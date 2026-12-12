---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 01 · Foundations: Protein Structure, ML Essentials, and Project Launch

## Module 1: Structure Prediction & Confidence

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**Why do nonpolar side chains end up buried in the core of a folded protein?**

- **A)** Oil and water molecules repel each other electrostatically
- **B)** Burying them frees ordered water, so solvent entropy increases
- **C)** Nonpolar side chains form strong hydrogen bonds with each other
- **D)** Covalent bonds between nonpolar side chains lock the core shut

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Opener

**Why do nonpolar side chains end up buried in the core of a folded protein?**

- **A)** Oil and water molecules repel each other electrostatically
- **✓ B) Burying them frees ordered water, so solvent entropy increases**
- **C)** Nonpolar side chains form strong hydrogen bonds with each other
- **D)** Covalent bonds between nonpolar side chains lock the core shut

> Why: The hydrophobic effect is entropic: water caging a nonpolar surface is ordered, and burial releases it.

<!--
Let the room vote before any content. B is correct: water molecules around an exposed nonpolar surface are forced into ordered cages and lose entropy, so burying that surface releases them and the entropy of the solvent goes up. A is the classic misconception this lecture corrects: oil and water do not repel electrostatically, since nonpolar groups carry no charge. C is wrong because nonpolar side chains have no hydrogen-bond donors or acceptors to speak of. D confuses the hydrophobic effect with disulfides, which are covalent but only form between cysteines. Tell them we come back to this in section 2, and that first we look at how the whole course fits together.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Name the four levels of protein structure and the forces that stabilise each, with the 5-15 kcal/mol margin
2. Identify phi and psi from their four atoms and read a Ramachandran plot, including the Gly and Pro exceptions
3. Pick the right experimental method from a sample-state clue and read resolution and R-free off a PDB entry
4. Use UniProt and the PDB together to state a protein's structural coverage gap for a named region
5. Reason about tensor shapes, fix a shape error, and say what a loss, a gradient step and a training curve show
6. Recognise overfitting and the three leakage patterns, then apply both target-selection criteria in your charter

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **Course roadmap and the project spine** — *4 slides · 2 quick checks*
2. **Protein structure, chemistry and the Ramachandran plot** — *5 slides · 2 quick checks*
3. **What experiment sees, and the PDB/UniProt coverage gap** — *5 slides · 2 quick checks*
4. **ML essentials: tensors, networks, loss, and how generalisation fails** — *6 slides · 2 quick checks*
5. **Choosing a target you can carry to the capstone** — *4 slides · 2 quick checks*

<!--
The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 5 · Course roadmap and the project spine

*4 slides · 2 quick checks*

---

## One Target, Three Modules, One Pipeline

- Each team carries one target protein through the whole seven weeks
- Prediction feeds design, then docking, then ML-driven MD
- Module outputs are the next module's inputs; Week 7 reports the chain

![](img/01_foundations_ml/s07_img01.webp)

<!--
Draw this on the board before you show the slide: four boxes, three arrows, and one feedback arrow curving back from ML-MD to structure prediction. The course is organised around one project that runs the whole term. Each team carries a single target protein through structure prediction and confidence assessment, then representation and generative design with protein language models, then docking and virtual screening, then molecular dynamics with machine-learned potentials, ending in a Week 7 capstone. Say the sentence that matters: in real drug-discovery and protein-engineering pipelines these stages are rarely taught together, but they are always used together, and that is exactly why this course exists. Most curricula give you one box. You get the whole diagram, and you get to feel where the handoffs leak. The feedback arrow is not decoration either: MD often tells you the predicted model was wrong in the loop you cared about, and you go back and re-predict. Set expectations about pacing while the diagram is up. Seven weeks is tight, so every session is breadth plus one decision you have to be able to defend, and the depth lives in the reading list and in the optional take-home extension attached to each workshop. Nothing today is deep. Everything today is assumed later.
-->

---

## Every Module Hands a File to the Next

- Each module's output is the next module's input, errors included
- A weak Week 2 model makes Week 5 docking meaningless
- Inheriting your own output is the whole pedagogical point

![](img/01_foundations_ml/s08_img02.webp)

<!--
Walk down the middle column and then the right column, and let the coupling land. In Week 2 you produce a predicted model with pLDDT and PAE confidence; in Week 5 that same model is the docking receptor, and if its binding-site loop had pLDDT of 45 your docking poses are fiction. In Week 4 the designed protein binder is evaluated by predicted complex plus interface contacts, not by small-molecule docking, so do not conflate the two design tracks. In Week 6 you simulate in OpenMM, and the trajectory can send you back to re-predict. Nothing here is a canned dataset handed to you clean. The pain of inheriting your own errors is intentional, because that is what the real pipeline feels like. One practical consequence of the shorter term: every workshop ships its heavy inputs precomputed, so the alignments, the ranked models, the docked poses and the short trajectories are all waiting for you on disk. That is not a shortcut around the work. It moves the ninety minutes onto the part that is actually hard, which is deciding whether to believe the output and what to hand forward.
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**Your Week 2 model has pLDDT 45 over the binding-site loop. What does that mean for your Week 5 docking?**

- **A)** Nothing, because docking rebuilds the pocket from the sequence
- **B)** Docking will correct the loop geometry during the pose search
- **C)** Poses in that pocket are untrustworthy, since the loop is unreliable
- **D)** Only docking speed suffers; the reliability of poses is unchanged

<!--
QUICK CHECK 1 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 1

**Your Week 2 model has pLDDT 45 over the binding-site loop. What does that mean for your Week 5 docking?**

- **A)** Nothing, because docking rebuilds the pocket from the sequence
- **B)** Docking will correct the loop geometry during the pose search
- **✓ C) Poses in that pocket are untrustworthy, since the loop is unreliable**
- **D)** Only docking speed suffers; the reliability of poses is unchanged

> Why: Week 5 docks into the Week 2 model, so a low-confidence pocket loop turns the poses into fiction.

<!--
C is correct: the Week 2 predicted model is literally the Week 5 docking receptor, so if the loop lining the pocket has pLDDT around 45, the pocket geometry is not trustworthy and neither are poses scored against it. A is wrong because docking takes receptor coordinates as input; it does not re-derive the pocket from sequence. B catches the belief that downstream tools fix upstream errors; rigid-receptor docking searches ligand poses, not loop conformations. D confuses runtime with validity. Bridge: this coupling is why the next slide lists exactly which tools you will be using to inspect every handoff.
-->

---

## Tool-First: What You Will Actually Type

- Most of your time is inside four tools and three databases
- We read and run models rather than derive them from scratch
- Look at every result in a viewer before you trust it
- Public community archives supply everything you need
- The four tools and three archives you will spend most of the term inside

![](img/01_foundations_ml/s11_img03.webp)

<!--
This course is deliberately tool-first. You will spend far more time inside Biopython, PyTorch, a structure viewer and the public archives than you will spend deriving equations. That is a design choice, not laziness: the field moved to a place where competence means knowing which tool answers which question and how to sanity-check its output. Three consequences. First, today's lecture is intentionally lean on every single topic. The goal is breadth and a working vocabulary, not mastery. Attention and embeddings return in full mathematical detail in Week 3, force fields in Week 6, docking scoring in Week 5. Second, visual inspection is not optional. Every single time this course runs, somebody reports a beautiful docking score for a ligand sitting in a crystallographic artefact, because they never opened the structure. Third, the environment is not your problem this term. A conda lock file and an equivalent Colab notebook are published with Biopython, PyTorch, mkdssp and py3Dmol already working, and the workshop spends two minutes confirming it rather than an hour building it. If your own laptop fights you, use the Colab link and move on.
-->

---

## One Family Tree, Five Branches, Seven Weeks

- All five families share layers, activations and gradient descent
- They differ in what they assume about their input: their prior
- Match the prior to the data; each branch anchors a week of the course

![](img/01_foundations_ml/s12_img04.webp)

<!--
This slide is orientation rather than mechanism: one honest sentence per family, and the week where it turns up. Open with the unifying statement, because it is the whole reason section 4 exists at all. Every architecture on this tree is built from the same pieces: linear layers, activations, a loss, gradients and updates. What distinguishes them is entirely the prior each one builds into its wiring, the assumption it makes about the structure of its input before it sees any data. A convolution assumes a regular grid where nearby things belong together. A graph network assumes an arbitrary connectivity that you supply. A transformer assumes nothing about which positions matter and learns it, which is Week 2's Evoformer and Week 3's ESM. A diffusion model assumes the output can be reached by iteratively removing noise, which is Week 4. An equivariant network assumes the answer should rotate when the input rotates, which is Week 6's machine-learned potentials. Choosing an architecture is choosing a prior, and getting that right is worth far more than adding layers. Students are not expected to implement any of these. They are expected to recognise which one they are running and what it assumes, because the assumption is what tells you where it will fail.
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**Your model's output must rotate consistently whenever the input atomic coordinates are rotated. Which family builds that prior in?**

- **A)** A convolutional network, which assumes a regular grid
- **B)** A graph network, which assumes connectivity you supply
- **C)** A transformer, which learns which positions matter
- **D)** An equivariant network, which rotates output with input

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 2

**Your model's output must rotate consistently whenever the input atomic coordinates are rotated. Which family builds that prior in?**

- **A)** A convolutional network, which assumes a regular grid
- **B)** A graph network, which assumes connectivity you supply
- **C)** A transformer, which learns which positions matter
- **✓ D) An equivariant network, which rotates output with input**

> Why: Equivariant networks assume the answer rotates when the input rotates, which is why Week 6 potentials use them.

<!--
D is correct: an equivariant network hard-wires the assumption that rotating the input rotates the answer, which is exactly the prior needed for forces and the Week 6 machine-learned potentials. A is wrong because a convolution's prior is locality on a regular grid, not rotational behaviour. B is tempting because molecules are graphs, but a plain graph network only assumes the connectivity you supply. C catches the belief that a big enough transformer will just learn everything; it learns attention patterns but has no built-in rotation rule. Bridge: choosing a prior means knowing your input, so section 2 revisits what a protein structure actually is.
-->

---

<!-- _class: lead -->

## Section 2 of 5 · Protein structure, chemistry and the Ramachandran plot

*5 slides · 2 quick checks*

---

## Four Levels, One Chain of Causation

- Primary is the text; secondary is the local grammar
- Tertiary is the paragraph's shape; quaternary is the chapter
- Each level is, in principle, determined by the one below it
- A PDB file may hold one chain or a whole assembly, so check
- The four levels of protein structure, primary at the base

![](img/01_foundations_ml/s16_img05.webp)

<!--
Keep this brisk, around eighteen minutes for the whole section: it is a refresher for people who have had introductory biochemistry, not a first exposure. The literary analogy earns its keep. Primary structure is the text, the raw letters. Secondary structure is local grammar, the recurring phrases that appear in every protein. Tertiary structure is the shape of the paragraph, how those phrases are arranged in space, and it is where hydrophobic side chains get buried in a core while polar and charged ones stay on the solvent-exposed surface. Quaternary structure is several paragraphs forming a chapter, multiple chains in one functional unit, with haemoglobin's alpha2-beta2 assembly the canonical case: cooperative oxygen binding exists only in the assembly, so function can be a property of the complex that no single chain has. The reason this hierarchy matters for the course is prosaic: every tool you use consumes one level and reports another. A protein language model consumes primary structure only. DSSP reports secondary. AlphaFold outputs tertiary and, with multimer, quaternary. Knowing which level a tool speaks is how you avoid asking it the wrong question. One warning that will bite in the workshop: when you download a PDB entry you may get one chain, the biological assembly, or a whole unit cell of copies, and Bio.PDB will happily iterate over all of it while your radius-of-gyration number turns into nonsense. Count the chains before you compute anything.
-->

---

## Primary and Secondary: Peptide Bond to H-Bond

- Backbone repeat is N, C-alpha, C; a pLM receives one letter per residue
- Helix: backbone H-bond from residue i to i+4; sheet: strands side by side
- Secondary structure is defined by the backbone only, not by side chains

![](img/01_foundations_ml/s17_img06.webp)

<!--
Sketch two amino acids condensing: the carboxyl carbon of residue i bonds to the backbone nitrogen of residue i+1, releasing water. What remains is the repeating backbone unit N, C-alpha, C, with the side chain projecting from C-alpha. Everything in this course that involves geometry is measured on that repeat. Two practical notes on primary structure. UniProt numbers the canonical sequence from 1 and PDB files usually follow, but not always, because constructs get truncated and tags get added, and a mismatch between a UniProt annotation and a PDB residue index is a classic silent bug you will hit. And note what a protein language model actually receives in Week 3: one letter per residue, nothing else, no coordinates and no chemistry table. Everything it appears to know about hydrophobicity it inferred from sequence statistics alone. Now secondary structure, and the single most useful thing to say is that it is defined entirely by backbone hydrogen bonding, not by side chains. The alpha helix is stabilised by an H-bond from the carbonyl oxygen of residue i to the amide hydrogen of residue i+4, repeated along the chain, which is why helices have a 3.6-residue period. Beta sheets form when extended strands line up and H-bond laterally, parallel or antiparallel, and those strands can be far apart in sequence, which is the first hint of why long-range coupling matters for prediction and why coevolution works at all. Turns reverse the chain in three or four residues, and loops are everything else. Do not let students hear loop as junk: loops are where most binding sites live, and they are also where predicted models are least confident, which is exactly the tension you meet next week.
-->

---

## 20 Side Chains, Six Chemical Groups

- Chemistry decides burial: nonpolar residues inside, charged ones outside
- Gly has only H as its side chain, so its backbone roams most freely
- Pro's ring locks its backbone; Cys pairs can form disulfide crosslinks

![](img/01_foundations_ml/s18_img07.webp)

<!--
Run through this like a periodic table, fast. Hydrophobic aliphatic: Ala, Val, Leu, Ile. Aromatic: Phe, Tyr, Trp, and note that Tyr and Trp are amphipathic, so they love interfaces. Polar uncharged: Ser, Thr, Asn, Gln. Acidic: Asp, Glu. Basic: Lys, Arg, His, with His interesting because its pKa near 6 means it can switch charge in a physiological range. Then the three special cases, which matter more than the rest for what follows. Glycine has nothing beyond a hydrogen at C-alpha, so it has the most backbone freedom of any residue. Proline's side chain cyclises back onto the backbone nitrogen, so its phi is essentially fixed. Cysteine pairs can oxidise into a covalent disulfide. Hold on to Gly and Pro specifically, because they are the two residues that break the Ramachandran plot we are about to draw, and they are the two you will see diverge on the plot you generate yourself in the workshop. You need enough vocabulary here to read a PDB file and interpret a Ramachandran plot, not full biochemistry recall. It also pays off in Week 5: the pocket you dock into is a surface made of these side chains, and whether a pocket is greasy or charged is the first thing that tells you what kind of ligand could ever bind it.
-->

---

## Five Forces, and a Margin of Only 5-15 kcal/mol

- Each force is weak alone; the hydrophobic effect is entropic
- Two huge opposing terms nearly cancel: the margin is only 5-15 kcal/mol
- That is two or three H-bonds, so one point mutation can unfold a protein

![](img/01_foundations_ml/s19_img08.webp)

<!--
Name the five forces with one example each and resist deriving anything, because the energy functions come back properly in Week 6. Hydrogen bonds, backbone and side chain, are worth roughly one to five kilocalories per mole each, barely more than thermal energy, but a folded protein has hundreds. The hydrophobic effect is the one students consistently misdescribe: it is not that oil and water repel, it is that water molecules caging a nonpolar surface lose entropy, so burying that surface releases them and entropy goes up. Van der Waals packing is short-ranged and rewards tight complementarity, which is exactly what docking scoring functions try to capture in Week 5. Salt bridges are Coulombic and heavily screened by solvent, so a surface salt bridge contributes far less than its cartoon suggests. Disulfides are genuinely covalent, about 60 kilocalories per mole, but optional and mostly found in secreted proteins. Now the number to remember from the whole section. Folding is not a landslide victory for one dominant force; it is a small net free-energy difference, typically five to fifteen kilocalories per mole, between a large unfolded ensemble and one or a few folded states, and both terms on the right are enormous and nearly cancel. Fifteen kilocalories per mole is about three hydrogen bonds. That is the entire safety margin holding your protein together. Two consequences worth saying out loud. It explains why a single buried point mutation, one Leu to Asp, can destabilise a protein completely, which is directly relevant to the variant scoring in Week 3. And it explains why free-energy prediction is hard: you are computing a small difference between two large quantities, so small relative errors in either term swamp the answer. That is the honest reason binding-affinity prediction is still unsolved, and it is the caveat behind every number in Week 6.
-->

---

## Quick Check 3 — Vote (A · B · C · D)

**Folding free energy is a small difference between two huge, nearly cancelling terms. What follows most directly?**

- **A)** One dominant force decides folding, so stability is easy to predict
- **B)** Small relative errors in either term can swamp the predicted value
- **C)** Stability is largely insensitive to single buried point mutations
- **D)** Hydrogen bonds contribute essentially nothing to folded stability

<!--
QUICK CHECK 3 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 3

**Folding free energy is a small difference between two huge, nearly cancelling terms. What follows most directly?**

- **A)** One dominant force decides folding, so stability is easy to predict
- **✓ B) Small relative errors in either term can swamp the predicted value**
- **C)** Stability is largely insensitive to single buried point mutations
- **D)** Hydrogen bonds contribute essentially nothing to folded stability

> Why: A 5-15 kcal/mol net margin between huge terms means tiny relative errors swamp any free-energy prediction.

<!--
B is correct: the net margin is only 5-15 kcal/mol while enthalpy and entropy terms are each enormous, so a small percentage error in either term is larger than the answer itself. That is the honest reason free-energy and affinity prediction remain hard. A is the landslide misconception the slide rejects: no single force dominates. C is backwards, since the tiny margin is exactly why one buried Leu to Asp mutation can unfold a protein. D is wrong because each hydrogen bond is weak but there are hundreds, and 15 kcal/mol is only about three of them. Bridge: next we look at the backbone angles that limit where the chain can go at all.
-->

---

## phi, psi, and Reading the Ramachandran Plot

- phi: C(-1)-N-CA-C; psi: N-CA-C-N(+1); omega is ~180 degrees, trans
- Allowed regions are set by steric clashes and nothing else
- Lower-left basin is the right-handed alpha helix; upper-left is beta
- Gly fills the left-handed basin; Pro is locked near phi -60
- phi/psi scatter with the alpha, beta and left-handed alpha basins annotated

![](img/01_foundations_ml/s22_img09.webp)

<!--
Draw a single peptide unit on the board and label the four atoms of each dihedral explicitly, because this exact drawing is what students reproduce computationally in the workshop. For phi you need the carbonyl carbon of the previous residue, so the first residue of a chain has no phi. For psi you need the nitrogen of the next residue, so the last residue has no psi. Those two missing values are the first thing that breaks a naive loop in Bio.PDB. Omega is the peptide bond dihedral, nearly always planar at about 180 degrees, trans, because the C-N bond has partial double-bond character; cis peptide bonds occur almost exclusively before proline, at roughly five percent of observed prolines. So per residue there are only two free backbone degrees of freedom, which is why a two-dimensional plot can describe backbone conformation at all. The Ramachandran plot maps which phi and psi combinations are physically allowed, and the criterion is purely steric: which atoms bump into each other. Nothing about hydrogen bonding or hydrophobicity enters. Orient the class on the axes, both running -180 to +180. The large lower-left basin is the right-handed alpha helix near -57, -47. The upper-left basin is extended, covering beta strands and polyproline. The small basin in the upper right is left-handed alpha, occupied almost entirely by glycine. Roughly three quarters of the plot is empty, and that emptiness is information: backbone conformational space is far smaller than two free angles per residue suggests, which is part of why structure prediction is tractable. Finish with the two outliers, because students meet them within the hour. Glycine has no C-beta to clash with its neighbours, so it populates a much larger region, and real proteins stud their tight turns with glycines because nothing else fits. Proline's ring locks phi near minus sixty and restricts psi, and it has no amide hydrogen to donate, so it cannot make the i to i+4 helical bond, which is why it is a classic helix breaker. Validation tools always score Gly and Pro on separate panels for exactly this reason.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**Your predicted model has 6 percent of its non-Gly, non-Pro residues in disallowed Ramachandran regions. What is the most defensible conclusion?**

- **A)** Local backbone geometry is unphysical, so refine before docking on it
- **B)** Nothing is wrong; 6 percent outliers is normal for any structure
- **C)** The sequence must be wrong, so re-fetch it from UniProt
- **D)** Ramachandran statistics only apply to X-ray structures, so ignore it

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 4

**Your predicted model has 6 percent of its non-Gly, non-Pro residues in disallowed Ramachandran regions. What is the most defensible conclusion?**

- **✓ A) Local backbone geometry is unphysical, so refine before docking on it**
- **B)** Nothing is wrong; 6 percent outliers is normal for any structure
- **C)** The sequence must be wrong, so re-fetch it from UniProt
- **D)** Ramachandran statistics only apply to X-ray structures, so ignore it

> Why: Good structures keep over 98 percent in favoured regions, so 6 percent disallowed flags unphysical geometry.

<!--
A is correct: a well-refined structure puts over 98 percent of its non-Gly, non-Pro residues in favoured regions and essentially none in disallowed ones, so 6 percent disallowed is a red flag. B is tempting because six percent sounds small, but it is far outside what good models show. C is a non-sequitur: a wrong sequence produces a wrong model, not specifically bad dihedrals. D is false and is the key point: Ramachandran statistics are geometry, not crystallography, so they apply equally to predicted models, next to pLDDT and PAE. A comfortable global pLDDT can still hide a mangled loop lining your pocket. Bridge: the habit is to find the cheap check that falsifies a number, and section 3 asks where experimental structures, and their error bars, come from.
-->

---

<!-- _class: lead -->

## Section 3 of 5 · What experiment sees, and the PDB/UniProt coverage gap

*5 slides · 2 quick checks*

---

## Three Ways to See a Protein

- X-ray: ordered crystals diffract, rebuilt into electron density
- Cryo-EM averages frozen single particles; NMR gives a solution ensemble
- Choose the method by sample state and molecular size, not by fashion

![](img/01_foundations_ml/s26_img10.webp)

<!--
One sentence per method, framed around what physical sample state it needs and what it is best suited for. X-ray crystallography: you crystallise the protein and use diffraction patterns to reconstruct electron density. It needs ordered crystals, which is the hard part, and in return it gives atomic resolution. Cryo-electron microscopy: you flash-freeze single particles, image thousands of them and computationally average into a 3D map. No crystal is needed, so it has become the method of choice for large complexes, flexible assemblies and membrane proteins that refuse to crystallise, and its resolution has improved dramatically since the resolution revolution. NMR spectroscopy: a solution-state method that yields an ensemble of models rather than one, which makes it uniquely informative about conformational flexibility, but it is limited by protein size. If your target is a big flexible membrane complex, that is a cryo-EM problem, and if it is a 12 kilodalton domain whose dynamics you care about, that is an NMR problem. The reason to hold all three in mind while choosing a target is that the absence of a structure is rarely random. It usually means the protein defeated one of these three methods for a specific physical reason, disorder, size or refusal to crystallise, and that same reason is often what makes prediction hard too.
-->

---

## Resolution: Lower Number Means Better

- Resolution is a distance in Angstroms, so a lower number is better
- 1.5 A is excellent; at 3.5 A side-chain positions are largely guesses
- Read R-free alongside it; NMR ensembles have no resolution at all

![](img/01_foundations_ml/s27_img11.webp)

<!--
The counterintuitive part first: resolution is a distance, so a lower number is better. One point five Angstroms is excellent, meaning individual atoms and ordered water molecules are resolved and side-chain rotamers are trustworthy. Three point five Angstroms is coarse: you can trace the backbone, but side-chain positions are substantially modelled rather than observed. That matters enormously if you plan to dock a ligand into a pocket lined by those side chains, which every team here will do in Week 5. R-free is the second number, and it is the cross-validated measure of how well the model actually explains data that were held out of refinement. A structure with excellent nominal resolution and a bad R-free has been overfitted, and note that the word overfitted means exactly the same thing here as it will in section 4: a model tuned until it explains the data it was fitted to and not the data it was not. Get in the habit of reading both numbers together before you download coordinates. And note that NMR entries have no resolution at all, because they are ensembles; you judge them by restraint violations and ensemble spread instead. The habit to build is that a structure is a model with an error bar, not a photograph, and the entry page tells you the size of the error bar if you read it.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**For your target, entry X is 1.6 A with R-free 0.38 and entry Y is 2.2 A with R-free 0.23. Which conclusion is most defensible?**

- **A)** X is better, since resolution alone ranks crystal structures
- **B)** Both are equivalent, since R-free matters only for NMR entries
- **C)** Y is unusable, since anything above 2 A is a coarse map
- **D)** X may be overfitted; Y's fit to held-out data is more credible

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 5

**For your target, entry X is 1.6 A with R-free 0.38 and entry Y is 2.2 A with R-free 0.23. Which conclusion is most defensible?**

- **A)** X is better, since resolution alone ranks crystal structures
- **B)** Both are equivalent, since R-free matters only for NMR entries
- **C)** Y is unusable, since anything above 2 A is a coarse map
- **✓ D) X may be overfitted; Y's fit to held-out data is more credible**

> Why: Read resolution and R-free together: a high R-free at good resolution signals overfitting to the refinement data.

<!--
D is correct: R-free measures how well the model explains data held out of refinement, so a nominally excellent resolution paired with a poor R-free suggests the model was tuned to its own data, the same overfitting we meet in section 4. A catches the habit of reading only one number off the entry page. B is wrong twice: R-free is a crystallographic cross-validation statistic, and NMR entries have neither resolution nor R-free. C overstates the scale: 3.5 A is coarse, while 2.2 A still gives a traceable backbone and mostly reliable side chains. Bridge: now we open the files that carry these numbers, PDB and mmCIF.
-->

---

## PDB and mmCIF: Same Atoms, Two Formats

- PDB and mmCIF store the same coordinates plus experimental metadata
- PDB is fixed-width and capped; mmCIF is uncapped and what predictors emit
- Biopython parses both, and you will do exactly that in the workshop

![](img/01_foundations_ml/s30_img12.webp)

<!--
Put a real PDB header and a real mmCIF header on screen so students recognise both before the workshop parsing exercise. The legacy PDB format is fixed-column, eighty characters wide, and that rigidity is why it broke: it cannot express chain identifiers longer than one character or atom serials beyond 99999, and modern ribosome and virus capsid structures blow past both. mmCIF is a key-value plus loop_ dictionary format with no such caps, and it is now the archive master format. It is also what AlphaFold and other predictors emit, so you will read far more mmCIF than PDB this term, starting next week. Both contain the same physical content: coordinates, occupancy, B-factors, plus experimental metadata including method, resolution, R-free and sequence. One thing to point at explicitly, because it returns next week: the B-factor column. In an experimental structure it reports positional uncertainty from the refinement, and in an AlphaFold model the same column is reused to carry per-residue pLDDT. Same column, completely different meaning, and confusing the two is a real mistake people make. If time allows, walk the RCSB website live, point at the method and resolution on the entry page, and show where the same values live inside the downloaded file that the workshop has already fetched for you.
-->

---

## PDB Answers 'What', UniProt Answers 'Why'

- Start at UniProt (what is it?), then RCSB (what structures exist?)
- UniProt's Structure cross-reference section is the fastest coverage check
- Cite Berman 2000 for the PDB and UniProt Consortium 2023 for UniProt

![](img/01_foundations_ml/s31_img13.webp)

<!--
The Protein Data Bank, hosted at RCSB and its partners, is the single global archive of experimentally determined structures, deposited as PDB or mmCIF files containing atomic coordinates, experimental metadata, resolution, R-free and sequence. UniProt is its companion sequence-and-function archive: canonical sequence, domain architecture, post-translational modifications, disease annotations, and cross-references straight to PDB entries. The workflow you will repeat all term is UniProt first, to answer what is this protein biologically, then RCSB, to answer what structures exist. The single fastest structural-coverage check available to you is the Structure cross-reference section of a UniProt entry. If it is empty, or lists only one truncated domain, or lists twenty entries that are all the same isolated kinase domain of a large multi-domain receptor, you have found a structure gap. Walk a live UniProt entry if time permits and point at that section explicitly, because your teams use it within the hour, and this is the evidence that criterion A of target selection actually rests on. Be honest about the limitation too: absence in UniProt's structure list is evidence of absence in the PDB, not proof that nobody has a structure, so teams should also check whether a recent preprint has solved the thing they are betting on.
-->

---

## The Structure Gap Is the Course's Premise

- Membrane proteins, disordered regions and big assemblies are underserved
- AI prediction adds value in that gap, but testing it needs ligand data
- The workshop shortlist has already been screened on both criteria

![](img/01_foundations_ml/s32_img14.webp)

<!--
Say clearly that the funnel counts are illustrative orders of magnitude, not audited figures, and that the shape is what matters. Structural coverage is deeply uneven. Many disease-relevant proteins, especially membrane proteins, intrinsically disordered regions and large multi-domain assemblies, have no high-confidence experimental structure at all. That gap is precisely why AI structure prediction matters and why the first module exists. But now close the loop with the selection logic the workshop will operationalise, because the funnel has two filters in it and both are mandatory. First, missing or low-confidence experimental structure, so that AI prediction adds genuine value rather than reproducing a known answer. Second, a well-characterised druggable pocket with documented small-molecule ligands in ChEMBL or BindingDB, so that Week 5 docking and virtual screening have real actives to benchmark against. Every candidate on the shortlist has already been checked against both, and the last two rows of this funnel are the two criteria in disguise. Note what the funnel implies about the field as a whole: the intersection is small. Most of the proteins where prediction would help most are also the proteins where nobody has any pharmacology, and that asymmetry is a real strategic problem in drug discovery, not an artefact of this course's constraints.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**UniProt lists 20 PDB entries for your target, all covering the same isolated kinase domain. What should you conclude?**

- **A)** Coverage is complete, so AI prediction has nothing to add here
- **B)** The entries are duplicates, so the PDB listing is unreliable
- **C)** There is a structure gap: the other regions remain unsolved
- **D)** The protein is undruggable, since it was never solved full-length

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 6

**UniProt lists 20 PDB entries for your target, all covering the same isolated kinase domain. What should you conclude?**

- **A)** Coverage is complete, so AI prediction has nothing to add here
- **B)** The entries are duplicates, so the PDB listing is unreliable
- **✓ C) There is a structure gap: the other regions remain unsolved**
- **D)** The protein is undruggable, since it was never solved full-length

> Why: Coverage is per region: twenty copies of one domain still leave the rest of the protein as a structure gap.

<!--
C is correct: the Structure cross-reference section is the fastest coverage check, and twenty entries of one isolated domain of a larger protein is exactly the pattern that signals a gap for the remaining regions, which is where AI prediction adds value. A catches counting entries instead of reading what they cover. B is wrong because repeated structures of one domain, for example with different ligands, are normal and informative. D confuses structural coverage with druggability, which depends on a pocket and ligand evidence, the second filter in the funnel. Bridge: to predict and evaluate anything we must first turn proteins into numbers, so section 4 starts with tensors.
-->

---

<!-- _class: lead -->

## Section 4 of 5 · ML essentials: tensors, networks, loss, and how generalisation fails

*6 slides · 2 quick checks*

---

## Proteins Are Tensors, and Shape Is What Breaks

![](img/01_foundations_ml/s36_img15.webp)

<!--
This section replaces what used to be a whole self-study primer week, so it is deliberately narrow. The test for including anything is whether you need it to read next week's Evoformer diagram and Week 3's embedding space without being lost. Start here. Vector, matrix and tensor are the same object at different ranks: one axis, two axes, any number of axes. PyTorch calls them all tensors, so use that word. The only property that matters day to day is the shape. Once digitised, a protein is a handful of shapes and you will meet the same four all term: L by 20 for a one-hot sequence, N by 3 for atomic coordinates, L by L for anything pairwise such as a contact map or a PAE matrix, and L by 1280 for per-residue ESM-2 embeddings, with a batch dimension B prepended whenever you process several at once. Adopt the convention and keep it: B for batch, L for length, D for feature dimension, N for atoms. The reason to hammer shapes rather than mathematics is empirical: in every cohort, the errors that cost students hours were shape mismatches, transposes and off-by-one residue indexing, not misunderstood linear algebra. So the habit starts today. After every line that touches a tensor, print the shape, check it against what you predicted, and only delete the prints once the notebook runs end to end. A wrong shape that raises an error is a good day. A wrong shape that broadcasts silently into something plausible is the bad one. One forward pointer worth making now: an L by 20 one-hot row says nothing about similarity, because every pair of distinct residues is equidistant, whereas an L by 1280 embedding row places chemically similar residues near each other. That difference is the entire subject of Week 3.

Summary bullets (moved off-slide): A tensor is numbers plus a shape: one-hot L x 20, coords N x 3, PAE L x L
ESM embeddings are L x 1280, and a batch prepends B
Most bugs are shape bugs: say the shape out loud before every operation
-->

---

## Matmul, Broadcasting, and a Shape Error Read

- Matmul: (n, k) times (k, m) gives (n, m); a linear layer is exactly this
- Broadcasting aligns shapes from the right and stretches size-1 axes
- Shape errors name both shapes; a silent wrong broadcast is the real danger

![](img/01_foundations_ml/s37_img16.webp)

<!--
Say the matmul rule as a sentence students can recite: the inner dimensions must agree and they disappear, the outer dimensions survive and become the output shape. (32, 128) times (128, 64) gives (32, 64). If they can do that in their heads, most shape errors evaporate before they happen. Give the interpretation too: a matrix multiply is a grid of dot products at once, row i of A is one example, column j of B is one learned feature detector, and C[i,j] is how strongly example i triggers detector j. A dense layer is literally x @ W.T + b, so when they read nn.Linear(128, 64) they should picture a weight matrix consuming 128 features and emitting 64. Warn them now that nn.Linear stores its weight as (out_features, in_features), the transpose of what you would write on paper, because that convention causes the error on this slide. Broadcasting next, and the rule is mechanical: line the two shapes up from the right-hand end, and at each position the sizes must either be equal or one of them must be 1, in which case that axis is stretched conceptually without allocating memory. That is how a bias of shape (D,) is added to a batch of shape (B, D), and it is how you build a distance matrix with no Python loop, coordinates of shape (N, 3) viewed as (N, 1, 3) and (1, N, 3), which you will use in Week 6. Then teach the reading procedure for the error itself, because every student meets this within twenty minutes of the workshop. The message gives both operand shapes in order, the first belonging to the left of the operator and the second to the right. Find the two lines that created those tensors and compare the inner dimensions. The fix list is short: transpose when two axes are in the wrong order, unsqueeze or index with None when an axis is missing, reshape only when you genuinely mean to reinterpret the layout. Never reach for reshape just to silence an error, because it will happily shuffle your data into something that runs and means nothing. And the truly dangerous case raises nothing at all: subtract predictions of shape (32, 1) from targets of shape (32,) and you silently get a (32, 32) matrix, so your loss averages 1024 nonsense numbers and trains to something.
-->

---

## Quick Check 7 — Vote (A · B · C · D)

**In PyTorch, preds has shape (32, 1) and targets has shape (32,). What does preds - targets produce?**

- **A)** A (32, 32) matrix, silently, so the loss averages 1024 numbers
- **B)** A RuntimeError, because the two shapes cannot be broadcast
- **C)** A (32,) vector of per-example residuals, as intended
- **D)** A (32, 1) column of per-example residuals, as intended

<!--
QUICK CHECK 7 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 7

**In PyTorch, preds has shape (32, 1) and targets has shape (32,). What does preds - targets produce?**

- **✓ A) A (32, 32) matrix, silently, so the loss averages 1024 numbers**
- **B)** A RuntimeError, because the two shapes cannot be broadcast
- **C)** A (32,) vector of per-example residuals, as intended
- **D)** A (32, 1) column of per-example residuals, as intended

> Why: Aligned from the right, (32,1) and (32,) broadcast to (32,32): no error, just a loss over 1024 nonsense numbers.

<!--
A is correct: line the shapes up from the right, (32, 1) against (1, 32) after the missing axis is treated as size 1; each size-1 axis stretches, giving (32, 32), and the mean squared error averages 1024 mostly meaningless differences and still trains. B is what students hope for, but the shapes are broadcast-compatible, so nothing raises. C and D are the intended results and would need targets reshaped to (32, 1) or preds squeezed to (32,). This is why a wrong shape that raises is a good day. Bridge: next we stack these matrix multiplies into a network and see why a nonlinearity is needed.
-->

---

## Stacked Layers Plus One Nonlinearity

- Each layer: multiply by weights, add bias, apply ReLU or GELU
- Without an activation, two linear layers collapse into one
- One-hot times W is a row lookup, which is what an embedding layer is
- This same block sits inside every transformer layer you will meet
- A feedforward network: alternating linear layers and nonlinearities

![](img/01_foundations_ml/s40_img17.webp)

<!--
A feedforward network is nothing more than a stack of linear transformations, each a matrix multiply plus a bias, with a nonlinearity such as ReLU or GELU after each one. That is the whole object. The activation is applied to every element independently, and it is the entire reason depth means anything: stack two linear layers with nothing between them and the product of the two weight matrices is a single matrix, so you have built one linear layer at twice the cost. Students verify that numerically in the workshop rather than taking it on trust. ReLU is max of zero and z, keep positives and zero negatives. It costs one comparison per number and it broke the field open around 2012 because it does not saturate the way sigmoid and tanh do, so gradients keep flowing through deep stacks. Practical advice: ReLU or GELU for hidden layers, no activation on a regression output because you want the whole real line, sigmoid or softmax on a classification output, and GELU is the smooth variant used inside every transformer you will meet from next week. Once the collapse is blocked, depth does real work: each layer builds features out of the previous layer's features, and in a protein model the analogue of edges then textures then object parts is local chemistry, then secondary-structure propensity, then long-range contacts. Now the observation worth five minutes at the board, because it is the bridge to Week 3. Take a four-residue toy peptide, one-hot encoded as 4 by 20, and multiply by a 20 by 3 weight matrix. Inner dimensions match, so the answer is 4 by 3. But because every row of the input is one-hot, the multiply selects exactly one row of W and discards the rest. Matrix multiplication by a one-hot matrix is precisely a lookup table, which is why an embedding layer in PyTorch is implemented as indexing rather than a matmul, and why learned embedding and learned lookup mean the same thing. Add the bias, which broadcasts over all four rows, apply ReLU elementwise, and you have three learned numbers per residue. Swap three for 1280 and that is ESM.
-->

---

## Loss, Gradient Descent, and the Training Curve

- The loss compresses every error the model made into one scalar
- Step against the gradient, scaled by the learning rate
- Tune the learning rate first; Adam at 1e-3 is the usual default
- Flat: rate too small; spikes or NaN: too large. Always plot the curve
- A run that is going well: both curves falling, gap small and stable

![](img/01_foundations_ml/s41_img18.webp)

<!--
Training is four words repeated: loss, gradient, step, repeat. The loss is where your scientific judgement enters the model. Mean squared error is the default for predicting a number, and squaring the residuals means an error of two log units costs four times an error of one, so it chases outliers hard; absolute error is more robust if your assay has bad measurements. Cross-entropy for classification punishes confident wrong answers severely, which is what you want when a probability will be acted on. Then the point that matters for the rest of the course: the metric you care about scientifically is often not differentiable, so it cannot be the training loss. Enrichment factor in Week 5 is step-like, so its gradient is zero almost everywhere. Train on a smooth surrogate, evaluate on the metric you care about, and remember that the two can disagree. Gradient descent next, with the blindfolded-hiker picture made precise. You stand on a surface whose height is the loss and whose horizontal coordinates are the parameters. You cannot see the landscape but you can feel the slope, and that slope is the gradient, the vector of partial derivatives of the loss with respect to each parameter. It points uphill, so you step the other way by an amount set by the learning rate. Write it on the board: w becomes w minus eta times dL/dw. That single line is all of training, and backpropagation is just the chain rule applied automatically to get every partial derivative in one backward sweep. Yes, it can settle in a local minimum, and in high dimensions that matters less than students expect; momentum and Adam are refinements of the same idea. Then define the three words in every training log: learning rate is the step size and the first knob to tune, batch is how many examples are averaged per step, epoch is one full pass, so 1000 examples at batch 32 is 32 steps. Finally read the curve. The healthy shape is both curves falling then flattening, validation just above training and stable. Flat from step one means the learning rate is far too small or the optimiser never received the parameters. Spikes or NaN mean it is too large, or the inputs were never standardised.
-->

---

## Overfitting, and the Split That Catches It

- Train fits weights, validation makes choices, test reports once
- Underfit: high error on both; overfit: near-zero train, poor test
- Stop at the epoch with the lowest validation loss, not the last one
- Zero training error on real assay data is a symptom, not an achievement
- Train and test error as capacity grows on a fixed-size dataset

![](img/01_foundations_ml/s42_img19.webp)

<!--
Three splits, three jobs, and the jobs must not be mixed. The training set fits the parameters. The validation set makes every choice you make as a human: how many layers, which learning rate, when to stop, which candidate model to keep. The test set answers one question exactly once, which is how this performs on data it has never met. The failure is almost never deliberate. It looks like this: you train, you check the test score, it disappoints, so you add a layer and check again, eleven times. Nothing dishonest happened at any single step, but you used the test set to make eleven decisions and it is now a validation set with an optimistically biased score. The discipline is to write the test split to disk at the start of the project and not load it until the end. Now read the figure left to right. The linear model underfits: both errors are high and close, because the model is too rigid to capture the relationship at all. Capacity helps for a while. Then the huge model reaches almost zero training error while its test error climbs above the linear model's, because it has enough parameters to memorise the individual training compounds including their measurement noise, and memorisation does not transfer. The gap between the bars is the diagnostic. Small gap with high error means underfitting, so add capacity or better features. Large gap with near-zero training error means overfitting, so get more data, cut capacity, or regularise. The cheapest regularisation is early stopping: monitor validation loss every epoch, keep the weights from the best epoch, stop when it has not improved for a set patience. Weight decay penalises large weights, typically 1e-4 to 1e-2. Dropout zeroes units at random during training and is switched off at evaluation. But the honest ranking is that none of these beats collecting more data, and second best is starting from a pretrained model that has already seen millions of related examples, which is the strategy from Week 3 onward and the reason this field runs on ESM and AlphaFold rather than on nets trained from scratch. Students reproduce this whole slide numerically in workshop step 4, on twenty points, in about six minutes.
-->

---

## The Three Leaks This Field Actually Suffers

- Leakage: test information reaches the model; the symptom is a great score
- Homology leak: a test protein 80 percent identical to a training protein
- Analogue leak: random ligand split; contamination: benchmark in training

![](img/01_foundations_ml/s43_img20.webp)

<!--
This is the most important slide in the section, so protect its time. Overfitting is a visible failure: you look at the test score, it is bad, you fix something. Leakage is invisible: the test score is excellent, you publish, and the model does nothing useful when somebody else applies it. Nothing raises an exception, because from the machine's point of view everything ran correctly. The mechanical version is easy to state and easy to commit. Standardise features using the mean and standard deviation of the whole dataset and only then split, and every test example has contributed to preprocessing the training data. The fix is trivial: fit the scaler on the training split only. Same for imputing before splitting, or selecting features by correlation with the target over everything. Students commit and then repair exactly this leak in workshop step 4. Now the three that matter here, and all three recur in Weeks 3, 5 and 6. First, homology leakage. Split proteins at random and a test protein may share 80 percent identity with a training protein, the same protein with a few substitutions, so your accuracy measures interpolation within a family and says nothing about a new fold. Cluster at 30 percent identity with MMseqs2 or CD-HIT and split whole clusters, which is why CASP uses unreleased structures. Second, analogue leakage. Medicinal-chemistry datasets are series, forty compounds around one scaffold, so a random split gives nearly every test compound a near-twin in training and you have measured interpolation within a series rather than the ability to prioritise a new chemotype. Split by scaffold, and Week 5 shows you how large the drop is on your own compound set. Third, benchmark contamination. Many pretrained models were trained on the whole PDB, so evaluating them on a complex deposited before their training cut-off tells you what they memorised. Check the cut-off date and prefer targets deposited after it. The honest summary is one line: define a group, split by group, and state in the paper what the group was. Wallach and Heifets showed that most ligand-based benchmarks were measuring this rather than accuracy.
-->

---

## Quick Check 8 — Vote (A · B · C · D)

**An affinity model scores test R2 = 0.9 after a random split of compounds drawn from a few 40-compound scaffold series. Most defensible reading?**

- **A)** The model generalises well to genuinely new chemotypes
- **B)** The score likely reflects analogue leakage; re-split by scaffold
- **C)** Overfitting is ruled out, because the test score is high
- **D)** Random splits are conservative, so true performance is even higher

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 8

**An affinity model scores test R2 = 0.9 after a random split of compounds drawn from a few 40-compound scaffold series. Most defensible reading?**

- **A)** The model generalises well to genuinely new chemotypes
- **✓ B) The score likely reflects analogue leakage; re-split by scaffold**
- **C)** Overfitting is ruled out, because the test score is high
- **D)** Random splits are conservative, so true performance is even higher

> Why: A random split gives each test compound a near-twin in training; split by scaffold to measure new chemotypes.

<!--
B is correct: medicinal-chemistry data come in series, so a random split leaves nearly every test compound with a close analogue in training, and the score measures interpolation within a series. Split by scaffold, the group, and report what the group was. A is exactly the unjustified claim leakage produces. C confuses the two failures: overfitting shows as a bad test score, while leakage hides behind a suspiciously good one. D is backwards; random splits are the optimistic choice here, and Week 5 shows how large the drop is under a scaffold split. Bridge: with those habits in hand, section 5 turns to choosing the target you will carry all term.
-->

---

<!-- _class: lead -->

## Section 5 of 5 · Choosing a target you can carry to the capstone

*4 slides · 2 quick checks*

---

## Two Criteria That Define a Usable Target

- Criterion A: no high-confidence experimental structure exists
- Criterion B: a characterised druggable pocket with documented ligands
- Ligand evidence must come from ChEMBL, BindingDB or DUD-E
- Instructors pre-checked five candidates against both criteria
- A usable target must sit in the intersection of both criteria

![](img/01_foundations_ml/s47_img21.webp)

<!--
Spend three or four minutes here, because this is the highest-stakes thing in the deck. A target that already has a 1.5 Angstrom crystal structure of the form you care about makes the first module pointless: there is nothing for AI prediction to add, and you will spend Week 2 reproducing a known answer. A target with no known ligands whatsoever makes Week 5 silently unworkable, because virtual screening and enrichment benchmarking need actives to recover, and no actives means no enrichment to measure. Neither failure announces itself today. Both surface in Week 5, when it is far too late to switch, and in a seven-week term there is no slack at all to recover from that. So we are not doing fully open selection. You choose from an instructor-curated shortlist of five disease-relevant candidates, each already confirmed to lack a high-confidence experimental structure of the disease-relevant form and to have a characterised druggable small-molecule pocket with documented actives in ChEMBL, BindingDB or DUD-E. The vetting is done. Take the gift. Say the two criteria in the students' own working language before moving on, because they will write them into the charter within the hour: criterion A is what makes prediction worth doing, criterion B is what makes evaluation possible, and a project that satisfies only one of them is a project that dies quietly halfway through the term. If a team wants to go off-list, the burden is entirely on them to demonstrate both axes with citations before they leave the room today, not afterwards by email.
-->

---

## The Decision Grid for Target Choice

- Only the bottom-right quadrant supports the whole pipeline
- Famous kinases sit top-right; dark proteins sit bottom-left and break Week 5
- All five shortlist candidates sit in the bottom-right quadrant

![](img/01_foundations_ml/s48_img22.webp)

<!--
Walk the four quadrants and name the failure in each. Top-left, a solved structure with no ligands: prediction adds nothing because the answer already exists, and Week 5 has nothing to benchmark. Top-right, the well-studied target with a crystal structure and a rich ligand set: docking would work beautifully but prediction is moot, and this is where the famous kinases live. It is also the quadrant teams drift into, because they recognise the name, and recognition is not a criterion. Bottom-left, the genuinely dark protein with neither structure nor ligands: prediction is exciting and Week 5 collapses, silently, in week five. Bottom-right is the only quadrant that carries a team through all three modules, and every candidate on the shortlist sits there. Two refinements worth adding out loud, because the axes are less binary than the grid suggests. First, structure existence is per-region, not per-protein: a target can have twenty PDB entries that all cover the same isolated kinase domain while the full-length, membrane-associated or active-state form you actually care about has never been solved, and that still counts as criterion A satisfied, provided the team says explicitly which region is missing. Second, ligand evidence has a quality axis: a hundred measured IC50 values against the pocket you intend to dock into is criterion B, whereas three cell-based actives with no known binding site is not, because you cannot benchmark a pose against a phenotype. Make the teams state the region and name the pocket, not just the protein.
-->

---

## Quick Check 9 — Vote (A · B · C · D)

**A team proposes a famous kinase with many crystal structures of the relevant form and thousands of ChEMBL actives. Where does it sit?**

- **A)** Bottom-right: it supports the whole pipeline
- **B)** Bottom-left: Week 5 docking has nothing to benchmark
- **C)** Top-left: neither prediction nor docking adds value
- **D)** Top-right: docking works, but prediction has nothing to add

<!--
QUICK CHECK 9 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 9

**A team proposes a famous kinase with many crystal structures of the relevant form and thousands of ChEMBL actives. Where does it sit?**

- **A)** Bottom-right: it supports the whole pipeline
- **B)** Bottom-left: Week 5 docking has nothing to benchmark
- **C)** Top-left: neither prediction nor docking adds value
- **✓ D) Top-right: docking works, but prediction has nothing to add**

> Why: Solved structure plus rich ligands is top-right: great for docking, but it fails criterion A, so prediction is moot.

<!--
D is correct: many structures of the form you care about plus abundant actives places the target top-right, where docking works beautifully but AI prediction only reproduces a known answer, failing criterion A. A is the trap of name recognition; the bottom-right needs a missing structure. B describes a dark protein, which has neither structure nor ligands. C describes a solved structure with no ligands, the top-left. The refinement to add aloud: if only one domain were solved and the full-length form were not, criterion A could still hold, provided the team names the missing region. Bridge: next, what goes on the one-page charter that records this choice.
-->

---

## What Goes in the Target Charter

- Six fields, one page, due at the end of today's workshop
- The charter anchors every workshop from Week 2 to the capstone
- Ligand evidence: cite specific ChEMBL or BindingDB entries, not 'known'

![](img/01_foundations_ml/s51_img23.webp)

<!--
The deliverable due at the end of the workshop is a one-page Target Charter with these six fields: the UniProt ID, a sequence and domain summary, the structural-coverage gap, pocket evidence, ligand evidence, and the specific question your team will pursue. Two fields deserve extra attention. Structure gap means you have actually searched RCSB and looked at the AlphaFold DB confidence for the region you care about, not just noticed that the entry list looks short. Ligand evidence is the field teams habitually fudge. Writing that ligands are known in the literature is not evidence. Write down specific ChEMBL identifiers with measured IC50 or Ki values, or a named DUD-E set. That is what Week 5 needs in order to build an actives-and-decoys benchmark, and if it is missing, Week 5 has nothing to measure enrichment against. The last field, one sentence naming your question, is the one you will be grateful for in Week 7. Name the failure mode I have watched every time this course runs: teams gravitate to a famous target because they recognise the name, then discover in week five that it fails criterion A. The shortlist has done that vetting for you, so choosing from it is strongly encouraged over an open search, and you must not leave with a decision but no written charter. The writing is what forces the check. The charter is also the first graded artefact of the course, and it is the file that every later workshop opens first, so treat one page as a real constraint rather than a suggestion.
-->

---

## The Target You Pick Today Ships in Week 7

- Grading maps onto the three modules plus the Week 7 capstone
- Every later week reuses this protein: Week 5 its ligands, Week 6 its model
- There is no reset, so read the syllabus milestone calendar first

![](img/01_foundations_ml/s52_img24.webp)

<!--
End on the stakes, stated plainly: the protein your team picks today is the one you defend in Week 7. There is no reset point in this course, and with seven weeks instead of ten there is no spare week to recover from a bad choice either. The same accession follows you into structure prediction and confidence assessment next week, into a designed binder in Week 4, into screening against its pocket in Week 5, and into ML-driven MD in Week 6, before the capstone reports the whole chain end to end. Grading maps onto the three modules, one milestone each, plus that capstone, and the very first graded artefact is the one-page charter written in today's workshop. Open the syllabus milestone calendar so the mapping looks real rather than rhetorical. Then set expectations about today honestly. You have touched hierarchy, chemistry, forces, Ramachandran space, three experimental methods, two archives, tensors, a network, a loss, overfitting and leakage: an enormous surface area with almost no depth, deliberately. If a topic felt thin, note which week owns it. Attention and embeddings are Week 3. Confidence metrics are Week 2. Docking scoring is Week 5. Force fields and machine-learned potentials are Week 6. That is also why three slides went on selection criteria for what looks like a small administrative choice: it is the only decision made today that you cannot undo. Now go and make it, and write it down before you leave the room.
-->

---

## Quick Check 10 — Vote (A · B · C · D)

**Which ligand evidence in your Target Charter best satisfies criterion B?**

- **A)** A review stating that several inhibitors are known in the literature
- **B)** Three cell-based actives with no known binding site
- **C)** ChEMBL IDs with measured IC50 values against the intended pocket
- **D)** An AlphaFold model showing a deep, well-formed surface pocket

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 10

**Which ligand evidence in your Target Charter best satisfies criterion B?**

- **A)** A review stating that several inhibitors are known in the literature
- **B)** Three cell-based actives with no known binding site
- **✓ C) ChEMBL IDs with measured IC50 values against the intended pocket**
- **D)** An AlphaFold model showing a deep, well-formed surface pocket

> Why: Week 5 needs real actives with measured potencies at the pocket you dock into; named ChEMBL entries provide that.

<!--
C is correct: specific ChEMBL identifiers with measured IC50 or Ki values against the pocket you intend to dock into are what Week 5 needs to build an actives-and-decoys benchmark. A is the vague evidence teams habitually write; saying ligands are known is not evidence. B fails the quality axis: you cannot benchmark a pose against a phenotype when the binding site is unknown. D is pocket evidence, a different charter field, and a predicted pocket says nothing about documented actives. Bridge: close with the takeaways, then go and write the charter before leaving the room.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ Side-chain chemistry decides burial; phi and psi decide the local backbone conformation
- ✓ Folding wins by only 5-15 kcal/mol, so many weak forces and no dominant one
- ✓ Lower resolution number is better: 1.5 A is excellent, 3.5 A is coarse, and read R-free too
- ✓ PDB says which structures exist, UniProt says what the protein does; coverage is uneven
- ✓ Proteins are tensors: L x 20, N x 3, L x L. A network is linear layers plus a nonlinearity
- ✓ Leakage beats overfitting for damage: split by homology, by scaffold and by date

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 1 Workshop — To the Workshop: Parse, Check, Then Choose

- The environment is shipped and 6LU7 is pre-fetched, so validation is a two-minute cell
- Parse the structure, compute phi and psi, plot your own Ramachandran, run DSSP
- Three numerical checks: read a shape error, plot loss curves, catch an overfit
- In teams, verify both criteria on a shortlist target and write the one-page charter

<!--
That is the vocabulary for the term: hierarchy, forces, dihedrals, resolution, archives, shapes, loss, overfitting, leakage. None of it is deep yet, and each piece has a week that owns it. Now go and make it concrete. Two changes from previous years, both to protect the decision at the end. The environment is pre-built, as a conda lock file and as a Colab notebook, and 6LU7 is already in the repo, so nobody spends this session installing software or waiting on downloads: the check is one cell and two minutes. And the old self-study primer notebook has been compressed into a single step, three numerical checks that you read and fix rather than type from scratch, a shape error, a set of loss curves and an overfit caught by a validation split. Then settle the one thing that outlives today. Pick your target from the vetted shortlist, confirm both criteria yourselves, name the missing region and the ChEMBL actives, and write the charter before you leave the room. The protein you choose in the next ninety minutes is the one you defend in Week 7.
-->

---

## Key References

- Berman, H.M., et al. (2000). The Protein Data Bank. Nucleic Acids Research, 28(1), 235-242.
- The UniProt Consortium (2023). UniProt: the Universal Protein Knowledgebase. Nucleic Acids Research, 51(D1), D523-D531.
- Branden, C. & Tooze, J. Introduction to Protein Structure, 2nd ed. Garland Science. (Chapters 1-3 on structural hierarchy and the Ramachandran plot)
- Cock, P.J.A., et al. (2009). Biopython: freely available Python tools for computational molecular biology and bioinformatics. Bioinformatics, 25(11), 1422-1423.
- Goodfellow, I., Bengio, Y., & Courville, A. (2016). Deep Learning. MIT Press. Chapters 5-7. (Tensors, networks, loss, generalisation)
- Wallach, I. & Heifets, A. (2018). Most Ligand-Based Benchmarks Measure Overfitting Rather than Accuracy. J. Chem. Inf. Model. 58(5), 916-932.
- Jumper, J., et al. (2021). Highly accurate protein structure prediction with AlphaFold. Nature, 596, 583-589.
