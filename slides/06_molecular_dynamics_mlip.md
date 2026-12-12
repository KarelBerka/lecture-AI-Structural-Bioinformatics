---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 06 · Molecular Dynamics and Machine-Learned Potentials

## Module 3: Docking & Simulation

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**Five AlphaFold seeds, or twenty ranked docking poses of one ligand: does either set form a thermodynamic ensemble?**

- **A)** Yes, the model scores act as Boltzmann weights over the structures
- **B)** No, nothing assigns them Boltzmann weights at a defined temperature
- **C)** Yes, provided the structures are diverse enough to cover the pocket
- **D)** No, because a true ensemble needs at least a thousand structures

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Opener

**Five AlphaFold seeds, or twenty ranked docking poses of one ligand: does either set form a thermodynamic ensemble?**

- **A)** Yes, the model scores act as Boltzmann weights over the structures
- **✓ B) No, nothing assigns them Boltzmann weights at a defined temperature**
- **C)** Yes, provided the structures are diverse enough to cover the pocket
- **D)** No, because a true ensemble needs at least a thousand structures

> Why: They are algorithmic variants; only a physically propagated trajectory at a set temperature gives Boltzmann weights.

<!--
B is correct: a thermodynamic ensemble is a set of configurations each weighted by exp(-U/kT) at a defined temperature, and neither seeds nor docking poses carry such weights. A catches the belief that a confidence or docking score is a free energy; it is a ranking heuristic, not a Boltzmann weight. C confuses structural diversity with correct weighting: diverse but unweighted structures still give wrong averages. D makes size the criterion, but a thousand unweighted structures are no better than twenty. Bridge: we start by looking at what Weeks 1 to 5 actually handed us, one snapshot per system.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Explain why a docked or predicted structure is a hypothesis and what an ensemble adds
2. Write the classical potential energy function and say what an ML potential replaces
3. Explain equivariant ML potentials and set up a hybrid ML/MM run on a solvated complex
4. Separate the sampling problem from the accuracy problem and match each to its tool
5. Read a metadynamics free-energy surface and say what a badly chosen CV hides
6. Compute an end-point GBSA score and state its caveats before the number is quoted

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **From Static Structures to Ensembles** — *7 slides · 2 quick checks*
2. **The Potential Energy Function and Its Limits** — *5 slides · 2 quick checks*
3. **Machine-Learned Interatomic Potentials** — *5 slides · 2 quick checks*
4. **The Sampling Problem and Enhanced Sampling** — *10 slides · 2 quick checks*
5. **Binding Free Energy, Uncertainty and Trust** — *5 slides · 2 quick checks*

<!--
The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 5 · From Static Structures to Ensembles

*7 slides · 2 quick checks*

---

## Weeks 1 to 5 Handed You One Snapshot Per System

- Folds, docked poses and designed binders from Weeks 1-5 are single snapshots
- At 300 K real biomolecules breathe and flex; they are not frozen models
- Function lives in fluctuations, induced fit and kinetics that a snapshot hides

![](img/06_molecular_dynamics_mlip/s07_img01.png)

<!--
Start by taking stock. Weeks 1 and 2 predicted folds, Week 3 gave embeddings, Week 4 designed a binder, Week 5 docked and rescored a library. Every one of those outputs is a single best coordinate set: a static snapshot, not a thermodynamic ensemble. That is fine as a hypothesis and useless as a measurement, because the object it describes does not exist. At 300 K your complex is a breathing, floppy thing; side chains rotate on picoseconds, loops rearrange on nanoseconds, water exchanges constantly. Biological function depends on exactly those things a snapshot cannot show you: conformational fluctuations, induced fit as the pocket closes around the ligand, and binding and unbinding kinetics. Make the concrete point with the class: if a docked hydrogen bond is present in one geometry, is it present 95 percent of the time or 5 percent? Docking cannot tell you. MD can. Today's whole purpose is to convert one geometry into a distribution over geometries, then to ask how much we trust the energy model that generated it, and finally to ask whether we ever visited the states that matter at all.

Say it concretely about last week: your Week 5 top-ranked complex is a starting hypothesis, not a measurement.
-->

---

## The Boltzmann Ensemble Is the Object We Actually Want

![](img/06_molecular_dynamics_mlip/s08_img02.webp)

<!--
Define the target precisely before we build machinery for it. Each configuration r carries a probability proportional to exp(-U(r)/kT). At 300 K, kT is about 0.6 kcal/mol, which is a number worth memorising: it means a state 1.4 kcal/mol uphill is populated about 10 percent of the time, and it also means that a force field error of 1 kcal/mol can shift a population by an order of magnitude. That is why the second half of today's lecture, on how good the energy function is, matters as much as the first half on how we integrate it. The word ensemble is overloaded in this course, so kill the confusion now: five AlphaFold seeds or twenty docking poses are not a thermodynamic ensemble, because nothing assigns them Boltzmann weights. Only a physically propagated trajectory at a defined temperature does that, and only if it is long enough for the populations to converge, which is a caveat we come back to at the end of the section.

Summary bullets (moved off-slide): Each configuration has a Boltzmann probability set by its energy at 300 K
Observables are ensemble averages; MD samples them via a time-ordered trajectory
kT at 300 K is only 0.6 kcal/mol, so small energy errors move populations a lot
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**A state lies 1.4 kcal/mol above the bound pose at 300 K (kT is about 0.6 kcal/mol). Roughly how often is it populated?**

- **A)** Essentially never, well under 0.1 percent of the time
- **B)** About 1 percent of the time
- **C)** About 10 percent of the time
- **D)** About 40 percent of the time

<!--
QUICK CHECK 1 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 1

**A state lies 1.4 kcal/mol above the bound pose at 300 K (kT is about 0.6 kcal/mol). Roughly how often is it populated?**

- **A)** Essentially never, well under 0.1 percent of the time
- **B)** About 1 percent of the time
- **✓ C) About 10 percent of the time**
- **D)** About 40 percent of the time

> Why: exp(-1.4/0.6) is about 0.1, so the state is visited roughly 10 percent of the time; small energies matter.

<!--
C is correct: the Boltzmann factor exp(-1.4/0.6) = exp(-2.3) is about 0.1, so the uphill state holds roughly 10 percent of the population. A reflects the intuition that any uphill state is negligible, which is only true for many kT. B comes from treating 1.4 kcal/mol as if it were twice as large, about 4.6 kT. D would need a gap well below kT. The lesson is that energy differences of order 1 kcal/mol shift populations substantially, so force field errors of that size matter. Bridge: now we look at how MD actually generates these populations, via Newton's equations.
-->

---

## MD Is Newton's Second Law Solved Numerically

- Forces are the negative gradient of the potential energy U, so U must be smooth
- Velocity Verlet: one force evaluation per step, time-reversible and symplectic
- Time-ordered output gives kinetics too; the force field is the microscope lens

![](img/06_molecular_dynamics_mlip/s11_img03.png)

<!--
There is only one equation in classical MD and this is it. Given all positions, evaluate U, differentiate it to get forces, use those forces to move atoms a tiny step, repeat. The integrator that does the moving is deliberately crude: Taylor-expand the position to second order and you get the Verlet update, with velocity Verlet completing the velocity from the average of old and new forces. Two properties matter. It is time-reversible and symplectic, so the total energy oscillates within bounds rather than drifting systematically over a long run, and it needs only one force evaluation per step. Students trained in numerical methods ask why not Runge-Kutta fourth order: because RK4 costs four force evaluations per step, the force evaluation is essentially the entire cost, and RK4 is not symplectic. Two things follow that students should hold onto. First, U must be differentiable everywhere: this is why a docking score cannot be used as an MD potential, and later it is why ML potentials must predict energy and take forces as its analytic gradient rather than predicting forces directly. Second, the only physics in the entire method is inside U. The integrator is bookkeeping; the force field is the model. Call MD a computational microscope and press the analogy: the resolution of the image is set by the quality of the lens, and today's lens is either a hand-fitted analytic function or a neural network.
-->

---

## 1

![](img/06_molecular_dynamics_mlip/s12_img04.png)

- Velocity Verlet: Half-Kick, Drift, Half-Kick
- Each step is four moves: half-kick, drift, recompute forces, half-kick
- One force evaluation per step, and the update is time-reversible
- Δt must resolve the fastest vibration kept: about 1 fs, or 2 fs with constraints

<!--
Velocity Verlet in four moves. Given positions x, velocities v and forces F at time t: (1) half-kick, v goes to v + (dt/2) F/m; (2) drift, x goes to x + dt v using the half-step velocity; (3) recompute the forces at the new positions, F = -grad U(x); (4) second half-kick with the new forces. Each step needs exactly one force evaluation, which is the expensive part. The scheme is time-reversible and symplectic, so energy does not drift systematically over long runs, only fluctuates around a conserved value. This is why it is used instead of a naive Euler update. The timestep must resolve the fastest motion kept in the model: an unconstrained X-H stretch has a period near 10 fs, so about 1 fs; constraining those bonds (and using hydrogen mass repartitioning, as in the shipped notebook) permits 2 to 4 fs. Schematic.
-->

---

## Thermostat, Barostat and Choosing NVT or NPT

- Langevin adds friction plus random kicks; 1/ps friction is the workhorse choice
- A Monte Carlo barostat proposes volume moves and accepts them by Metropolis
- Stage it: minimise, heat under NVT, relax density under NPT, then produce

![](img/06_molecular_dynamics_mlip/s13_img05.png)

<!--
Thermostats exist because a real biomolecule is not isolated: it exchanges energy with a solvent bath, and we must also remove the heat that integration error and initial strain inject. Langevin dynamics does this per atom, adding friction proportional to velocity plus a random force whose magnitude is tied to friction and temperature by the fluctuation-dissipation theorem, which guarantees the correct canonical distribution. Friction of one per picosecond is standard: low enough to leave dynamics reasonably realistic, high enough to control temperature. The alternatives are worth naming once and no more: Andersen randomises velocities from a Maxwell distribution, Nose-Hoover uses a deterministic extended variable, and for pressure Parrinello-Rahman couples the box dynamically instead of OpenMM's Metropolis volume moves. Ensembles are simply a statement about what you clamp. NVE conserves energy and is a diagnostic, not a production ensemble: visible drift there means your timestep or constraints are wrong. NVT clamps temperature and is what you use while heating and for fixed-volume equilibration. NPT clamps temperature and pressure so the solvent reaches its correct density, which matches a lab experiment at 300 K and 1 bar, and it is the ensemble for every production run in this course. Walk the code line by line, because this exact block produced the trajectories you will analyse this afternoon, including constraints=HBonds with hydrogenMass=3*amu, the recipe that buys a 4 fs timestep. Give them the staged recipe explicitly, since skipping stages is the commonest failure: rushing straight to production ejects ligands from pockets.

Friction much higher than one per picosecond over-damps the real dynamics, so do not crank it up to control temperature.
-->

---

## 1

![](img/06_molecular_dynamics_mlip/s14_img06.png)

- Periodic Boundary Conditions: A Box With No Walls
- Simulate a small box and tile it in all directions: no surface, no vacuum edge
- A particle leaving one face re-enters through the opposite face
- Each atom feels the nearest image, so the cutoff stays below half the box edge

<!--
Periodic boundary conditions. A real protein in solution has no surface in practice, but a simulated droplet in vacuum would. Instead, the simulation cell (protein, water, ions) is replicated in all directions: 9 copies in this 2D picture, 26 neighbours in 3D. When an atom leaves through one face, its periodic image enters through the opposite face, so the number of atoms is constant. Each atom interacts only with the nearest image of every other atom (minimum image convention), which requires the non-bonded cutoff to be less than half the shortest box edge. Long-range electrostatics are handled by PME because truncating Coulomb is not safe. Practical rule: leave at least about 1 nm of water between the protein and the box face so the protein does not interact with its own image. The dashed circle shows one atom's cutoff sphere reaching into the neighbouring cell. Schematic.
-->

---

## What a Trajectory Looks Like: Drift, Then Plateau

- Plot RMSD to the starting pose against time before anything else
- Early rise is relaxation out of a docked or predicted pose, not signal
- A plateau means local equilibrium: discard the approach, average the rest
- A staircase or runaway climb means the pose or the parameters are wrong

![](img/06_molecular_dynamics_mlip/s15_img07.png)

<!--
This is the first plot you will make in the workshop and the first plot you should make for the rest of your career. RMSD of the ligand heavy atoms after aligning on the protein, and of the protein backbone, against time. Three readings. A rise over the first hundreds of picoseconds is normal: the docked pose was optimised in a rigid protein with no explicit water, so it must relax. A flat plateau afterwards, here around 1.9 Angstrom for the ligand and 1.2 for the backbone, means the system has found a local basin and is fluctuating in it: that is the part you average over, and it is why the shipped trajectories come with their equilibration already discarded. A trace that climbs and never settles, or that jumps in steps, is telling you something real and usually unwelcome: the ligand is leaving the pocket, the pose was wrong, or the ligand parameters are bad. Note the honest limitation, which returns in section four: a plateau proves local equilibration, never global convergence. Two independent replicas plateauing at the same value is far stronger evidence than one long run, and cheap to do. In the workshop you will make exactly this plot for both potentials and compare the plateaus before you compare anything else.
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**Ligand RMSD rises over the first 1.5 ns, then plateaus near 1.9 Angstrom for 8 ns. Which conclusion is defensible?**

- **A)** The pose is locally equilibrated; average over the plateau only
- **B)** The pose has converged to the global free-energy minimum
- **C)** The early rise shows the docked pose was wrong and must be redone
- **D)** The ligand is slowly leaving the pocket, so the run is unusable

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 2

**Ligand RMSD rises over the first 1.5 ns, then plateaus near 1.9 Angstrom for 8 ns. Which conclusion is defensible?**

- **✓ A) The pose is locally equilibrated; average over the plateau only**
- **B)** The pose has converged to the global free-energy minimum
- **C)** The early rise shows the docked pose was wrong and must be redone
- **D)** The ligand is slowly leaving the pocket, so the run is unusable

> Why: A plateau shows local equilibration in one basin; discard the approach and average the rest, but claim no global convergence.

<!--
A is correct: a flat plateau after relaxation means the system found a local basin and fluctuates in it, so we discard the approach and average over the plateau. B over-claims: a plateau proves local equilibration, never global convergence, and two independent replicas would be far stronger evidence. C misreads the early rise, which is normal relaxation of a pose optimised in a rigid protein without explicit water. D describes a runaway climb or staircase, which is not what a flat plateau shows. Bridge: the trajectory is only as good as the energy function, so section two opens up the force field.
-->

---

<!-- _class: lead -->

## Section 2 of 5 · The Potential Energy Function and Its Limits

*5 slides · 2 quick checks*

---

## A Force Field Is a Functional Form Plus Parameters

![](img/06_molecular_dynamics_mlip/s19_img08.webp)

<!--
Insist on the two-part decomposition, because students conflate the parts and then cannot reason about failures. Part one is the functional form: harmonic bonds, cosine torsions, Lennard-Jones, Coulomb. Part two is the parameter set: the actual numbers k, r0, theta0, sigma, epsilon and q for every atom type. When someone says ff14SB, from Maier and co-workers in 2015, they mean a parameter set for a mostly standard functional form. Frame the parameters as the model's trained weights, fitted decades ago to quantum chemistry calculations and experimental condensed-phase data, and refit repeatedly since. That framing pays off in the ML section: an ML potential replaces part one as well as part two. Two hard consequences of having no electrons. You cannot break or form a bond, because the bond list is written once at setup and never changes; and you cannot polarise, because charges are constants. Also stress differentiability, which is why our Week 5 docking scores could never be used to run dynamics.

Atom types are assigned by chemical context, so the same element gets different types: a backbone amide nitrogen and a side-chain amine nitrogen carry different parameters.

Summary bullets (moved off-slide): A force field is two choices: an equation's shape, and the numbers filling it
Parameters are trained weights fit to QM and experiment, carried by atom types
No electrons anywhere, so no bond breaking and no electronic structure
-->

---

## The AMBER-Style Energy Expression, Term by Term

- Bonded: bonds, angles, torsions, plus impropers to keep planar groups flat
- Non-bonded: Lennard-Jones repulsion and dispersion, Coulomb on fixed charges
- Torsions carry rotamer preferences; every symbol is an inherited fitted number

![](img/06_molecular_dynamics_mlip/s20_img09.png)

<!--
Write this on the board as you talk; do not just show it. Bonds and angles are harmonic springs around equilibrium values, which is an excellent approximation near the minimum and a bad one far from it: a harmonic bond can never break, it just gets ever more expensive. Torsions use periodic cosines because rotation about a single bond is genuinely periodic, and this is the term that encodes rotamer preferences for protein side chains and for the rotatable bonds of your ligand. Improper dihedrals, which I have folded into the torsion sum, exist to keep aromatic rings and amide groups planar. Then the two pair terms: Lennard-Jones with its r to the minus twelve repulsive wall and r to the minus six dispersive attraction, and Coulomb between fixed partial charges. Point out what is missing: there is no term for polarisation, none for charge transfer, and the pair sums are strictly pairwise additive, so three-body effects are absorbed into effective parameters rather than modelled. Those omissions are the entire agenda of the second half of the lecture.
-->

---

## Quick Check 3 — Vote (A · B · C · D)

**Why can a standard AMBER-style force field not simulate a covalent inhibitor forming its bond to a cysteine?**

- **A)** Its torsion terms are too shallow to hold a new covalent bond
- **B)** Its Lennard-Jones wall stops the atoms approaching closely enough
- **C)** Its timestep would have to drop below 0.1 fs for bond formation
- **D)** Its bond list is fixed at setup and harmonic bonds can never break

<!--
QUICK CHECK 3 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 3

**Why can a standard AMBER-style force field not simulate a covalent inhibitor forming its bond to a cysteine?**

- **A)** Its torsion terms are too shallow to hold a new covalent bond
- **B)** Its Lennard-Jones wall stops the atoms approaching closely enough
- **C)** Its timestep would have to drop below 0.1 fs for bond formation
- **✓ D) Its bond list is fixed at setup and harmonic bonds can never break**

> Why: Bonds are written once at setup as harmonic springs, and with no electrons bonds can neither form nor break.

<!--
D is correct: the bond list is written once at setup and never changes, and a harmonic bond just gets ever more expensive when stretched instead of breaking; with no electrons there is no way to describe bond making. A confuses torsions, which set rotamer preferences, with the bond term. B misattributes the problem to Lennard-Jones: the r^-12 wall controls packing, but even removing it would not create a bond. C treats a functional-form limitation as a numerical one; no timestep fixes a missing physical term. Bridge: next we attach magnitudes to each term to see which ones decide conformations.
-->

---

## Six Terms, Six Shapes: What Each Curve Buys You

- Steep bond and angle wells hold covalent geometry, not conformation
- Shallow torsion barriers of a few kcal/mol decide which conformers are populated
- LJ sets pocket packing; 1/r Coulomb is long-ranged, so never just truncate it

![](img/06_molecular_dynamics_mlip/s23_img10.png)

<!--
Walk the six panels and attach a magnitude to each, because relative magnitudes drive intuition. Bond stretch: force constants of hundreds of kcal per mol per square angstrom, so a fraction of an angstrom costs many kT and bonds essentially never move. Angle bend: tens of kcal per mol per square radian, stiff but softer. Torsions: barriers of roughly one to five kcal/mol, which is the same order as kT at 300 K, so torsions are where conformational populations are decided, and therefore where a bad parameter changes your answer. Lennard-Jones: well depths of a few tenths of a kcal/mol per pair, but there are enormous numbers of pairs, so in aggregate it dominates packing and shape complementarity. Coulomb: decays only as one over r, so it is the long-ranged term and truncating it produces artefacts. The sixth panel is a placeholder for where we go later: an ML potential fits the whole surface at once and has no separable analytic terms to inspect, which is both its strength and its opacity.
-->

---

## Timestep and Cost: Why 2 fs and Where Time Goes

- The 10 fs X-H stretch needs about ten steps per period, so 1 fs unconstrained
- Constrain X-H bonds for 2 fs: 100 ns is then 50 million force evaluations
- Over 80 percent of each step is pair sums, hence cutoffs, PME and GPUs

![](img/06_molecular_dynamics_mlip/s24_img11.png)

<!--
Chain the numbers out loud so the cost becomes physical. The fastest thing in the box is a hydrogen stretch with about a 10 fs period, and it is worth showing why freezing it is nearly free: with a force constant of 340 kcal/mol per square Angstrom and about 0.3 kcal/mol of thermal energy per quadratic degree of freedom, a C-H bond breathes by only 0.03 Angstrom. No biology depends on that, yet its 10 fs period caps the timestep, which is the definition of a bad deal. So constrain X-H bonds with SHAKE, or OpenMM's CCMA and SETTLE, and take 2 fs; add hydrogen mass repartitioning, moving mass onto hydrogens so they librate more slowly, and 4 fs becomes stable, worth about 3.4 times the throughput of 1 fs. Repartitioning leaves equilibrium thermodynamics untouched, since masses do not appear in the Boltzmann distribution over configurations, but it distorts kinetics, so drop it when you care about rates. Never constrain torsions: their barriers are comparable to kT, so they are thermally accessible and biologically meaningful. Now the arithmetic on the slide. 100 ns at 2 fs is fifty million steps, each a full non-bonded evaluation over thirty thousand atoms, roughly half a day at 200 ns/day on one modern GPU; a microsecond is five days for one replica. Where does that time go? The pair sums. A naive double loop over 30 000 atoms is 450 million pairs per step. Lennard-Jones dies as r to the minus six, so a 1 nm cutoff with a switching function is safe; Coulomb dies only as 1/r, so truncation gives real artefacts and we use Particle Mesh Ewald, which costs about N log N with no truncation error and is why the box is periodic. Over eighty percent of the work is these embarrassingly parallel terms, which is why GPUs transformed the field.
-->

---

## Fixed Charges and GAFF2: Where Classical MD Breaks

- ff14SB protein terms are strong; ligand parameters are the real weak link
- GAFF2 types by analogy and AM1-BCC charges take seconds, with no error bar
- Fixed charges: no polarisation or charge transfer; bad ligands bias all averages

![](img/06_molecular_dynamics_mlip/s25_img12.png)

<!--
Give credit before criticising. ff14SB and CHARMM36m are extensively validated and the protein backbone in particular is excellent after thirty years of refinement against QM torsion scans and NMR data. But accuracy is a profile across chemistry, not one number, and the profile is uneven: strong on protein, good on water and ions, unbeatable on speed, weak on novel small molecules, poor on metals and covalent chemistry, and structurally incapable of polarisation. For a structure-based design project that is exactly the wrong shape, because the ligand is the object of interest. Separate two kinds of error here. A badly fitted parameter could in principle be refitted. A phenomenon the functional form cannot express at any parameter value cannot: fixed charges mean no induced dipoles, no charge transfer, and no bond making or breaking, since the bond list is written at setup. Then ask where the numbers came from. Protein, water and ions come from curated, endlessly benchmarked sets. Your ligand was typed by analogy by GAFF2 or CGenFF and given AM1-BCC semi-empirical charges in seconds, with no error bar and no refusal. Close to the training set that works; a novel fused heterocycle or an odd sulfur oxidation state can be off by a substantial fraction of an electron on key atoms, with a qualitatively wrong torsion profile at a ring junction. Now read the stack. Errors do not stay local: a wrong torsion changes the populated conformer, kT is only 0.6 kcal/mol so a 1 kcal/mol error shifts a population tenfold, and every average you take this afternoon, occupancies, RMSF and especially the GBSA number, inherits that bias. Build the professional habit of reporting the weakest link rather than the tightest error bar.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**A novel fused-heterocycle ligand shows a stable RMSD and a strong GBSA score under ff14SB plus GAFF2. What is the weakest link to report?**

- **A)** The ff14SB backbone parameters of the protein
- **B)** The ligand's GAFF2 atom types and AM1-BCC charges
- **C)** The TIP3P water model surrounding the pocket
- **D)** The friction setting of the Langevin thermostat

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 4

**A novel fused-heterocycle ligand shows a stable RMSD and a strong GBSA score under ff14SB plus GAFF2. What is the weakest link to report?**

- **A)** The ff14SB backbone parameters of the protein
- **✓ B) The ligand's GAFF2 atom types and AM1-BCC charges**
- **C)** The TIP3P water model surrounding the pocket
- **D)** The friction setting of the Langevin thermostat

> Why: The ligand was typed by analogy and charged in seconds with no error bar, and it is the object of interest.

<!--
B is correct: protein, water and ion parameters come from curated, heavily benchmarked sets, while the ligand was typed by analogy and given semi-empirical AM1-BCC charges with no error bar; a novel fused heterocycle is exactly where that goes wrong, and every average inherits the bias. A catches the instinct to doubt the biggest component, but the ff14SB backbone is among the best-validated parts. C is a real approximation but water and ions are well parametrised. D matters for dynamics realism, not for ligand energetics. Bridge: section three asks whether a learned potential can replace the functional form that fails here.
-->

---

<!-- _class: lead -->

## Section 3 of 5 · Machine-Learned Interatomic Potentials

*5 slides · 2 quick checks*

---

## An MLIP Replaces the Functional Form, Not the Physics

- Train a network to reproduce DFT or coupled-cluster energies and forces
- No harmonic bonds, fixed charges or atom types: one learned energy surface
- Forces are the energy's analytic gradient; know ANI, NequIP, MACE and Allegro

![](img/06_molecular_dynamics_mlip/s29_img13.png)

<!--
Reframe what we did in section two. A classical force field is a hand-designed functional form with fitted constants. A machine-learned interatomic potential keeps the same job description, coordinates in, energy and forces out, differentiable, but throws away the hand-designed form and learns the surface. Training data is quantum: DFT energies and forces for millions of configurations, sometimes coupled-cluster for small molecules, as in ANI-1ccx. Crucially the loss trains on forces as well as energies, which is enormously informative, because one configuration of an N-atom molecule provides 3N force components rather than a single energy number. That is a large part of why these models need far less data than you would guess. Name the four families now and keep them straight: ANI from Smith, Isayev and Roitberg in 2017; NequIP from Batzner and colleagues in 2022; MACE from Batatia and colleagues in 2022; Allegro from Musaelian and colleagues in 2023. We will contrast them in a moment.
-->

---

## Energy as a Sum of Local Atomic Contributions

- Total energy is a sum of local atomic energies, so the model is size-extensive
- Each atomic energy sees only neighbours within a cutoff, typically 5-6 Angstrom
- Forces as -dE/dr are exactly conservative; a direct force head destabilises MD

![](img/06_molecular_dynamics_mlip/s30_img14.png)

<!--
Two design decisions are common to essentially every MLIP and both are worth understanding. First, locality: the total energy is written as a sum of per-atom energies, each depending only on neighbours within a cutoff of five or six angstroms. This makes the model extensive, so it transfers from the small molecules it was trained on to a larger system, and it makes evaluation scale linearly in atom count. Message-passing architectures effectively widen that receptive field, since two layers with a 5 Å cutoff see roughly 10 Å of environment. Second, forces are the analytic negative gradient of the predicted energy, obtained by automatic differentiation, exactly as in the classical case. You could imagine a network with a separate force output head, and people have tried; it is a bad idea, because such forces are not the gradient of any energy, so energy is not conserved and the dynamics heats or cools unphysically. Getting forces by differentiation costs roughly a backward pass but guarantees a conservative vector field.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**A colleague builds an MLIP with a separate output head that predicts forces directly. What goes wrong when it drives MD?**

- **A)** Forces are not the gradient of any energy, so energy is not conserved
- **B)** The model loses size extensivity and fails on larger systems
- **C)** The cutoff must double, so evaluation scales quadratically with size
- **D)** The model can no longer be trained on DFT force labels at all

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 5

**A colleague builds an MLIP with a separate output head that predicts forces directly. What goes wrong when it drives MD?**

- **✓ A) Forces are not the gradient of any energy, so energy is not conserved**
- **B)** The model loses size extensivity and fails on larger systems
- **C)** The cutoff must double, so evaluation scales quadratically with size
- **D)** The model can no longer be trained on DFT force labels at all

> Why: Only forces obtained as the gradient of a predicted energy form a conservative field; direct forces heat or cool the run.

<!--
A is correct: forces from a separate head are not the gradient of any energy, so the vector field is not conservative, energy is not conserved and the dynamics heats or cools unphysically; differentiating E costs about one backward pass and guarantees conservation. B confuses the force head with the energy decomposition: extensivity comes from summing local atomic energies, which is unaffected. C invents a scaling cost; locality and the cutoff are independent of how forces are produced. D is backwards, since a direct head is trained on force labels. Bridge: next, the symmetry that makes these networks data-efficient.
-->

---

## Equivariance and Message Passing on an Atom Graph

- Energy is rotation-invariant; forces are vectors that must rotate with it
- Equivariant networks build that in, rather than learning it from data
- That symmetry constraint is the biggest source of data efficiency
- Atoms are nodes, neighbours in the cutoff are edges; no bond list needed

![](img/06_molecular_dynamics_mlip/s33_img15.png)

<!--
This is the conceptual heart of the modern MLIP literature, so slow down. Physics dictates that the energy does not depend on where a molecule sits or how it is oriented, and that rotating the molecule rotates every force with it. Note the asymmetry in the vocabulary: the energy is invariant, the forces are equivariant. A plain multilayer perceptron on raw Cartesian coordinates guarantees neither and can only approximate them by seeing many rotated copies in training, which wastes capacity and data. Two ways out. The older route, used by ANI, converts coordinates into atomic environment vectors built from distances and angles, which are already rotation-invariant, then feeds per-element feed-forward networks; that works but discards directional information. The newer route, NequIP and MACE, represents features as tensors built on spherical harmonics and passes tensor-valued rather than scalar messages, so equivariance holds exactly at every layer. Batzner and colleagues showed in 2022 that this buys extraordinary data efficiency: competitive accuracy from hundreds rather than millions of reference structures. Mechanically the model is a graph. Every atom is a node carrying element and position, every pair inside the cutoff is an edge, and crucially there is no bond list and no atom typing, which is why an MLIP has no equivalent of the GAFF2 typing failure from the last section. Each message-passing layer updates a node from its neighbours and the geometry between them, and stacking layers widens the receptive field: two layers with a 5 Angstrom cutoff see roughly 10 Angstrom. MACE reaches high accuracy with only two layers by using higher-order many-body features, which keeps the receptive field small and parallel scaling good; Allegro removes inter-layer messaging altogether to stay strictly local. Depth versus locality is a real engineering trade-off, not a detail.
-->

---

## ANI, NequIP, MACE, Allegro: What Actually Differs

- ANI-2x: invariant descriptors with per-element networks, cheap and fast
- NequIP: first widely used E(3)-equivariant GNN; MACE-OFF23: drug-like organics
- Active learning grows training sets, so coverage is dense only where explored

![](img/06_molecular_dynamics_mlip/s34_img16.png)

<!--
Keep the four straight with one sentence each and the citations. ANI, from Smith, Isayev and Roitberg in 2017, uses atomic environment vector descriptors feeding per-element feed-forward networks; ANI-2x covers hydrogen, carbon, nitrogen, oxygen, sulfur, fluorine and chlorine, which is most of medicinal chemistry, and it is old, simple, fast and still useful. NequIP, Batzner and colleagues 2022, introduced practical E(3)-equivariant message passing and demonstrated the data-efficiency argument. MACE, Batatia and colleagues 2022, uses higher-order many-body equivariant features to get away with two layers, and the MACE-OFF23 release from Kovacs and colleagues in 2023 is a transferable force field for organic drug-like molecules: that is the model behind the hybrid trajectory you analyse this afternoon. Allegro, Musaelian and colleagues 2023, gives up message passing for strict locality to scale to millions of atoms. Place the lineage in one sentence, because it is not the one this course has been following: these models descend from machine learning for quantum chemistry, from Behler and Parrinello's symmetry functions in 2007 through SchNet and DimeNet, not from AlphaFold. Then the point that matters most in practice. Nobody can enumerate chemical space, so training sets are grown by active learning: train a model, run dynamics with it, flag configurations where a committee of models disagrees, recompute those with DFT, add them and retrain. Coverage is therefore dense where chemistry was explored and thin elsewhere, and accuracy claims are always conditional on that distribution. Ask what none of them cover: metals, exotic oxidation states, anything far from drug-like organic space.
-->

---

## Hybrid ML/MM: Near-QM Forces Only Where They Pay

- Full ML on 30 000 atoms costs 10-100x classical; water does not need it
- ML region: the ligand, maybe plus contacting residues; the rest stays MM
- Cross-boundary interactions stay classical, capping what the hybrid buys
- Worst case: full ML cost for an out-of-domain model, perhaps worse than MM

![](img/06_molecular_dynamics_mlip/s35_img17.png)

<!--
Ask the obvious engineering question first. A neural network forward pass per step is far costlier than summing analytic terms: full-system ML is roughly one to two orders of magnitude slower per nanosecond than classical MM, which turns a half-day run into weeks, though it remains around four orders of magnitude cheaper than DFT-based ab initio MD. Most atoms in your box are water, TIP3P water is well parametrised and nearly free, so spending a forward pass on it is waste. Spend it on the ligand, which is exactly where the classical model is weak. That is hybrid ML/MM, which is QM/MM with a neural network standing in for the quantum region. In our toolchain it is eleven lines, from Eastman and colleagues' OpenMM-ML paper of 2024. Build the classical System as usual, instantiate MLPotential with a pretrained model name, then call createMixedSystem with the topology, the MM system and the list of ML atom indices; you get back an ordinary OpenMM System and everything downstream, integrator, reporters, DCD output, is unchanged. Swapping 'mace-off23-small' for 'ani2x' is the whole experiment. Two practical warnings: drop the timestep to 1 fs because ML-region bonds are described by the network rather than constrained, and check from the trajectory that the ligand stayed in the pocket so the ML region remained where you intended. Then be honest about the seam. Across the boundary, electrostatics and Lennard-Jones are still MM, so your ML ligand sees the protein through fixed classical charges: you get much better internal geometry and torsional strain, and only modestly better interaction energy. Keep the boundary small and chemically simple, and never cut through conjugation, charge or metal coordination. Finally the trade-off as a bet. Classical bets your chemistry resembles its fitting set. Full ML bets you can afford the cost and stay in distribution. Hybrid bets the errors you care about are local to what you upgraded. The failure quadrant most slides hide is paying full ML cost for an out-of-domain model: MACE-OFF23 on a catalytic zinc will return numbers, confidently, and they may be worse than GAFF2's.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**In a hybrid run the ligand is on MACE-OFF23 and protein plus water stay on ff14SB/TIP3P. What should improve most?**

- **A)** Protein-ligand electrostatics, since the charges become polarisable
- **B)** Water structure and solvation throughout the simulation box
- **C)** The ligand's internal geometry and torsional strain
- **D)** Sampling of rare unbinding events within the 500 ps run

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 6

**In a hybrid run the ligand is on MACE-OFF23 and protein plus water stay on ff14SB/TIP3P. What should improve most?**

- **A)** Protein-ligand electrostatics, since the charges become polarisable
- **B)** Water structure and solvation throughout the simulation box
- **✓ C) The ligand's internal geometry and torsional strain**
- **D)** Sampling of rare unbinding events within the 500 ps run

> Why: The network describes the ligand internally; cross-boundary terms stay classical, so interaction energy improves only modestly.

<!--
C is correct: the ML region covers the ligand's internal energy surface, so internal geometry and torsional strain improve markedly. A is the key misconception: across the boundary electrostatics and Lennard-Jones remain MM, so the ligand still sees the protein through fixed classical charges and interaction energies improve only modestly. B is wrong because the water stays on TIP3P and is deliberately not upgraded. D confuses accuracy with sampling: a better potential visits the same basins in the same wall clock. Bridge: that last point opens section four, on what 500 ps can and cannot tell us.
-->

---

<!-- _class: lead -->

## Section 4 of 5 · The Sampling Problem and Enhanced Sampling

*10 slides · 2 quick checks*

---

## What 500 ps Licenses You to Say, and What It Does Not

- Shipped runs: 500 ps of the Week 5 complex, classical and hybrid ML/MM
- Enough to watch a pose survive, nowhere near enough to watch it leave
- One GPU day buys ns to low microseconds: name the timescale each claim needs

![](img/06_molecular_dynamics_mlip/s39_img18.png)

<!--
Turn to the trajectories you will actually analyse. Each team gets 500 ps of the Week 5 top-ranked complex under the classical force field, and 500 ps of the same complex with the ligand on MACE-OFF23, plus a short well-tempered metadynamics run. Ask the class directly what can and cannot be concluded. The left panel is genuinely defensible: the ligand did not fly out, the RMSD settled, the contact pattern is stable, no numerical catastrophe. The right panel is not: residence times, k_off, absolute binding free energy, metastable populations from a Markov model and the relative stability of alternative pocket states all require events that half a nanosecond never contains. Put numbers on it. At 2 fs, 500 ps is 250 000 force evaluations, each touching every pair inside the cutoff plus a PME mesh. GPU-accelerated classical MD reaches roughly nanoseconds to low microseconds per day on commodity hardware; special-purpose Anton machines and Folding@home-scale distribution reach milliseconds only for small systems or with dedicated silicon. So one unbinding event at one per millisecond is four orders of magnitude beyond what you hold. The rhetorical point matters more than the arithmetic: this is not a software engineering failure that a better GPU kernel fixes next year, it is structural, and that is what motivates changing the algorithm rather than buying hardware. This is also the honesty theme of the whole course, and it is the difference between a defensible capstone and an over-claimed one.
-->

---

## The Timescale Gap: Femtoseconds to Milliseconds

- Bonds vibrate in fs (hence 2 fs steps); rotamers ps-ns; loops ns-microseconds
- Unbinding and domain opening take microseconds to ms; folding up to seconds
- Two answers only: sample smarter, or make every step cheaper and better

![](img/06_molecular_dynamics_mlip/s40_img19.png)

<!--
Draw the classic log-scale ladder. Bond vibrations are femtosecond events, and that is exactly why we integrate at 2 fs: the timestep must resolve the fastest motion in the system. Side-chain rotamer flips take picoseconds to nanoseconds. Loop motions take nanoseconds to microseconds. The events that matter commercially and biologically, ligand unbinding, domain opening, allosteric switching and folding, live at microseconds to milliseconds to seconds. Routine atomistic MD reaches nanoseconds to low microseconds, so the interesting physics sits three to nine orders of magnitude to the right of what we can afford. Emphasise that this is a ladder, not a cliff: half a nanosecond genuinely resolves side-chain and local loop behaviour, which is why the left panel of the previous slide was defensible. The gap only opens once you ask about events at the far right. Be blunt that this is the honest limitation of the whole method, and then name the only two families of answer. Sample smarter, by biasing or parallelising the search, which is the rest of this section. Or make each step cheaper and each force better, which was the previous section. Nothing else is on offer, and neither answer is free: the first buys coverage at the cost of choosing a coordinate to bias, the second buys accuracy at the cost of cost itself.
-->

---

## 4

![](img/06_molecular_dynamics_mlip/s41_img20.png)

- Ergodicity: One Trajectory May Never Leave Its Basin
- Ensemble averages assume the run visits states in proportion to their weight
- A barrier crossed once per millisecond is never crossed in 500 ps
- Then the time average describes one basin, not the thermodynamics

<!--
Ergodicity and the ensemble average. The Boltzmann ensemble assumes the system visits states in proportion to their statistical weight; MD estimates ensemble averages as time averages over a trajectory, which is only valid if the run is long enough to cross the relevant barriers many times. In the picture the true populations are 70 percent state A and 30 percent B, but a 500 ps trajectory started in A never leaves it (a barrier of 15 kT is crossed about once per millisecond, from the metadynamics slide). The time average then reports 100 percent A: a perfectly stable-looking RMSD that says nothing about B. Consequences: a flat RMSD is not proof of equilibrium, replicate runs from different velocities are the cheapest check, and claims about populations or free energies need either much longer sampling or enhanced sampling. The numbers 70 and 30 percent are illustrative, not from a calculation.
-->

---

## Two Different Problems, Two ML Routes That Stack

- Accuracy: is this configuration's energy right? Sampling: did we visit it?
- MLIPs fix accuracy, enhanced sampling fixes coverage; neither fixes the other
- Recent gains come from stacking them: metadynamics on an ML potential

![](img/06_molecular_dynamics_mlip/s42_img21.png)

<!--
This distinction is the intellectual core of the second half of the lecture and students routinely conflate the two. The accuracy problem asks: given this configuration, is its energy right? That is what force-field parameterisation and the machine-learned potentials of section three address. The sampling problem asks: did the simulation ever visit that configuration? Even a perfect, exact energy function is useless if the trajectory never leaves the basin it started in. Work the example aloud: if unbinding takes a microsecond and we ran 500 picoseconds, there is no unbinding event in the data, and no amount of clever post-processing invents one. Conversely, an exhaustively sampled ensemble computed with a bad energy function gives you confidently wrong populations. Both failures can bite the same trajectory at once, which is why validation later has to check both. Now read the map. Route one explores faster: metadynamics, learned collective variables, Boltzmann generators. Route two evaluates faster and better: MACE, NequIP, openmm-ml. A third strand generates no new sampling but extracts more from what exists: TICA, Markov state models, PCCA+. These are complementary, not competing. A badly chosen coordinate explored extremely efficiently is still useless, and a fast, accurate ML potential run for too few steps still under-samples. An ML potential trajectory visits the same basins as a classical one in the same wall clock; it just assigns better energies to what it visits. So the biggest recent gains come from the overlap, running enhanced sampling on an ML potential, which in our toolchain is two lines: build a mixed system with MLPotential, then hand that System to the same Metadynamics object. That is your extension challenge.
-->

---

## Quick Check 7 — Vote (A · B · C · D)

**Suppose the ML/MM forces were exact, but the run is 500 ps and unbinding takes about 1 ms. What does it tell you about k_off?**

- **A)** A reliable k_off, because the forces are now near-QM accurate
- **B)** A k_off estimate, once the frames are analysed with a Markov model
- **C)** A k_off, after rescaling time by the ML potential's speed-up factor
- **D)** Nothing: no unbinding event occurred, so there is nothing to count

<!--
QUICK CHECK 7 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 7

**Suppose the ML/MM forces were exact, but the run is 500 ps and unbinding takes about 1 ms. What does it tell you about k_off?**

- **A)** A reliable k_off, because the forces are now near-QM accurate
- **B)** A k_off estimate, once the frames are analysed with a Markov model
- **C)** A k_off, after rescaling time by the ML potential's speed-up factor
- **✓ D) Nothing: no unbinding event occurred, so there is nothing to count**

> Why: Accuracy does not create sampling; with no unbinding event in the data, no post-processing can invent one.

<!--
D is correct: this is the accuracy-versus-sampling distinction. Even a perfect energy function is useless for a rate if the trajectory never leaves the basin, and 500 ps is about six orders of magnitude short of one millisecond event. A conflates better energies with better coverage. B is the post-processing fallacy: a Markov model counts transitions, and with zero unbinding transitions it has nothing to estimate. C invents a rescaling; ML potentials are slower per step, not a time accelerator, and they visit the same basins. Bridge: the other route is to sample smarter, starting with metadynamics.
-->

---

## Metadynamics: Hills That Fill the Well, Then Shrink

- Rates fall as exp(-dG/kT): a 15 kT barrier is about one crossing per ms
- Repulsive Gaussians at visited CV values fill the well until it escapes
- Well-tempered: hills shrink as bias accumulates, so the bias converges
- The rescaled converged bias is the free-energy surface along your CV

![](img/06_molecular_dynamics_mlip/s45_img22.png)

<!--
Start with the rare-event argument. Transition rates scale as exp(-dG/kT), so barrier height enters exponentially: at 300 K, kT is about 2.5 kJ/mol, and a 15 kT barrier of roughly 37 kJ/mol corresponds to about one crossing per millisecond for typical prefactors. An unbiased trajectory of any affordable length therefore rattles inside one well and visits the transition state never. Feel the asymmetry: we do not need a longer run to learn about the bound pose, we already have that; we need a different algorithm to learn about leaving it. Metadynamics, from Laio and Parrinello in 2002, runs normal dynamics but every 500 to 1000 steps adds a small repulsive Gaussian to the potential at the current value of a collective variable. The system feels a growing penalty for staying where it has been, the starting well fills, the effective barrier shrinks, and it escapes. Two parameters matter: hill height, which trades filling speed against resolution, and hill width, which should match the CV's fluctuation amplitude inside one well. Plain metadynamics never stops depositing, so the estimate oscillates; well-tempered metadynamics, Barducci, Bussi and Parrinello in 2008, shrinks the hill height as exp(-V/k_B dT) so deposition self-limits and the bias converges. The bias factor gamma equals (T + dT)/T: gamma of one is unbiased MD, large gamma approaches the plain scheme. The converged bias is not minus the free energy directly; you rescale by -gamma/(gamma - 1), which OpenMM's getFreeEnergy does for you. In openmm.app.metadynamics you wrap any Force as a BiasVariable, here the pocket-ligand centroid distance gridded from 0.2 to 1.6 nm with a 0.05 nm width, and set biasFactor, height and frequency. Two warnings you will need this afternoon: a 1 ns biased run fills only the nearest part of the surface, so expect an incomplete FES and say so, and if the grid maximum is too small the ligand cannot leave and you record a wall rather than a barrier.
-->

---

## A Bad Collective Variable Cannot Be Rescued

- Bias lowers barriers only along the chosen CVs; hidden slow modes remain
- Symptoms: hysteresis between repeats, or a suspiciously smooth profile
- Learned CVs mine short unbiased runs for the slowest mode, then bias it
- VAMPnets find slowness, autoencoders find variance: not the same thing

![](img/06_molecular_dynamics_mlip/s46_img23.png)

<!--
This slide is the hinge of the section. Metadynamics and biased replica exchange both require someone to say what to bias, and bias only reduces barriers along the biased directions. If the rate-limiting motion is not among them, the simulation stays trapped however much bias you add, and you get a smooth, confident, wrong surface along the coordinate you did choose. In the figure the ligand cannot leave until the loop opens, but we biased only the distance, so the loop direction is never explored. Diagnose it as you would any convergence problem: repeat from a different starting point and look for hysteresis, or bias a second candidate coordinate and see whether the barrier moves. A suspiciously smooth profile on a floppy system usually means a missing coordinate. Note in passing that replica exchange sidesteps the choice entirely, swapping configurations between replicas at different temperatures under a Metropolis rule so a cold replica inherits hot mobility with no CV at all, at N times the compute for N replicas. The ML answer is to stop guessing. Bonati, Rizzi and Parrinello in 2020 learn a CV from short unbiased runs: featurise frames into invariant distances, dihedrals or contacts, learn a one or two dimensional embedding, then bias that embedding with ordinary metadynamics. Only the definition of s changes, which is why learned CVs reached production first. Keep the two learners distinct, because this is the commonest conceptual error: an autoencoder squeezes data through a bottleneck and so optimises for variance, and the highest-variance motion in a protein is often a fast, irrelevant terminus, while a VAMPnet feeds frames at t and t plus tau into two lobes and optimises for slowness, which is what gates kinetics. At the radical end sit Boltzmann generators, Noe and colleagues in Science 2019: an invertible normalising flow mapping Gaussian noise straight to Boltzmann-weighted configurations, with exact densities giving exact importance weights. Spectacular where it works, but trained per system. Both routes trade sampling cost for a dependence on training-data coverage, a harder failure to notice than a short trajectory.

Boltzmann generators, which replace dynamics entirely, are not yet production practice.
-->

---

## Quick Check 8 — Vote (A · B · C · D)

**Metadynamics along ligand-pocket distance gives a smooth profile, but repeats from different starts disagree. What is the most likely cause?**

- **A)** The thermostat friction is too high, damping the biased motion
- **B)** A hidden slow mode, such as loop opening, was left unbiased
- **C)** The bias factor is too large, so the run is effectively unbiased
- **D)** The CV grid maximum is too small, so the ligand hits a wall

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 8

**Metadynamics along ligand-pocket distance gives a smooth profile, but repeats from different starts disagree. What is the most likely cause?**

- **A)** The thermostat friction is too high, damping the biased motion
- **✓ B) A hidden slow mode, such as loop opening, was left unbiased**
- **C)** The bias factor is too large, so the run is effectively unbiased
- **D)** The CV grid maximum is too small, so the ligand hits a wall

> Why: Hysteresis plus a suspiciously smooth profile signals a slow motion missing from the chosen collective variables.

<!--
B is correct: bias only lowers barriers along the chosen variables, so if loop opening gates unbinding and is not biased, runs stay trapped differently depending on where they start, giving hysteresis and a smooth, confident, wrong surface. A is a plausible-sounding technical cause but friction does not create start-dependent profiles. C inverts the bias factor: gamma of one is unbiased MD, and large gamma approaches plain metadynamics. D produces a wall rather than a barrier, not disagreement between repeats. Bridge: the third strand extracts kinetics from existing data with Markov state models, and it has its own validity trap.
-->

---

## Markov State Models, and Why a Toy One Is a Demo

- Featurise, reduce with TICA, cluster, count transitions at a lag time tau
- TICA maximises autocorrelation time; PCA only maximises variance
- Valid models need microseconds to ms of data, usually thousands of runs
- An implied timescale longer than the run is an artefact, not a result

![](img/06_molecular_dynamics_mlip/s49_img24.png)

<!--
Take the pipeline quickly, because the mechanics are easy and the validity is the lesson. Featurise each frame into invariant pairwise distances, dihedrals or contacts. Reduce with TICA, time-lagged independent component analysis, which is PCA with time in it: PCA finds directions of largest variance, TICA finds the linear combinations whose autocorrelation decays slowest at lag tau, and slowness rather than variance is what gates kinetics. Cluster the projection into microstates, count transitions between them at lag tau, estimate a reversible maximum-likelihood transition matrix, read implied timescales from its eigenvalues as minus tau over log lambda, and lump microstates into macrostates with PCCA+. All of that is a handful of lines in deeptime or PyEMMA, which is precisely why it is so easy to run on data that cannot support it. Now the honest warning, and say it out loud. Transitions between metastable states are rare, and it is transition counts, not frames, that set the statistical error, so credible protein MSMs use microseconds to milliseconds of aggregate sampling, usually thousands of independent short runs launched by adaptive sampling. Half a nanosecond is three to four orders of magnitude short. From that data the node sizes in this figure are not equilibrium populations, they are the fraction of frames that happened to land in each cluster, which reflects where the trajectory started; the arrow widths rest on a handful of counts. The standard validation is the Chapman-Kolmogorov test, asking whether the matrix propagated to n tau matches the matrix estimated directly at n tau, and Husic and Pande's 2018 review is why this moved MSMs from an art to a science. On this much data the test either fails outright or, worse, appears to pass in a regime where both curves are noise and agree by accident. So a toy MSM built on a short trajectory is a teaching illustration of the mechanics and not a statistically valid model, and the correct write-up says that no CK validation was performed and why the data cannot support one. If you see an implied timescale of 40 ns quoted from a 500 ps run, that is the tell.
-->

---

## 4

![](img/06_molecular_dynamics_mlip/s50_img25.png)

- Generative Ensembles: Sample the State, Skip the Path
- A third route: learn p(structure | sequence) and draw samples from it
- No integrator and no barrier to climb, so each draw is independent of the last
- You gain coverage in minutes; you lose the path, the clock and the mechanism

<!--
Come back to the route map earlier in this section: explore faster, or evaluate faster. There is now a third option that does neither. A generative emulator is trained to sample the equilibrium distribution directly: you give it a sequence, it returns structures, and each structure is drawn independently of the last. There is no integrator, no timestep and nothing that has to climb over a barrier, so the timescale gap that defines this section does not bite in the same way; the model absorbed it from the data it was trained on. That is the gain, and it is large: BioEmu reports thousands of statistically independent structures per hour on a single GPU. The loss is equally concrete. The samples carry no order in time, so you cannot read a rate, a mechanism or a transition path out of them, because there is no path. Two points to make explicit. First, this is not free of MD; it is MD that somebody else already ran. BioEmu was trained on over 200 milliseconds of aggregate simulation, which is exactly the data that will never fit in your project. Second, the quality depends on how close your protein is to the training distribution, which is a different failure mode from a force field being slightly wrong, and a harder one to notice. Schematic: the landscape, the walk and the samples are drawn for teaching, not computed.
-->

---

## 4

![](img/06_molecular_dynamics_mlip/s51_img26.png)

- AlphaFlow, ESMFlow and BioEmu: What They Buy
- AlphaFlow and ESMFlow fine-tune AF2 and ESMFold by flow matching (ICML 2024)
- BioEmu-1 emulates equilibrium ensembles from 200+ ms of MD (Science 2025)
- BioEmu-2 (October 2026, MIT) is all-atom and adds time-lagged propagation

<!--
Four entries, increasing in ambition. MSA subsampling is the cheap baseline you already know from ColabFold: shallow alignments destabilise the prediction and alternative states appear. It costs nothing, but it is a trick rather than a model, and the frequencies mean nothing. AlphaFlow and ESMFlow, from Jing, Berger and Jaakkola at ICML 2024, fine-tune AlphaFold2 and ESMFold as flow-matching models, so sampling becomes about ten forward passes that carry a noisy structure to a clean one; the MD-trained variants are fitted to the ATLAS simulation set. The authors report a substantially better precision-diversity frontier than MSA subsampling, and are explicit that extra diversity costs precision and that their evaluation only reaches the timescales ATLAS covers. BioEmu-1, from Lewis and colleagues in Science in July 2025, is a diffusion emulator trained on AlphaFold Database structures, over 200 milliseconds of MD and experimental folding stabilities; the paper reports relative free energies to about 1 kcal/mol against millisecond MD and experiment. The press release is equally clear about what it does not do: no membranes, no ligands, no temperature or pH dependence. BioEmu-2, released in October 2026 under an MIT licence, is an all-atom diffusion score model of about 500 million parameters that takes a sequence and an optional MSA, and adds time-lagged propagation through an implicit transfer operator, so a limited notion of kinetics is back on the table. Its model card still warns that sampling frequency must not be read as a calibrated Boltzmann probability, that quality falls for shallow MSAs and unusual sequences, and that very large complexes are unreliable. Numbers quoted here come from the papers and model cards, not from our own benchmarking.
-->

---

## 4

![](img/06_molecular_dynamics_mlip/s52_img27.png)

- What a Generated Ensemble Licenses You to Say
- Samples are hypotheses about which states exist, not measurements
- Sample frequencies are not calibrated Boltzmann weights: quote no populations
- Confirm a state that matters with MD, enhanced sampling or experiment

<!--
This is the slide to copy into your report if you use any of these tools. The honest framing is that a generated ensemble is a hypothesis generator: it proposes which states exist, cheaply enough that you can afford to ask. That is genuinely useful, because choosing what to simulate, which residue to mutate or which construct to assay is usually the expensive decision. The overclaims on the right are the ones that will cost you marks and, later, referees. Sample frequency is not a population: BioEmu-2's own model card states that sampling frequency must not be interpreted as a calibrated Boltzmann probability or a quantitative free energy, and MSA subsampling has no claim to weights at all. A timescale cannot come out of a method that has no clock; if you need a rate you need kinetics, which means long or enhanced-sampling MD, a Markov state model, or the time-lagged mode of BioEmu-2 used carefully. And an emulator does not replace the simulation you did not run; it changes which simulation is worth running. One practical robustness check belongs in your report, and it mirrors the seed and MSA-depth checks from earlier weeks: if a state only appears at one MSA depth or with one checkpoint, treat it as an artefact until something else supports it. Finally, state the model, the checkpoint and the number of samples, exactly as you would state a force field and a run length.
-->

---

<!-- _class: lead -->

## Section 5 of 5 · Binding Free Energy, Uncertainty and Trust

*5 slides · 2 quick checks*

---

## MM-GBSA: Score the End States, Not the Path

- End-point method: scores bound and unbound states, never the unbinding path
- Cheap: no alchemical windows or lambda schedule, just rescoring frames
- Approximate: implicit solvent, crude or missing entropy, one bound ensemble

![](img/06_molecular_dynamics_mlip/s54_img28.png)

<!--
End-point free-energy methods, MM-GBSA and its Poisson-Boltzmann cousin MM-PBSA, estimate binding free energy from snapshots of only the bound and unbound end states. They never touch the pathway, which is why they are cheap: no alchemical windows, no lambda schedule, just rescoring frames you already have. Each G is an ensemble average of a molecular-mechanics energy, bonded plus electrostatic plus van der Waals, plus an implicit-solvent solvation free energy with a generalised Born polar term and a surface-area nonpolar term, optionally minus a T delta S entropy term. That entropy term is usually omitted or estimated crudely by normal-mode or quasi-harmonic analysis, because it converges appallingly badly and can add more noise than signal. Be explicit that the method is approximate by construction: it neglects or crudely approximates configurational entropy, uses implicit rather than explicit solvent, and assumes the bound-state ensembles are representative. It is therefore for ranking closely related compounds or designs, not for absolute affinity.

The reference review is Genheden and Ryde, 2015; point students to its caveats section.
-->

---

## A Worked GBSA Number, and What It Is Worth

- Three large numbers subtract to a small one, so small relative errors swamp it
- Omitting entropy inflates the magnitude, often by tens of kJ/mol
- Quote block-averaged errors, and compare only identically computed numbers

![](img/06_molecular_dynamics_mlip/s55_img29.png)

<!--
Work this aloud, slowly. The complex averages -4821.6, the receptor -4602.4, the ligand -68.9 kJ/mol. Subtract and you get about -150 kJ/mol. Now ask the class whether that is plausible. A tight nanomolar binder is around -50 kJ/mol; a typical hit is -30 to -40. So our number is three to five times too large, and the class should be able to name why: no entropy term, so we have paid nothing for the translational, rotational and conformational freedom the ligand loses on binding, and implicit solvent handles desolvation only approximately. Notice the structural problem too: we subtracted numbers near five thousand to get one near a hundred and fifty, so a 0.5 percent error in either large term swamps the answer. That is why absolute MM-GBSA values are not defensible. What survives is ranking: if two analogues are scored with identical settings, the same frame count and the same GB model, the difference between their scores carries real signal. Report block-averaged standard errors, never the frame-to-frame standard deviation, which understates correlation.
-->

---

## 5

![](img/06_molecular_dynamics_mlip/s56_img30.png)

- Thermodynamic Cycle: How FEP Compares Two Ligands
- Free energy is a state function: any closed cycle sums to zero
- FEP morphs A into B (λ from 0 to 1), once in solvent and once bound
- ΔG(bound) minus ΔG(free) is the relative affinity; GBSA skips this path

<!--
Thermodynamic cycle. Free energy is a state function, so around a closed cycle the changes sum to zero. For two ligands A and B binding to a receptor R: the horizontal legs are the real binding processes, with free energies DeltaG_A and DeltaG_B, which are hard to simulate directly. The vertical legs are alchemical: A is morphed into B (lambda from 0 to 1, in 10 to 20 intermediate windows) once in solvent (DeltaG_free) and once inside the binding pocket (DeltaG_bound). Because the cycle closes, DeltaDeltaG = DeltaG_B - DeltaG_A = DeltaG_bound - DeltaG_free, a relative binding free energy computed without ever simulating binding or unbinding. This is the idea behind free energy perturbation and related alchemical methods that sit near the end of the funnel in this lecture. MM-GBSA instead scores only the end states from one trajectory, so it is cheap but cannot show a converged cycle. Schematic, not a calculation.
-->

---

## Quick Check 9 — Vote (A · B · C · D)

**Your MM-GBSA end-point estimate for the complex is about -150 kJ/mol. How should you read this number?**

- **A)** A binder about three times tighter than a typical nanomolar one
- **B)** A reliable absolute affinity, given the small block-averaged error
- **C)** Too large to be absolute; useful only to rank analogues scored alike
- **D)** An underestimate, since adding entropy would make it more negative

<!--
QUICK CHECK 9 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 9

**Your MM-GBSA end-point estimate for the complex is about -150 kJ/mol. How should you read this number?**

- **A)** A binder about three times tighter than a typical nanomolar one
- **B)** A reliable absolute affinity, given the small block-averaged error
- **✓ C) Too large to be absolute; useful only to rank analogues scored alike**
- **D)** An underestimate, since adding entropy would make it more negative

> Why: Tight binders sit near -50 kJ/mol; without entropy the magnitude is inflated, so only same-settings rankings carry signal.

<!--
C is correct: a tight nanomolar binder is around -50 kJ/mol, so -150 is three to five times too large, mainly because entropy is omitted and desolvation is approximate; differences between analogues scored with identical settings still carry signal. A takes the absolute number at face value. B confuses statistical precision with accuracy: a small block-averaged error on large terms says nothing about systematic bias, and a 0.5 percent error in a term near 5000 swamps the result. D has the sign wrong: the entropy penalty would make the estimate less negative. Bridge: next, the single-trajectory assumption hidden inside this number.
-->

---

## The Caveats, Stated Before the Number Is Quoted

![](img/06_molecular_dynamics_mlip/s59_img31.webp)

<!--
Almost every practical MM-GBSA calculation uses the single-trajectory approximation and most papers mention it in one clause, if at all. Instead of simulating the complex, the free receptor and the free ligand separately, you take receptor-only and ligand-only coordinates from the complex trajectory itself. The benefits are real: two fewer simulations, and internal bonded energies cancel exactly because the geometry is literally identical across the three evaluations. The price is that you have assumed bound-state conformations proxy the unbound ensembles. For a rigid fragment in a preorganised pocket that is defensible; for a flexible ligand that relaxes into a different rotamer distribution in solution, or a receptor whose loop collapses when the ligand leaves, you have set the reorganisation cost to zero by fiat. Write it in the report as an assumption, not as a detail of the method. Then generalise, because this is the habit the course is built around. Three questions before trusting any number from any surrogate, physical or learned. What was it trained or fitted on, and does my system resemble that domain in chemistry, protonation and flexibility? Is an orthogonal check available, a second method, a known experimental value, or a physical check like energy drift and an RMSD plateau? And what decision rides on it, since a ranking that reorders two candidates for further study tolerates error that a synthesis commitment does not. Uncertainty quantification that you can actually run is less exotic than it sounds: block-averaged standard errors rather than frame-to-frame standard deviations, which understate correlation; spreads across independently seeded models where a model is involved; and above all the same analysis by two independent methods, classical against ML/MM, GBSA against an ML affinity scorer. Treat disagreement as a red flag rather than something to average away, because averaging two disagreeing estimates hides exactly the information you needed.

Summary bullets (moved off-slide): Single-trajectory: receptor and ligand frames are cut from the complex run
That sets ligand strain and receptor reorganisation to zero by fiat
Ask what it was validated on, what checks it, and what decision rides on it
-->

---

## ML Triages, Experiment Confirms: Grade Your Evidence

- Error tolerance tightens down the funnel: triage forgives, synthesis does not
- RMSD plateau and contacts are most defensible; GBSA ranks; FES is illustrative
- State what has no dynamics evidence, including the Week 4 designed binder

![](img/06_molecular_dynamics_mlip/s60_img32.png)

<!--
Industry pipelines use ML-accelerated methods for triage and prioritisation, ranking many candidates cheaply, and reserve expensive well-validated methods, long MD, alchemical free-energy perturbation and wet-lab assays, for the top few. Note what that implies about error tolerance. At the top of the funnel a fifty percent false-positive rate is survivable, because the next stage catches it and the cost is one more cheap calculation; at the bottom a false positive is a synthesis campaign. The standard of evidence tightens as the funnel narrows, and everything you compute this afternoon sits in the top two bands. So grade your own findings, and here is the model answer. Ligand pose stability from a plateaued RMSD is your most defensible output, but state what it means: local stability over 500 ps, not thermodynamic stability. Per-residue RMSF trends, which loops are floppier than which helices, are reasonably robust; absolute magnitudes are not, since they scale with run length. The GBSA number is directional: it ranks analogues computed with identical settings and frame counts, and its absolute value is off by a factor of three or more, as we calculated. The metadynamics surface is illustrative and unconverged, so quote the CV range explored rather than a barrier height. Add one line on ML affinity scorers, since you will meet them: graph network scorers give usable rank correlation and unreliable absolute values, they inherit PDBbind-style chemotype bias, and delta learning, predicting the correction from a cheap estimate to an expensive one, is the more robust framing. Finally, be explicit about asymmetry. The small-molecule deliverable from Week 5 has two trajectories, a free-energy estimate and a biased run behind it. The Week 4 designed binder has none of that, and the honest capstone sentence is that it remains a static structural hypothesis, rather than an implication that both deliverables entered this week on equal footing.

Contact persistence sits alongside the RMSD plateau as one of the most defensible outputs. Label every finding on a scale from directionally suggestive to do not over-interpret.
-->

---

## Quick Check 10 — Vote (A · B · C · D)

**Which statement from this afternoon's analysis is the most defensible one to carry into your capstone report?**

- **A)** The ligand pose remained locally stable over the 500 ps run
- **B)** The ligand binds with an absolute free energy near -150 kJ/mol
- **C)** The unbinding barrier from metadynamics is about 37 kJ/mol
- **D)** The Week 4 designed binder is equally stable under dynamics

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 10

**Which statement from this afternoon's analysis is the most defensible one to carry into your capstone report?**

- **✓ A) The ligand pose remained locally stable over the 500 ps run**
- **B)** The ligand binds with an absolute free energy near -150 kJ/mol
- **C)** The unbinding barrier from metadynamics is about 37 kJ/mol
- **D)** The Week 4 designed binder is equally stable under dynamics

> Why: A plateaued RMSD supports local pose stability over 500 ps; the other claims exceed what the data can support.

<!--
A is correct: a plateaued RMSD with persistent contacts is the most defensible output, stated as local stability over 500 ps, not thermodynamic stability. B quotes the GBSA value as absolute, when it is only directional for ranking analogues. C takes a barrier height from a 1 ns biased run that fills only part of the surface; quote the CV range explored instead. D claims dynamics evidence that does not exist: the Week 4 binder has no trajectories and remains a static structural hypothesis. Bridge: with these trust grades in mind, let us close on the takeaways.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ A docked pose is a hypothesis; MD turns it into a Boltzmann-weighted ensemble
- ✓ Classical U(r) is springs, cosines, Lennard-Jones and Coulomb on fixed charges
- ✓ ff14SB protein terms are strong; GAFF2 and AM1-BCC ligand parameters are the weak link
- ✓ An MLIP learns E from QM data and takes forces as -dE/dr; equivariance buys data efficiency
- ✓ Sampling and accuracy are different failures: bias fixes coverage, MLIPs fix forces
- ✓ A GBSA number ranks analogues under identical settings; alone it is not an affinity

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 6 Workshop — Workshop: Two Potentials, One Complex, Caveats Written Down

- Everything heavy is shipped: equilibrated system, two 500 ps runs, one metadynamics run
- Compare classical AMBER/GAFF2 against MACE-OFF hybrid ML/MM on the same complex
- Compute RMSD, RMSF and contact persistence, then the OpenMM-native GBSA score
- Read the biased free-energy surface, then grade every finding by trust level

<!--
Ninety minutes cannot hold system building, solvation, minimisation, equilibration and three production runs, so I have run them for you. You receive the equilibrated solvated Week 5 top complex, a 500 ps classical production trajectory with its state-data CSV, a matched 500 ps hybrid ML/MM trajectory with the ligand on MACE-OFF23, and a short well-tempered metadynamics run with its bias files. Your session is entirely interpretation and decision. Load both trajectories, check they are the same system with one variable changed, compare stability metrics and ns/day, compute the GBSA end-point score inside OpenMM against the classical run, read the free-energy surface and say honestly how much of it converged, then write the caveat block. The extension challenge gives the exact commands to generate every shipped file yourself, including the larger ML region and metadynamics on the mixed system, and that is the work I most want the strong students to do on their own machines this week. What leaves the room is the evidence table your capstone will quote from, with a trust grade against every row.
-->

---

## Key References

- Maier et al. (2015) ff14SB. J Chem Theory Comput 11:3696–3713
- Smith, Isayev & Roitberg (2017) ANI-1. Chem Sci 8:3192–3203
- Batatia et al. (2022) MACE, NeurIPS; Kovács et al. (2023) MACE-OFF23
- Eastman et al. (2024) OpenMM-ML. J Chem Theory Comput
- Barducci, Bussi & Parrinello (2008) Well-tempered metadynamics. PRL 100:020603
- Genheden & Ryde (2015) MM/PBSA and MM/GBSA. Expert Opin Drug Discov 10:449–461
- Husic & Pande (2018) Markov state models. J Am Chem Soc 140:2386–2396
- Jing, Berger & Jaakkola (2024) AlphaFold meets flow matching: AlphaFlow and ESMFlow. ICML, PMLR 235:22277–22303
- Lewis et al. (2025) Scalable emulation of protein equilibrium ensembles (BioEmu). Science, doi:10.1126/science.adv9817
