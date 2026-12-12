---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 07 · Integrative Capstone: Assembling and Defending the Pipeline

## Capstone

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**If four steps in a pipeline each work 80% of the time and errors are independent, how often does the whole chain of four work?**

- **A)** About 80%, since each individual step is reliable
- **B)** About 41%, because the per-step rates multiply
- **C)** About 95%, since independent errors tend to cancel
- **D)** 100%, if you keep only the best step's output

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Opener

**If four steps in a pipeline each work 80% of the time and errors are independent, how often does the whole chain of four work?**

- **A)** About 80%, since each individual step is reliable
- **✓ B) About 41%, because the per-step rates multiply**
- **C)** About 95%, since independent errors tend to cancel
- **D)** 100%, if you keep only the best step's output

> Why: 0.8 to the fourth is about 0.41; reliabilities multiply along a chain, they do not average or cancel.

<!--
The point of the warm-up is to expose the intuition this whole lecture attacks: that a chain of individually good steps is itself good. Option B is right because independent reliabilities multiply, so 0.8^4 is about 0.41, not 0.8. Option A is the default error students make, quoting a typical stage as if it were the whole. Option C imagines errors cancelling, but there is no mechanism for a later stage to undo an upstream mistake. Option D is the cherry-pick fallacy, reporting the strongest link instead of the chain. Hold the vote, reveal B, and tell them section 2 makes this precise for real confidences.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Trace how each module's output became the next module's input in your own project, loops included
2. Build a stage-by-stage confidence dossier instead of quoting one final number
3. Pin versions, log seeds and snapshot databases so a peer can regenerate your headline figure
4. Name which benchmark a quoted number came from and what that benchmark does not test
5. Explain dual-use risk in your own generative design and say which guardrails would catch a retargeting
6. Say which steps an AI agent may run in your pipeline, and what you must verify yourself

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **From Sequence to System: Reconnecting the Three Modules** — *2 slides*
2. **Uncertainty Propagation Across Pipeline Stages** — *2 slides · 1 quick check*
3. **Reproducibility and Benchmarking in Practice** — *2 slides*
4. **Ethics and Biosecurity of AI-Driven Design** — *2 slides · 1 quick check*
5. **Assembling and Defending Your Own Pipeline** — *1 slide*
6. **AI Agents in the Structural Bioinformatics Pipeline** — *3 slides · 1 quick check*

<!--
Slide counts on this roadmap are what will be shown. Sixteen further slides are in the file but hidden, so they are skipped in presentation mode and stay available as backup for questions: the learning objectives, the module handoff table, five-confidences and robustness checks, the benchmark table and the train/test split pair, the dual-use definition card, the three-panel figure table, the slide on where an agent run breaks, three further quick checks (now numbered 4 to 6) and the reference list. Unhide any of them from the slide sorter if the room wants them.

The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 6 · From Sequence to System: Reconnecting the Three Modules

*2 slides*

---

## What Each Module Hands the Next, and How It Leaks

- Every handoff is a file, and the file carries the upstream errors with it
- Each row has one classic silent failure, not a loud crash
- The report must state which handoffs you actually checked

![](img/07_integrative_capstone/s07_img01.png)

<!--
Read the middle column, then the right column, and let the coupling land. Nothing in the right column throws an exception. A pocket defined on a loop at pLDDT 65 still produces a docking box; Vina still returns a ranked list; OpenMM-ML still integrates. The failure is epistemic, not computational, which is exactly why it survives all the way into a report. Three examples you will recognise from your own notebooks. First, if you never opened the PAE map in Week 2, you may have two domains that are each individually confident but whose relative orientation is unknown, and you drew a Week 5 box in the cleft between them. Second, if you accepted a ProteinMPNN sequence in Week 4 without checking which interface positions your own hotspots.csv had flagged, your binder may be perfectly foldable and functionally irrelevant. Third, the Week 6 evidence table has a row with no data in it, the binder dynamics row, and that emptiness has to survive into the capstone rather than quietly disappear. For the report I want one sentence per handoff: what I passed forward, what I checked before passing it, and what I chose to accept as risk. Six weeks gives you five handoffs, so that is five sentences, and they are among the cheapest marks in the assessment.

Concretely, your own Week 2 reference structure became your Week 5 docking receptor, so any error frozen into it rode straight downstream.
-->

---

## The Pipeline Is a Graph With Feedback Loops

- Simulation results should send you back to re-rank your docking poses
- Low confidence should send you back to re-model or to redesign
- A binder that will not refold sends you back to the hotspot definition
- Iterating is evidence of competence, not of failure

![](img/07_integrative_capstone/s08_img02.png)

<!--
Draw the arrows the other way for a minute. If a short ML-MD run shows your top-ranked pose drifting out of the pocket while pose four stays put, the correct action is not to report pose one with a caveat; it is to re-rank using the dynamics evidence and to say so. If the pLDDT trace shows your binding loop in the amber zone, the correct action is to re-predict with a deeper MSA or more recycles, or to pick a different, better-resolved site. If ProteinMPNN keeps refolding to the wrong shape on an RFdiffusion backbone, the backbone or the hotspot specification is probably the problem, not the sequence designer. Students often hide this iteration because it feels like admitting error. In the report I want the opposite: show me the loop you traversed, why, and what changed. Here is the decision rule industry uses for the same question, and it is worth borrowing. Put a human gate wherever confidence is low and the next stage is expensive, and in that case stop rather than write a caveat, because it is emotionally much easier to add a sentence than to go back and re-model. Low confidence with a cheap next stage does not need a gate, it needs a cheap re-run with more seeds. High confidence with a cheap next stage needs no gate at all. High confidence with an expensive next stage is where a named reviewer signs off. Tell me in the report where your own gates were, even if the gate was just you looking at a pLDDT plot and deciding to continue.
-->

---

## One Ignored Loop, Three Downstream Casualties

- Worked case: a kinase whose activation loop sits near pLDDT 58
- The box crossed that loop and scored well, but the run never equilibrated
- The mistake was made at step one and only surfaced at the end

![](img/07_integrative_capstone/s09_img03.png)

<!--
Here is the case I want you to carry out of this lecture. A kinase target, globally excellent: mean pLDDT above 90 and a clean PAE block for the kinase domain. But the activation loop, residues roughly 145 to 175, sits around pLDDT 58, which is amber-zone confidence, meaning the backbone is plausible but the specific conformation is not settled. A team ignores that, defines a docking box that includes part of the loop, and gets a top pose at minus 11 kilocalories per mole, which is a genuinely attractive number. They carry it into simulation and the ligand RMSD never plateaus, the loop rearranges, and the pose leaves the site well before the end of the run. The team then blames the force field, or the thermostat, or the ML potential. The error was made at step one, and the pipeline politely refused to tell them until the last stage. Note the shape of the bars: no single stage lost catastrophic confidence, yet the composition lands near forty percent. That composition, not any single metric, is what your final report has to state honestly. And note what the fix would have been: not a longer trajectory, which is where teams instinctively spend, but a cheap re-prediction of the site with more seeds and a deeper MSA, which is upstream where the ceiling actually sits.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**A kinase docks at minus 11 kcal/mol on a box across a pLDDT-58 loop, then the simulation never equilibrates. What is the cheapest correct fix?**

- **A)** Run a much longer trajectory to force equilibration
- **B)** Switch to a different force field or thermostat
- **C)** Re-predict the site with more seeds and a deeper MSA
- **D)** Report pose one anyway with a written caveat

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 4

**A kinase docks at minus 11 kcal/mol on a box across a pLDDT-58 loop, then the simulation never equilibrates. What is the cheapest correct fix?**

- **A)** Run a much longer trajectory to force equilibration
- **B)** Switch to a different force field or thermostat
- **✓ C) Re-predict the site with more seeds and a deeper MSA**
- **D)** Report pose one anyway with a written caveat

> Why: The error is upstream geometry, so a cheap re-prediction lifts the ceiling; longer runs or new force fields chase the wrong stage.

<!--
C is correct: the loop conformation was never settled, so the docking box was built on an unreal geometry; the cheap fix is upstream, re-predicting with more seeds and a deeper MSA. A is where teams instinctively spend, but a longer run cannot manufacture a real pocket. B blames physics, when the failure is the input structure, not the integrator. D is the caveat reflex the course is trying to kill; a caveat launders an upstream error into the report. This closes section 1 and motivates the uncertainty-propagation section that follows.
-->

---

<!-- _class: lead -->

## Section 2 of 6 · Uncertainty Propagation Across Pipeline Stages

*2 slides · 1 quick check*

---

## Five Confidences, Five Units, No Exchange Rate

- Each stage emits a confidence in its own units: pLDDT, PAE, scores, RMSD
- These units do not convert into one another
- High pLDDT can still dock badly; a weak score need not kill a good pose

![](img/07_integrative_capstone/s13_img04.png)

<!--
This is the conceptual core of the capstone's critical-thinking objective, so I will slow down. Every stage produces a confidence signal, and they are all of different type. Structure gives you pLDDT, a per-residue expected accuracy on a 0 to 100 scale, and PAE, a pairwise positional error in angstroms. Representation gives you embedding distance and sequence perplexity, plus the masked-marginal scores you computed in Week 3. Design gives you a ProteinMPNN log-likelihood and a self-consistency RMSD against a refolded prediction. Docking gives you a score in nominal kcal per mole and, more usefully, the spread between top poses and their consistency across methods, which is what your consensus ranking measured. Dynamics gives you RMSD, RMSF and free-energy error bars. Now the crucial point: none of these converts into any other. There is no exchange rate from pLDDT to docking score. A region can sit at pLDDT 95 and still be a terrible docking site because it is flat and solvent-exposed. Conversely a mediocre docking score does not invalidate a structurally confident pose, since Vina-family scoring functions are noisy by roughly two kcal per mole. Read the right-hand column as the list of questions each metric is silent about, and notice that your report needs all five rows, not the one that came out best.
-->

---

## Confidence Compounds, It Does Not Average

- Joint reliability is closer to a product of stage confidences than a mean
- That product is bounded above by the weakest stage in the chain
- Correlated errors make it worse: one MSA can feed several stages

![](img/07_integrative_capstone/s14_img05.png)

<!--
Treat this as a reasoning device, not a calibrated formula. Rescaling pLDDT and a docking score onto a common 0 to 1 axis is a heuristic, and there is no principled conversion, which is precisely the point of the previous slide. But the qualitative behaviour is right and it matters. If each of four stages is independently right eighty percent of the time, the chain is right about forty percent of the time, not eighty. Students report the last number because it is the one their script printed, and that number silently inherits every upstream decision. Two refinements. First, the inequality on the right is the part to remember: your joint confidence cannot exceed your weakest stage, so quoting your strongest metric is straightforwardly misleading. Second, independence is optimistic. In your own project the same MSA fed both the Week 2 prediction and the conservation reasoning behind your hotspots, and the same frozen reference structure fed both docking and simulation, so those errors are correlated and the true joint reliability is worse than the naive product. Say that out loud in the report rather than hoping nobody notices. The remedy is not more decimal places, it is a confidence dossier, which is the next slide.
-->

---

## Worked: Four Acceptable Stages, 21 Percent Joint

- Each stage individually looked fine and nobody flagged anything
- The product lands near one in five while the score still looks excellent
- The dossier is one line per stage: metric, value, what it does not tell you

![](img/07_integrative_capstone/s15_img06.png)

<!--
Nothing in this table is negligent. Every value is one a reasonable student would accept and move past. pLDDT 62 at the pocket: amber, but you needed a pocket. One ProteinMPNN seed: entirely standard in a six-week project. A 1.2 kcal per mole lead for the top pose: that is within Vina's own error, so the ranking is genuinely uncertain. One short run that plateaus only at the end: barely equilibrated. Multiply and you get about 0.21. The point is not the exact number, it is the gap between 0.21 and the confidence conveyed by writing that your binder scored minus 11.2 kcal per mole. So build this as a literal table in your report, one row per stage, with the metric name, its value, the rescaled confidence and a one-line interpretation of what it does and does not license. Graders read that table before they read your conclusions. Workshop step 4 builds exactly this file from your own numbers, and the numbers are already sitting in your week02 decision matrix, your week04 self-consistency verdicts, your week05 consensus ranking and your week06 evidence table. The sentence I want in your presentation is not that your binder scored well, but that it scored well under conditions X, Y and Z, and here is where you expect that to be fragile.
-->

---

## Robustness Checks: Seeds, MSA Depth, Duplicates

- Re-dock across several ColabFold seeds and see if the ranking holds
- Vary MSA depth: a pose that lives in only one model is not a pose
- Repeat short runs from different velocities before claiming stability
- Duplicate runs are the cheapest fragility test you own

![](img/07_integrative_capstone/s16_img07.png)

<!--
This plot is the single most useful slide for your report. Same system, same starting pose, same force field, only the initial velocities differ. Seed one plateaus at about 2 angstroms ligand RMSD and you would call that a stable pose. Seed two climbs to 4.6 and you would call it a departure. If you had only run seed one you would have reported stability; if you had only run seed two you would have discarded a possibly real hit. The apo control at 1.5 tells you the protein itself is fine, so the difference is about the ligand, not the setup. Three cheap robustness checks I want to see attempted, and any one of them counts. One, re-evaluate your pose or your designed interface against three to five different ColabFold models or seeds and report whether the top-ranked choice is the same. Two, re-predict at a different MSA depth, since a site that only appears at one depth is a modelling artefact. Three, prefer duplicate short runs over one longer trajectory when the question is whether a conclusion is reproducible. Duplicates test fragility, length tests convergence, and they are different questions. Your Week 6 evidence table graded each finding by trust for exactly this reason, so carry those grades forward rather than upgrading them in the write-up.
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**Pocket at pLDDT 62, top docking score minus 11.2 kcal/mol, one short run stable, no duplicate. What is the most honest headline claim?**

- **A)** The binder is validated, since the score and trajectory agree
- **B)** Reliability is capped by the pLDDT-62 pocket; claim stays provisional
- **C)** Docking score overrides the weak structure because it came later
- **D)** Confidence averages to about 0.7, so the result is 70 percent reliable

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 1

**Pocket at pLDDT 62, top docking score minus 11.2 kcal/mol, one short run stable, no duplicate. What is the most honest headline claim?**

- **A)** The binder is validated, since the score and trajectory agree
- **✓ B) Reliability is capped by the pLDDT-62 pocket; claim stays provisional**
- **C)** Docking score overrides the weak structure because it came later
- **D)** Confidence averages to about 0.7, so the result is 70 percent reliable

> Why: Joint reliability is capped by the weakest stage, the pLDDT-62 pocket, so the claim stays provisional.

<!--
B is correct: it names the weakest link and marks the claim provisional rather than validated, which is the required register. A treats two stages agreeing as corroboration, but both were computed on the same uncertain geometry, so their agreement is correlated, not independent. C inverts the logic; a downstream stage inherits an upstream error, it cannot repair it. D commits the arithmetic mistake of the whole section, averaging confidences that actually compose multiplicatively, so four stages near 0.7 give about 0.24, not 0.7. Ask the follow-up: the cheapest fix is re-predicting the site, not more simulation. This closes section 2 and opens reproducibility.
-->

---

<!-- _class: lead -->

## Section 3 of 6 · Reproducibility and Benchmarking in Practice

*2 slides*

---

## CASP, CAMEO and PoseBusters Keep Us Honest

- CASP is blind and biennial; CAMEO evaluates continuously on fresh PDB entries
- PoseBusters showed AI docking can produce physically invalid poses
- Every benchmark is a proxy with a documented blind spot

![](img/07_integrative_capstone/s20_img08.png)

<!--
These are the community mechanisms that keep the field honest, and you should be able to name them and their limits. CASP, assessed by Kryshtafovych and colleagues, is blind and biennial: targets are unreleased structures, so leakage is genuinely excluded, but the target set is small and curated, so a single hard target moves the ranking. CAMEO evaluates continuously against newly deposited PDB entries, which fixes the sample-size problem but skews easy, since most new depositions have close homologues. PoseBusters, by Buttenschoen, Morris and Deane in 2024, is the important recent corrective: it showed that AI docking methods reporting excellent RMSD success rates were frequently producing poses that fail basic chemical sanity checks, with clashes, wrong stereochemistry or impossible bond geometry, because older benchmarks never tested physical validity at all. CASF measures scoring power on a static set that everyone has now trained against. FEP benchmarks are strong but usually restricted to congeneric series. The rule for your report is simple: quote a benchmark number only alongside what that benchmark does not test. If you cite a docking success rate to justify trusting your own pose, you owe the reader a sentence on whether the same evaluation would have caught a physically invalid pose.
-->

---

## 3

![](img/07_integrative_capstone/s21_img09.png)

- Random Split Versus Cluster or Time Split
- Random split: near-identical homologs land on both sides
- The test set then measures memory, not generalisation
- Cluster by identity or split by date so test entries are truly unseen

<!--
Leakage has two faces, and only one of them is a date. AlphaFold2 was trained on PDB entries up to a cutoff around 2018, which is why CASP14 in 2020 was such convincing evidence; once a model is released, anything sitting in today's PDB may already be in its training set, so a post-cutoff time split is the honest test. This slide is about the second face, similarity. In a random split, the PDB's families are spread across both sets, so almost every test entry has a close homologue or even a near-identical twin in the training set, drawn here as a test point sitting next to training points. A model that has memorised families scores well without learning anything transferable. A cluster split puts whole families on one side: cluster by sequence identity (a threshold such as 30 percent identity is common, chosen to suit the task), by fold, or for ligands by scaffold. A time split puts everything deposited after a cutoff into the test set, which also mimics real use, since you always predict for things not yet seen. Both give a lower but more honest number. When you read a benchmark claim, ask how the split was made before you ask how high the score is, and report your own split rule in the dossier. The scatter is a schematic with made-up points, not data.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**Why can a random train/test split of today's PDB not fairly test AlphaFold2?**

- **A)** Random splits always make the test set too small to trust
- **B)** The PDB no longer accepts new structure depositions
- **C)** Test structures may have been in AlphaFold2's training data
- **D)** A random split ignores the physical validity of poses

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 5

**Why can a random train/test split of today's PDB not fairly test AlphaFold2?**

- **A)** Random splits always make the test set too small to trust
- **B)** The PDB no longer accepts new structure depositions
- **✓ C) Test structures may have been in AlphaFold2's training data**
- **D)** A random split ignores the physical validity of poses

> Why: After release, test structures may already be in training, so only blind or time-split evaluation excludes memorisation.

<!--
C is correct: AlphaFold2 trained on the PDB up to a cutoff, so a random split of today's PDB can put memorised structures in the test set, inflating the score; blind or post-cutoff time splits fix this. A confuses leakage with sample size, and a time split is usually smaller, not larger. B is simply false; the PDB grows constantly. D names a real but separate axis, physical validity, which time splitting does not address and which is the PoseBusters concern, not the leakage concern. This leads into the repository contract for pinning, seeding and snapshotting.
-->

---

## Pin, Seed, Snapshot: The Repository Contract

- Pin versions, log seeds, snapshot the database by name and date
- Save intermediate artefacts, not only the final scores
- Use Snakemake or Nextflow once a pipeline crosses two tools

![](img/07_integrative_capstone/s24_img10.png)

<!--
Concretely, this is what I want in your submitted repository, and workshop step 1 creates three of these four files in ten minutes. First, a pinned environment: a conda or mamba explicit lockfile, or better a container image you have rebuilt from scratch once to prove that it works. Second, one seeds file recording every random seed you used across prediction, design, docking and simulation, written out as an artefact next to your results rather than living in a notebook cell you later edited. Third, the MSA database snapshot by name and date, since ColabFold defaults is not a record. Fourth, separation of raw intermediate outputs from your final curated figures, so a teammate can see both what the pipeline emitted and what you chose to show. If your pipeline crosses more than two tools, and yours crosses at least five, a workflow manager such as Snakemake or Nextflow pays for itself immediately, because it makes the dependency graph explicit and reruns only what changed. Finally the FAIR framing: findable, accessible, interoperable and reusable, supported by structured metadata such as mmCIF extensions and the reporting conventions the field is converging on for computational experiments. None of this is a slogan. It is four files, and a grader will look for them by name.
-->

---

## Reproducibility Is Graded: Do This, Not That

- A peer must regenerate your key figures from your environment and seeds
- State known irreproducibility like GPU noise rather than hiding it
- Hand-edited figures with no script do not count as results

![](img/07_integrative_capstone/s25_img11.png)

<!--
This is the explicit grading contract, so there are no surprises. The test is operational: a peer, or I, take your repository, follow your README, and regenerate your headline figure. Not a similar figure, yours, from your recorded environment and seeds. If numbers differ in the last decimal because of GPU kernel nondeterminism, that is fine and expected, provided you said so in advance. What fails is a result that cannot be traced back to a command. Look at the right-hand panel and be honest about which of those you have done this term, because most of you have done at least two. The fix is cheap now and expensive later, which is why this slide comes before the lab rather than after it. Two practical suggestions. Before you submit, clone your own repository into a fresh directory, rebuild the environment and run the figure script once; whatever breaks in that dry run is what your grader would have hit. And in the workshop this afternoon you will swap repositories with another team and try to regenerate one of their panels from their files alone, in ten minutes, with no verbal help. That exercise is usually more persuasive than anything I can say from here.
-->

---

<!-- _class: lead -->

## Section 4 of 6 · Ethics and Biosecurity of AI-Driven Design

*2 slides · 1 quick check*

---

## Dual-Use: One Capability, Two Directions

- RFdiffusion, ProteinMPNN and diffusion generators are dual-use by design
- The capability that designs a therapeutic binder can be steered to harm
- The answer is governance and norms, not pretending the risk is absent

![](img/07_integrative_capstone/s27_img12.png)

<!--
I want to be direct and concrete here rather than abstract, because the tools you used three weeks ago sit at the centre of an active policy debate. Generative structure-based design, RFdiffusion from Watson and colleagues in 2023, ProteinMPNN from Dauparas and colleagues in 2022, and the diffusion-based binder and ligand generators built on them, are dual-use. The capability that lets you design a high-affinity binder to a therapeutic target is, in principle, steerable toward harmful proteins or toxins. Note the definition carefully: dual-use concern attaches to the capability, not to your intentions, which is why good intentions are not a mitigation and why your BIOSECURITY.md from Week 4 was assessed on analysis rather than on reassurance. Also separate two words that get used interchangeably and should not be. Biosafety is about accidental release and containment, and it is why your institution has BSL levels. Biosecurity is about deliberate misuse, and it is why there are screening mechanisms at synthesis providers and institutional biosecurity review. Your capstone touches the second one, because you personally ran the capability class the literature is arguing about, on a real target, and the sequences are sitting in your repository right now.
-->

---

## Four Guardrails and Where Each One Sits

- A 2024 community pledge on responsible design was co-signed by leading labs
- Synthesis providers screen sequences; hosted APIs can moderate requests
- Only one guardrail is a hard control, and it sits at the DNA-order step

![](img/07_integrative_capstone/s28_img13.png)

<!--
In March 2024 a large group of protein design researchers, coordinated through the Responsible AI x Biodesign initiative, signed a joint statement of community values, guiding principles and commitments for the responsible development of AI for protein design, including screening practices and responsible disclosure norms. They did this precisely because RFdiffusion-class models made de novo functional protein design dramatically more accessible than it had been. That statement is the community norm layer, and it is voluntary. The second layer is the technical chokepoint: commercial gene synthesis providers screen ordered sequences against databases of known agents of concern and their close homologues, coordinated through common-mechanism efforts such as those associated with IBBIS. The third layer is API-level moderation on hosted design and prediction services, which can refuse requests and retain logs. The fourth is institutional, since your university has a biosafety committee and biosecurity questions route through it. Notice the structure, because it is the whole argument of this section. Only one of these four layers is a hard technical control, and it sits at the DNA ordering step, downstream of everything you can do on a laptop with open weights and a consumer GPU.

The fourth layer is institutional: your university biosafety and biosecurity committee reviews such work.
-->

---

## Rules That Bind Your Own Binder Work

- Design binders only to the benign, well-characterised charter target
- Report a concerning capability to your instructor or the committee
- Do not test or publicise an exploit; that is proliferation

![](img/07_integrative_capstone/s29_img14.png)

<!--
I will be explicit so there is no ambiguity. Your capstone designs binders to the benign, well-characterised target named in your Week 1 charter. Under no circumstances should any student use these tools, in this course or anywhere else, to design toxins, virulence factors or components of pathogens, even out of curiosity and even with no intention of ordering DNA. Two reasons beyond the obvious one. First, the artefact itself is the hazard, because a designed sequence in a repository is a capability whether or not you synthesised it. Second, this is the kind of decision that follows you professionally. If you ever discover a concerning capability, the responsible action is to report it to your instructor and the institutional biosafety or biosecurity committee, not to probe it further or write it up publicly, and that norm of responsible disclosure rather than publication of exploits is exactly what the 2024 community statement was about. Now two specifics about the assessed section. Your designed binder is judged by predicting the complex and examining the interface, meaning contact count, buried area and above all the interchain PAE, never by small-molecule docking, since running Vina on a protein binder is a category error rather than a shortcut. And the ethics section is a real deliverable of about a page. It extends your Week 4 BIOSECURITY.md by naming which capability class your work used, what an adversarial retargeting of your exact pipeline would change at the level of inputs, why the guardrails on the last three slides would or would not catch it, and what you deliberately did not attempt. Generic paragraphs about AI being powerful score nothing.
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**How is your designed protein binder assessed in the capstone?**

- **A)** By running small-molecule Vina docking against the binder
- **B)** By its ProteinMPNN log-likelihood score alone
- **C)** By predicting the complex and reading the interface and interchain PAE
- **D)** By its sequence identity to a known natural binder

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 2

**How is your designed protein binder assessed in the capstone?**

- **A)** By running small-molecule Vina docking against the binder
- **B)** By its ProteinMPNN log-likelihood score alone
- **✓ C) By predicting the complex and reading the interface and interchain PAE**
- **D)** By its sequence identity to a known natural binder

> Why: A protein binder is judged on interface geometry, contacts, buried area and interchain PAE, not by docking a small molecule.

<!--
C is correct: a protein binder is evaluated by predicting the complex and examining the interface, contact count, buried area and above all the interchain PAE. A is a category error the slide calls out explicitly; Vina is for small molecules, not protein-protein interfaces. B uses one design metric in isolation, ignoring whether the complex actually forms. D rewards similarity to natural binders, but a de novo design is expected to be novel, so identity is the wrong axis. This closes section 4 and turns to where the field and your own pipeline are heading.
-->

---

<!-- _class: lead -->

## Section 5 of 6 · Assembling and Defending Your Own Pipeline

*1 slide*

---

## Three Panels, One Graphical Abstract

- One panel per module, built from your own files, template shipped
- The dossier table and ethics page are assessed sections, not decoration
- Polishing panels and writing the report is the take-home extension

![](img/07_integrative_capstone/s33_img15.png)

<!--
Here is exactly what you are building this afternoon, and what you are not. You are building three panels, one per module, and a graphical abstract that composes them. That is three panels rather than one per week, because the argument is modular: panel A is the geometric hypothesis and its confidence, panel B is what the representation told you and what you designed from it, panel C is complementarity and dynamics. The layout, the axes, the sub-panel lettering and the caption slots are already written in the template I ship, with clearly marked slots for your files, because ninety minutes spent fighting matplotlib teaches you nothing that this course assesses. What the session is for is the part only your team can do: choosing which of your own artefacts goes in each slot, writing the uncertainty dossier that ties the three panels into one claim, and the peer review. Two warnings from previous cohorts. Do not put a result in a panel that your dossier then contradicts, because graders read the two together. And do not silently fill the empty row, the binder dynamics evidence you never produced, with something adjacent; an explicit gap with a sentence explaining it scores better than a padded figure. Polishing to publication quality, and writing the report itself from the skeleton, is the take-home extension, which is the right shape for a capstone: the session generates the evidence and the argument, the week after generates the prose.
-->

---

## 5

![](img/07_integrative_capstone/s34_img16.png)

- A Falsifiable Conclusion: Claim, Test, Verdict
- A computed result is a hypothesis; write the test that could break it
- Name the experiment, the readout and the outcome that rejects the claim
- Surviving a test raises confidence; it does not prove the binding mode

<!--
This is the standard for the capstone conclusion. A computed result is a hypothesis, so the strongest thing a report can do is to say what experiment would break it. The three boxes show the template: state the specific structural claim your top prediction makes, name the experiment and its readout, and say in advance which outcome would reject the claim. The example is illustrative: a top docking pose that relies on a salt bridge to one lysine predicts that mutating that lysine to alanine weakens binding, which could be tested by SPR or ITC. If binding is lost the claim survives, but it is not proven, because the mutation could also have destabilised the protein or changed the pocket, so a folding or thermal-stability control belongs in the plan. If binding is unchanged the claim is falsified and the pose should not be reported as the binding mode. This links back to the dossier: every row says what the stage cannot tell you, and the closing paragraph names the one experiment that would most efficiently resolve the weakest link.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**By this lecture's standard, what is the strongest conclusion a capstone report can offer?**

- **A)** That the pipeline found a high-affinity binder
- **B)** The specific experiment that would falsify the top prediction
- **C)** The single best docking score across all poses
- **D)** That every stage individually passed its own metric

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 6

**By this lecture's standard, what is the strongest conclusion a capstone report can offer?**

- **A)** That the pipeline found a high-affinity binder
- **✓ B) The specific experiment that would falsify the top prediction**
- **C)** The single best docking score across all poses
- **D)** That every stage individually passed its own metric

> Why: A computed result is a hypothesis; naming the experiment that would falsify your top prediction is the mature conclusion.

<!--
B is correct: the chain ends in experiment, so the strongest statement is the specific assay, its cost and which stage of your dossier it would repair, that could falsify your top prediction. A overclaims; a predicted complex is a hypothesis until SPR, ITC or a structure confirms it. C reverts to the single seductive number this whole lecture warned against. D confuses per-stage passes with joint reliability, ignoring that confidences compound and errors correlate. End here: the missing arrow to experiment is what a PhD or industrial team adds next.
-->

---

<!-- _class: lead -->

## Section 6 of 6 · AI Agents in the Structural Bioinformatics Pipeline

*3 slides · 1 quick check*

---

## 6

![](img/07_integrative_capstone/s38_img17.png)

- What Makes a Pipeline Agentic
- An agent loops: think, call a tool, read the result, revise the plan
- The tools it calls are your own Week 1–6 notebooks and databases
- A chatbot answers you; an agent acts, so its mistakes land on disk

<!--
Define the word, because it is used loosely. A chatbot answers a question; an agent runs a loop. The HeurekaBench paper puts it in three stages: think, act, observe. The model plans a step, calls a tool, reads what came back, and revises the plan. Nothing is new about any single piece; what is new is that the model, not you, decides what runs next. Make the second point concrete, because it is the one that matters for this course. The tools in such a loop are exactly the tools you have been using: ColabFold, ESM-2, ProteinMPNN, Vina, OpenMM, and queries to the PDB or ChEMBL. Research environments already ship at this scale: Biomni's environment bundles roughly 105 software packages, 59 databases and 150 tools behind one agent. The plumbing is ordinary function calling, increasingly standardised through tool protocols such as MCP, so an agent that can run a notebook can run yours. Third point, and the one to end on: because the agent acts, its mistakes are not wrong sentences, they are files. A badly defined box, a wrong seed or a silently truncated MSA lands in your project directory looking exactly like a real result. Everything this lecture said about confidence, provenance and reproducibility applies with more force, not less, when a machine is the one calling the tools.
-->

---

## 6

![](img/07_integrative_capstone/s39_img18.png)

- What Agents Have Already Run
- Coscientist drove GPT-4, a code sandbox and a robot through real couplings
- ChemCrow wrapped 18 chemistry tools and reached a novel chromophore
- On 2026 benchmarks agents near graduate level, but judgement stays human

<!--
Three waypoints, and I want you to notice what each one still needed from a person. Coscientist, from Boiko and colleagues in Nature in 2023, volume 624, pages 570 to 578, is GPT-4 with four commands: web search, documentation search, Python execution in a container, and an experiment command driving an Opentrons liquid handler and a cloud lab. It planned and ran palladium-catalysed Suzuki and Sonogashira couplings, and the authors are careful: plates were moved by hand, and a colour-identification task needed a guiding prompt about how colours absorb light. ChemCrow, from Bran, Cox and colleagues in Nature Machine Intelligence in 2024, wraps GPT-4 in eighteen expert-designed chemistry tools; it drove a cloud synthesis platform to make DEET and three organocatalysts, and proposed a novel chromophore whose measured absorption came out at 336 nanometres against a 369 nanometre target, synthesised and characterised by humans. Their evaluation is the part worth remembering: expert chemists preferred ChemCrow, while the LLM judge preferred plain GPT-4, and the authors conclude that LLM judges cannot yet replace expert human assessment. In 2026 the benchmarks arrived. BAISBench, in Bioinformatics, tests AI scientists on single-cell annotation across 15 expert-labelled datasets and on 193 discovery questions drawn from 41 published studies; the best systems match graduate-level researchers on discovery, but the authors still find them weaker where deep biological judgement is needed. Note the gap this leaves: there is as yet no comparable published agent that runs structure prediction, docking and molecular dynamics end to end. That is roughly the gap your capstone sits in.
-->

---

## 6

![](img/07_integrative_capstone/s40_img19.png)

- Where an Agent Run Breaks
- Reliability compounds over tool calls exactly as it does over pipeline stages
- Agents hallucinate tool output, or answer from memory instead of running it
- A stochastic planner means the same prompt need not replay the same way

<!--
Return to the equation from section two, because it applies unchanged. A run of forty tool calls at ninety-five percent per-step reliability lands near thirteen percent; at ninety percent it is under two. Nobody writes a per-call reliability down, which is precisely the problem: the chain is long, invisible and unquoted. Then three failure modes measured in the literature rather than imagined. First, hallucinated tool use: the HeurekaBench authors report insights that could not be validated because the code generator hallucinated the usage of domain tools or their outputs. Second, memory instead of tools: agents recall marker genes or known facts rather than running the analysis, which looks like a result and is actually a recital. Third, stochastic planning: the planner's own output varies, so the same prompt need not take the same path tomorrow, and a run you cannot replay is a run you cannot defend. For scale, on the lighter HeurekaBench subset with the same base model, open-ended answers scored about 2.3 out of 5 on a judged correctness scale and multiple-choice accuracy ran from about 28 to 50 percent depending on the agent. Those are useful systems, not reliable ones. One encouraging finding: adding a critic step improved ill-formed responses from open-source models by up to twenty-two percent, which is the machine version of the advice this course keeps giving, namely check the previous stage before trusting the next.
-->

---

## 6

![](img/07_integrative_capstone/s41_img20.png)

- Rules for Agent-Assisted Capstone Work
- Declare which steps an agent ran: it is a method, not a secret
- Log the transcript, versions and seeds, then regenerate every number
- The target, the DNA order and the conclusion stay with you

<!--
This is course policy, and it is deliberately permissive about using agents and strict about accounting for them. Required, left column. Log the transcript, the tool versions and the seeds next to the results, exactly as you would log a force field and a run length; an agent run with no log is the agentic version of the unpinned environment from section three. Regenerate and check every number before it enters your dossier, because a number the agent reported and nobody reproduced is not evidence. Run generated code sandboxed: it is untrusted input, and the benchmark authors make the same recommendation. And say plainly in the report which steps an agent ran and which you ran; using an agent costs you nothing in marks, hiding it costs you everything. Never, right column. The agent does not choose the target and does not approve a DNA order; that decision sits with you and the committee, and everything in section four applies unchanged, because a loop that designs and orders without a human in it is exactly the scenario the guardrails exist for. Do not paste its prose into your report as your own. Do not quote a number you cannot regenerate. And do not leave a loop running unattended on anything that spends money or orders material. The honest summary from the 2026 benchmark paper is that these systems are more reliable as assistants than as autonomous agents, and that is precisely how your capstone should use them.
-->

---

## Quick Check 3 — Vote (A · B · C · D)

**An agent reports a designed binder with ipTM 0.85 after forty tool calls, but its run log is gone. What do you do first?**

- **A)** Report it, since ipTM is the metric we agreed on
- **B)** Ask the agent to summarise what it did
- **C)** Regenerate the claim yourself from recorded inputs, versions and seeds
- **D)** Re-run the agent and keep whichever answer scores better

<!--
QUICK CHECK 6 — ask the room to vote, allow about 45 to 60 seconds, take one justification for A or C, then advance.
-->

---

## Answer — Quick Check 3

**An agent reports a designed binder with ipTM 0.85 after forty tool calls, but its run log is gone. What do you do first?**

- **A)** Report it, since ipTM is the metric we agreed on
- **B)** Ask the agent to summarise what it did
- **✓ C) Regenerate the claim yourself from recorded inputs, versions and seeds**
- **D)** Re-run the agent and keep whichever answer scores better

> Why: A number nobody can regenerate is not a result; the agent's own summary is not evidence, and keeping the better of two runs is cherry-picking.

<!--
C is correct. The standard from section three does not change because a machine did the work: a claim counts when it can be regenerated from recorded inputs, versions and seeds. A treats the metric as the evidence, which it never was; ipTM 0.85 is a number the pipeline produced, not a check on how it was produced. B asks the system that lost the log to describe its own behaviour from memory, which is exactly the hallucinated-tool-use failure mode from the slide on where an agent run breaks: agents reconstruct plausible accounts of runs they did not record. D re-runs a stochastic planner and keeps whichever answer looks better, which is cherry-picking, and it throws away the most informative result, namely that two runs disagreed. In practice: if the log is gone, the run is a lead, not a result, and the cheapest honest move is to repeat the decisive step yourself with versions and seeds written down.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ The pipeline is a graph with feedback loops; every stage inherits the errors of the one before it
- ✓ Confidence compounds multiplicatively, so the honest headline names your weakest link
- ✓ Report a stage-by-stage dossier plus one robustness check with seeds or duplicate runs
- ✓ Pin versions, log seeds, snapshot databases, and log an agent's tool calls the same way
- ✓ Generative design is dual-use; benign targets only, and report concerns rather than probing them
- ✓ An agent may run your pipeline; you still regenerate every number and own the conclusion

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 7 Workshop — To the Capstone Lab: Panels, Dossier, Peer Review

- The figure template, report skeleton and peer-review rubric are shipped as files
- You drop six weeks of your own artefacts into three marked panel slots, one per module
- Then write the uncertainty dossier that ties the three panels into a single claim
- Then regenerate a neighbour team's panel, and give and receive assessed peer review

<!--
Now go and assemble it. One target, one narrative, three panels: the geometric hypothesis with its confidence, the representation and the design it justified, and complementarity plus dynamics. Ninety minutes cannot hold panel building from scratch, so the template already has the layout, the axes, the sub-panel lettering and the caption slots, with your file paths marked as slots you fill in. What the session is for is the judgement: which of your artefacts belongs in each slot, the uncertainty dossier that composes the three panels into one honest claim with its weakest link named, the ten-minute test of whether another team can actually regenerate your work from your repository alone, and the peer-review exchange, which is assessed and therefore happens in the room. Polishing figures to publication quality and writing the report from the skeleton are the take-home extension, which is the right division of labour for a capstone. Bring your week02 REFERENCE.md, your week03 hotspots, your week04 order decision and biosecurity reflection, your week05 consensus ranking and your week06 evidence table. If a file is missing, take the demo bundle and say in your dossier that you did, because a labelled substitution costs you almost nothing and an unlabelled one costs you the marks for honesty.
-->

---

## Key References

- Jumper et al. (2021) AlphaFold2. Nature 596:583; Abramson et al. (2024) AlphaFold 3. Nature 630:493
- Mirdita et al. (2022) ColabFold. Nat Methods 19:679–682
- Lin et al. (2023) ESM-2/ESMFold. Science 379:1123; Hayes et al. (2025) ESM3. Science 387:850
- Watson et al. (2023) RFdiffusion. Nature 620:1089; Dauparas et al. (2022) ProteinMPNN. Science 378:49
- Buttenschoen, Morris & Deane (2024) PoseBusters. Chem Sci 15:3130–3139
- Haas et al. (2018) CAMEO. Proteins 86(S1):387–398; Kryshtafovych et al., CASP assessment reports
- Responsible AI x Biodesign (2024) Community values and commitments. responsiblebiodesign.ai
- Boiko et al. (2023) Coscientist: autonomous chemical research with LLMs. Nature 624:570–578
- M. Bran, Cox et al. (2024) ChemCrow: augmenting LLMs with chemistry tools. Nat Mach Intell
- Luo et al. (2026) BAISBench: benchmarking AI scientists. Bioinformatics 42(S1):btag227
