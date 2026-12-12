---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 04 · Generative Design: Diffusion, Sequence Design and Biosecurity

## Module 2: Representation & Generative Design

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**You want a novel protein that binds a chosen target. What can a structure-prediction model like AlphaFold2 do for you directly?**

- **A)** Nothing directly: it predicts structure from a sequence, not proteins
- **B)** Generate candidate binder sequences from the target structure alone
- **C)** Sample many novel backbones and rank them by predicted binding
- **D)** Design the sequence and backbone together in a single step

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Opener

**You want a novel protein that binds a chosen target. What can a structure-prediction model like AlphaFold2 do for you directly?**

- **✓ A) Nothing directly: it predicts structure from a sequence, not proteins**
- **B)** Generate candidate binder sequences from the target structure alone
- **C)** Sample many novel backbones and rank them by predicted binding
- **D)** Design the sequence and backbone together in a single step

> Why: AF2 is discriminative, p(structure|sequence); proposing new proteins needs a generative model.

<!--
The point of the warm-up is to surface a belief most students arrive with, that because AlphaFold2 is powerful it must also be able to invent proteins. It cannot, at least not directly. AF2 is a discriminative model of p(structure|sequence): give it a sequence and it returns a structure and a confidence, which is exactly why option A is right. Option B is wrong because AF2 does not emit sequences at all; that is inverse folding, a separate tool. Option C describes a generative backbone model such as RFdiffusion, not AF2. Option D combines both jobs into one step, which no single model in this lecture does. Hold the distinction, because the entire week is built on inverting the arrow from prediction to design, and AF2 returns only in Section 4 as the independent judge.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Say why diffusion displaced VAEs and GANs for backbone generation, on training, diversity and conditioning
2. Explain why backbones diffuse as SE(3) rigid frames and what the denoiser inherits from RoseTTAFold
3. Read and write an RFdiffusion contig map and hotspot specification for a binder against a fixed target
4. Choose the conditioning mode that matches a design goal and say why none of them requires retraining
5. Score a design on scRMSD and pLDDT, compare the RFdiffusion and BindCraft routes, and read competition hit rates critically
6. Apply DNA-synthesis screening thinking to your own designs and say why homology screening cannot see them

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **Generative models: VAEs, GANs, diffusion** — *5 slides · 2 quick checks*
2. **Diffusion on protein backbones** — *6 slides · 2 quick checks*
3. **RFdiffusion: conditioning, and what each mode delivers** — *5 slides · 2 quick checks*
4. **The design-to-validation loop and self-consistency** — *9 slides · 2 quick checks*
5. **Biosecurity, dual use and deciding what to make** — *6 slides · 2 quick checks*

<!--
The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 5 · Generative models: VAEs, GANs, diffusion

*5 slides · 2 quick checks*

---

## This Week Flips the Question: Design, Not Prediction

- Prediction asks what shape a sequence takes; design asks what would do the job
- Design is a sampling problem: many valid backbones, not one right answer
- A new paradigm, so we build it from first principles before RFdiffusion

![](img/04_generative_design/s07_img01.webp)

<!--
Reset the frame before any equations. For three weeks we have treated structure as something to predict from a sequence and then to judge: folding and confidence in Week 2, learned representations in Week 3. Generative design inverts the arrow. Instead of asking what shape does this sequence take, we ask what shape, and then what sequence, would do the job I want. That inversion changes the machine learning problem type: prediction is regression onto a single target, design is sampling from a distribution in which thousands of different backbones are all correct answers. Because it is a different paradigm rather than a bigger model, it earns first-principles treatment, so the first fifteen minutes are generative modelling in general and only then do we open RFdiffusion. Two points for the room. First, flag for the sceptics that none of this is speculative: the tools in this lecture have produced experimentally validated binders, and you will judge real outputs from them this afternoon. Second, the arrow inverts but the course thesis does not. Everything you learned about reading confidence in Week 2 returns in Section 4, because a generated design is exactly the kind of object that looks finished and may be nothing of the kind. Where prediction had one right answer to be wrong about, design has many, and that makes validation harder rather than easier: you are no longer asking whether the model got the answer right, you are asking whether any of the hundred things it produced is worth spending money on. Hold that question. It is what the second half of this lecture and the whole workshop exist to answer.
-->

---

## Generative vs Discriminative: What p(x) Buys You

![](img/04_generative_design/s08_img02.webp)

<!--
Write both objects on the board. Discriminative: p(y|x), the conditional distribution of a label or a coordinate set given an input. Generative: p(x), the distribution of the data itself. The practical difference is that only the second one lets you sample. Ask the class where AlphaFold2 sits: it is discriminative, p(structure|sequence), and however good it gets it cannot propose a protein for you. RFdiffusion learns to sample backbones, so it can. Note that success is measured differently too, which trips people up when they try to judge a generative model. A discriminative model has an accuracy against a held-out label. A generative model has no single right answer to score against, so it is judged on whether samples are realistic, whether they are diverse, and, for us, whether they survive an independent check. That is why Section 4 exists at all: the field had to invent a validation loop because there was no test-set accuracy to report. Three families implement p(x) differently and each makes a distinctive trade. VAEs learn a compressed latent space and optimise a likelihood bound. GANs learn by adversarial competition with no explicit likelihood. Diffusion models learn to invert a fixed corruption process. We take the first two together on the next slide and by the end of this section you will be able to say in one sentence why the protein field standardised on the third. If someone raises protein language models, the ESM masked objective you used in Week 3 is generative in a restricted sense and ProtGPT2 and ProGen2 are frankly autoregressive generative models of sequence. Today the object being generated is the backbone.

The reason sampling matters is that it produces objects that were never in the training set, which is exactly what design needs and what a discriminative model can never give you.

Summary bullets (moved off-slide): Discriminative models learn p(y|x): a label or value given the input
Generative models learn p(x), so you can draw new samples from the data
AlphaFold2 is discriminative; RFdiffusion is generative over backbones
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**Which task genuinely requires a generative model rather than a discriminative one?**

- **A)** Predicting the 3D structure of a given sequence
- **B)** Assigning a confidence score to a predicted structure
- **C)** Proposing a novel backbone that never appeared in training
- **D)** Classifying a protein into a known structural family

<!--
QUICK CHECK 1 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 1

**Which task genuinely requires a generative model rather than a discriminative one?**

- **A)** Predicting the 3D structure of a given sequence
- **B)** Assigning a confidence score to a predicted structure
- **✓ C) Proposing a novel backbone that never appeared in training**
- **D)** Classifying a protein into a known structural family

> Why: Only a model of p(x) can sample new objects; the other three are p(y|x) prediction tasks.

<!--
The examinable idea is that sampling new objects is what separates generative from discriminative models. Option C is the only task that demands drawing a new example from p(x), because a backbone that was never in training has to be produced, not scored. Option A is prediction, p(structure|sequence), the AlphaFold2 job. Option B is another discriminative output, a confidence attached to an existing prediction. Option D is classification, p(class|input), again conditional. Students who pick A or D are conflating powerful with generative; the test is always whether the model can hand you something new, and only C can. This distinction is what makes the whole design paradigm possible, and the next slide asks which generative family the protein field actually chose.
-->

---

## 1

![](img/04_generative_design/s11_img03.png)

- VAE and GAN: Two Ways to Learn p(x)
- VAE: encoder squeezes x to a latent z, decoder rebuilds x; trained on reconstruction plus KL
- GAN: a generator forges samples, a discriminator catches fakes; both improve in a game
- To sample, draw z from a simple prior and decode, or push noise through the generator

<!--
Two earlier generative families, drawn so the later comparison with diffusion is concrete. VAE (Kingma and Welling 2014): an encoder maps x to the mean and standard deviation of a Gaussian q(z|x) over a small latent z; one z is sampled (reparameterisation trick: z = mu + sigma times a random normal, so gradients flow); a decoder p(x|z) rebuilds x. The training objective is the evidence lower bound (ELBO): reconstruction term plus a KL term that pulls q(z|x) towards the prior N(0, I). Because the KL term keeps the latent space smooth and filled, you can generate by drawing z from N(0, I) and decoding. Weakness: the reconstruction loss rewards an average over all x that could explain a z, so samples are blurry. GAN (Goodfellow et al. 2014): a generator G turns random noise z into a candidate x; a discriminator D sees real data and G's output and says real or fake. They play a minimax game: D is trained to catch fakes, G is trained to fool D. No likelihood and no encoder are needed, and samples are sharp. Weaknesses: training oscillates and can diverge, and G can settle on a few outputs that fool D (mode collapse), so diversity is lost. Bridge to the next slide: both have a single forward pass from noise to sample; diffusion replaces that with many small denoising steps, which is what buys stable training and diversity.
-->

---

## VAEs and GANs, and Why Diffusion Won Anyway

- VAE: encoder to latent z, decoder back, trained on the ELBO; samples blur
- GAN: generator vs discriminator, sharp samples but mode collapse is fatal
- Diffusion wins on stable training, sample diversity and cheap conditioning

![](img/04_generative_design/s12_img04.webp)

<!--
This slide carries three slides of the longer version, so take it in three passes and let the table summarise. VAEs, Kingma and Welling 2014. Draw the encoder-decoder hourglass: the encoder maps a protein to a distribution over latent codes, the decoder maps a code back to a protein. We would like to maximise log p(x) directly, but that needs an integral over every possible latent, so instead we maximise the evidence lower bound, an expected reconstruction log-likelihood minus a KL divergence pulling the encoder toward a standard Gaussian prior. Name the tension: pure reconstruction gives a memorising autoencoder with a lumpy latent space you cannot sample from, while heavy KL gives a beautifully smooth space that decodes to mush. One detail students hit in code is that you cannot backpropagate through a sampling operation, so the reparameterisation trick writes z as mu plus sigma times a fixed Gaussian draw, moving the randomness off the gradient path. The property that disqualifies VAEs here is that samples of structured data are blurry averages. GANs next: the generator maps noise to a candidate, the discriminator sees real and generated examples and guesses which is which, and the two are trained against each other, so any improvement in one raises the other's loss. Nothing descends monotonically to tell you the run is healthy, and the equilibrium can oscillate or diverge. The second failure is mode collapse, where the generator finds one output family that fools the discriminator and abandons the rest of the distribution; a model that emits the same three-helix bundle forever is useless for design however perfect each sample looks. GANs led image generation for years and protein GANs existed, so be clear the field moved for engineering reasons, not aesthetic ones. Read the table as that engineering decision. The last column matters most today, and the next slide is where it comes from.

Say plainly why blur and collapse disqualify these here: a backbone cannot be a blurry average of two folds, and a model that emits one convincing fold forever is useless for design however perfect each sample looks.
-->

---

## Diffusion: Add Gaussian Noise, Learn the Reverse

![](img/04_generative_design/s13_img05.png)

<!--
Ho, Jain and Abbeel, NeurIPS 2020, denoising diffusion probabilistic models. Draw the forward chain as a row of backbones getting progressively fuzzier: q(x_t given x_t-1) adds a small amount of Gaussian noise governed by a fixed schedule, and after T steps the sample is indistinguishable from noise. Nothing is learned in that direction, and that is the trick, because it manufactures an unlimited supply of paired training data, noisy input and clean target, at every noise level. The network is then trained with a plain regression loss to predict either the noise added at step t or a denoised estimate of x0. Generation runs the chain backwards from pure noise, one small denoising step at a time. Keep the mathematics at the level of noise schedule, denoising loss and iterative refinement; the goal is conceptual fluency, not deriving score matching. Then spend your last two minutes on the property that makes this lecture possible, because it is the reason diffusion took over rather than merely working. The reverse process can be conditioned at inference time. In image models that means a class label or a text prompt. In the protein case it means a fixed structural motif, a fixed target chain, a symmetry operator, or a set of hotspot residues on a surface you care about. Nothing about the trained denoiser changes when you do any of that, which is why one set of RFdiffusion weights supports four quite different jobs and why the whole of Section 3 is configuration rather than architecture. Close on the gap that Section 2 fills. For images the denoiser is a U-Net and the data are pixel intensities on a grid. Protein backbones are not images: they are geometric objects with rotational and translational symmetry, they have no canonical orientation, and their covalent geometry has to survive every one of those fifty steps.

Summary bullets (moved off-slide): Forward process adds a little Gaussian noise per step until data is pure noise
Forward is fixed; only the reverse denoiser is learned, to predict the noise
Generate by starting from noise and iterating the denoiser down to step zero
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**The protein field standardised on diffusion over VAEs and GANs mainly because diffusion offers:**

- **A)** The highest native-sequence recovery of any generative model
- **B)** A single monotonic loss curve that VAEs and GANs both lack
- **C)** A built-in guarantee against blurry averaged structures
- **D)** Stable training, diverse samples and cheap inference-time conditioning

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 2

**The protein field standardised on diffusion over VAEs and GANs mainly because diffusion offers:**

- **A)** The highest native-sequence recovery of any generative model
- **B)** A single monotonic loss curve that VAEs and GANs both lack
- **C)** A built-in guarantee against blurry averaged structures
- **✓ D) Stable training, diverse samples and cheap inference-time conditioning**

> Why: Diffusion's real edge is stable training, sample diversity and conditioning at inference time.

<!--
Option D names the three engineering wins that actually drove adoption, and the last one, inference-time conditioning, is what makes all of Section 3 possible. Option A is a category error: native-sequence recovery is a metric for ProteinMPNN, an inverse-folding tool, not a property of backbone diffusion. Option B is wrong because a VAE does have a trainable loss, the ELBO; it is the GAN that lacks a trustworthy loss curve, so the claim that both lack one is false. Option C overstates the case: diffusion tends to avoid blur, but there is no built-in guarantee, and framing it as a guarantee is the trap. Keep the trio in D, because the conditioning point is the bridge into representing backbones as frames.
-->

---

<!-- _class: lead -->

## Section 2 of 5 · Diffusion on protein backbones

*6 slides · 2 quick checks*

---

## Backbones as Rigid Frames, Not Raw Coordinates

![](img/04_generative_design/s17_img06.webp)

<!--
Call back to AlphaFold2's structure module from Week 2, because this is the same object. Each residue gets a local rigid-body frame: a translation for the Ca position and a rotation describing how the N-Ca-C triangle is oriented. The backbone is then an ordered set of N such frames, and ideal covalent geometry sits inside each frame rather than being something the model must reproduce. The consequence for generation is the point: whatever the model does with positions and orientations, bond lengths and angles stay plausible, and chirality is respected because frames are proper rotations. Now put the contrast to the class, because we will not come back to it: what breaks if you flatten the backbone into one vector of xyz and run image diffusion on it? Three things. Bond geometry must be relearned at every step, so bonds stretch and the chain tears. Chirality is unprotected, so mirror-image residues and self-crossing chains appear. And with no canonical orientation the network spends capacity discovering that a rotated protein is the same protein. Frames, SO(3) noise on the rotations, and an equivariant denoiser built on a pretrained structure network remove all three, and those are the next three slides. One thing to say explicitly since students ask: side chains are not in this representation at all. A frame gives you backbone atoms and nothing else, which is exactly why a sequence design step has to follow, and that is Section 4.

Summary bullets (moved off-slide): One rigid frame per residue: a Ca translation plus an N-Ca-C rotation
Same representation AlphaFold2 uses; ideal bond geometry cannot drift
Flatten to raw xyz instead and geometry, chirality, orientation are relearned
-->

---

## 2

![](img/04_generative_design/s18_img07.png)

- SO(3) and SE(3) in Plain Words
- SO(3): all rotations of 3D space; three numbers (axis and angle) fix one
- SE(3): rotation plus translation, every rigid motion; six numbers fix one
- A residue frame is one SE(3) element, so a backbone of L residues is L of them

<!--
SO(3) and SE(3) in plain words. SO(3), the special orthogonal group in 3D, is the set of all rotations of space about the origin. As matrices these are the 3x3 real matrices R with R transpose times R equal to the identity (orthogonal: lengths and angles are preserved) and determinant +1 (special: no mirror reflections, which matters because proteins are chiral). Three numbers fix a rotation, for example an axis and an angle, so SO(3) is a 3-dimensional space. Rotations do not commute: rotating about x then y differs from y then x. SE(3), the special Euclidean group, is the set of all rigid motions: a rotation R followed by a translation t, acting on a point as x goes to R x + t. Six numbers fix one (3 + 3). Composing two motions gives (R2 R1, R2 t1 + t2); the inverse is (R transpose, minus R transpose t). Rigid motions keep all distances, so they are exactly the moves that do not deform a molecule. Residue frame: for each residue take the Calpha as origin and build orthonormal axes from the N, Calpha and C atoms (Gram-Schmidt); the result is one SE(3) element. A backbone of L residues is therefore L SE(3) elements, 6L numbers, with ideal bond lengths and angles baked into the local geometry. This is the representation AlphaFold2's structure module updates and RFdiffusion diffuses. Applying one global SE(3) element to every frame moves the whole protein without changing its shape, which is the symmetry behind the equivariance slide that follows. Left figure: grey dashed axes are the original frame, plum axes are the same frame after a rotation R. Right figure: the plum frame has been rotated and moved by t. Schematic, not real protein data.
-->

---

## 2

![](img/04_generative_design/s19_img08.png)

- Why Rotations Are Curved, and Why Noise Cares
- Translations live in flat 3D space, so plain Gaussian noise works as in image diffusion
- Rotation matrices form a curved space: noise on the entries leaves SO(3)
- Fix: step in a tangent (axis-angle) vector, then wrap back; RFdiffusion uses IGSO(3)

<!--
Why the geometry of SO(3) matters for diffusion noise. Translations live in ordinary flat 3D space R^3, so the image-diffusion recipe applies unchanged: add Gaussian noise. Rotations do not live in a flat space: SO(3) is curved (topologically, a 3-sphere with opposite points identified). Add Gaussian noise to the nine matrix entries and the result is no longer a rotation matrix (not orthogonal, wrong determinant), so you have left the space. Even in the 2D analogue, angles wrap: 359 degrees and 1 degree are neighbours, so a plain Gaussian on the angle is not well defined on the circle. Fix: work in the tangent space at the current rotation, where a small rotation is an ordinary 3-vector (axis times angle), take a Gaussian step there, and map back onto SO(3) with the exponential map. The resulting distribution on SO(3) is the isotropic Gaussian on SO(3), IGSO(3), which is the rotation noise used by RFdiffusion (following FrameDiff and related work); translations get ordinary Gaussian noise. Together this is diffusion on SE(3) frames. This is the reasoning behind Quick Check 3 two slides later. Figure: the circle stands in for SO(3) because a curved space is easier to draw in 2D; the orange point is the noisy step in the tangent line and the second orange point is where it lands after wrapping back. Schematic only.
-->

---

## Noise Lives on SE(3), Not on Pixel Intensities

![](img/04_generative_design/s20_img09.png)

<!--
Here is the one place where the protein case genuinely differs from image diffusion mathematically. The translation half is identical to what Ho and colleagues wrote down: scale the current value slightly, add a little Gaussian noise, repeat. The rotation half is not, because rotations live on a curved space. Adding Gaussian noise to the nine entries of a rotation matrix gives you something that is not a rotation at all, and renormalising it afterwards is not the same distribution. So rotation noise is defined as a diffusion on SO(3), which stays on the manifold, while translations use the standard Gaussian kernel, both driven by the same schedule beta_t. Students do not need the SO(3) density for the workshop, but they do need the idea, and it generalises well beyond proteins: the noise process has to respect the space the data lives in. Two questions that reliably come up. Why not diffuse dihedral angles instead, which are just numbers? Because small local angle errors compound into large global displacements, so a frame representation controls the error you actually care about, which is where atoms end up in space. And what does the schedule look like in practice? Small variance per step, increasing toward the end, chosen so that after T steps the marginal really is close to the noise distribution you sample from at inference; if the schedule and the sampler disagree about that, generation starts from a distribution the network never trained on and you get nonsense out of an otherwise healthy model.

Both halves are driven by the same noise schedule, so it is one schedule running two different noise kernels, a Gaussian for translations and an SO(3) diffusion for rotations.

Summary bullets (moved off-slide): SE(3) is the group of rigid motions: rotations plus translations
Translations take ordinary Gaussian noise, exactly as in image diffusion
Rotations diffuse on SO(3), where a Gaussian is not even defined
-->

---

## Quick Check 3 — Vote (A · B · C · D)

**Why can't you diffuse a backbone by simply adding Gaussian noise to its rotation matrices?**

- **A)** Rotations live on SO(3), where a Gaussian is not even defined
- **B)** Gaussian noise would stretch the peptide bond lengths
- **C)** Rotation matrices have too many entries to noise efficiently
- **D)** Translations and rotations must share one noise kernel

<!--
QUICK CHECK 3 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 3

**Why can't you diffuse a backbone by simply adding Gaussian noise to its rotation matrices?**

- **✓ A) Rotations live on SO(3), where a Gaussian is not even defined**
- **B)** Gaussian noise would stretch the peptide bond lengths
- **C)** Rotation matrices have too many entries to noise efficiently
- **D)** Translations and rotations must share one noise kernel

> Why: Rotations lie on the curved manifold SO(3); a Gaussian there is undefined, so use SO(3) diffusion.

<!--
Option A is the crux of the slide: rotations form the curved group SO(3), and adding Gaussian noise to the nine matrix entries gives you something that is not a rotation, while renormalising it is not the same distribution, so you diffuse on the manifold instead. Option B confuses the frame representation with the failure of flattening to raw xyz; bond lengths sit safely inside each frame and are not what breaks here. Option C is a red herring about efficiency, not correctness. Option D inverts the truth: translations and rotations use different kernels driven by one shared schedule, so forcing a single kernel is exactly what you must not do. The noise process must respect the space the data lives in, which is the lesson that carries into the equivariance slide next.
-->

---

## Equivariance Checked by Hand: Rotate and Re-Predict

- Proteins have no canonical orientation; the model must not care where input sits
- Equivariance: rotate and translate the input, and the output moves identically
- Build it into the architecture, or waste data and capacity learning it

![](img/04_generative_design/s23_img10.webp)

<!--
Run this as a thought experiment the class can check in code later. Take a noised backbone, denoise it, and record the answer. Now rotate the entire input by 90 degrees about z and translate it by an arbitrary vector, and denoise again. If the network is equivariant, the new answer is the old answer moved by the same rigid motion, and after undoing the motion the two superpose with RMSD exactly zero. A non-equivariant network gives two different structures, which is absurd, because the two inputs are the same protein described in different coordinate systems. The point is where that property comes from. You could try to learn it by augmenting your training set with every rotation, which burns data and capacity and only ever gets you approximate invariance. Or you can build it into the operations, which is what AlphaFold2 and RoseTTAFold do with frame-aligned and SE(3)-equivariant updates, and which RFdiffusion inherits for free. There is a second symmetry worth naming: in symmetric assemblies the model must also be insensitive to how you relabel residue indices between identical chains. Two practical remarks. First, this is the cheapest sanity check you can run on any structural model you did not write yourself, including ones you download next year, so remember the recipe. Second, do not confuse equivariance with invariance: the confidence score a predictor emits should be invariant, unchanged by rotation, whereas coordinates must be equivariant, moving with the input.

In symmetric contexts you also need invariance to relabelling residue indices between identical chains, and do not confuse equivariance with invariance: coordinates move with the input, a confidence score should not.
-->

---

## RoseTTAFold Reused: Fine-Tune, Do Not Rebuild

- RFdiffusion fine-tunes pretrained RoseTTAFold as the denoiser
- The network already knows what real protein geometry looks like
- Far less data and compute than an image-scale model from scratch
- Transfer learning is the reusable lesson; you saw it with ESM
- The denoiser is a structure-prediction network fine-tuned to denoise frames

![](img/04_generative_design/s24_img11.webp)

<!--
This is one of the most important practical lessons in Watson et al. 2023, and it is not a mathematical one. The authors did not design a new generative architecture. They took RoseTTAFold, an already extremely well-trained structure-prediction network with three coupled tracks over sequence, residue pairs and 3D frames, and fine-tuned it to map a noised backbone at step t to a denoised structure. Because the initialisation already encodes what realistic protein geometry looks like, secondary structure, packing, loop closure, the fine-tuning needed dramatically less data and compute than training a comparable generative model from scratch, and the outputs were physically plausible from early on. Say plainly what the consequence is: iterating this denoiser from random noise produces novel, physically plausible topologies never seen in training. That is what de novo means here, not a new sequence on a known fold but potentially a new fold. Remember the reuse pattern, because it is the whole of Module 2 in one sentence: you met it in Week 3 when pretrained ESM representations did work they were never explicitly trained for, and you meet it again here. One honest caveat before we move on, since the rest of this lecture is the conditioning interface rather than the internals. Because the denoiser is a folding network, its inductive biases are the PDB's inductive biases: it is happiest producing idealised, well-packed, helix-rich domains, and comparatively reluctant to produce long disordered segments or unusual topologies. That shows up as a systematic bias in what your design campaign proposes, and no amount of conditioning removes it.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**RFdiffusion represents backbones as per-residue rigid frames and fine-tunes RoseTTAFold. What does this buy?**

- **A)** Side-chain identities are generated along with the backbone
- **B)** Training then needs no protein structures at all
- **C)** Bond geometry stays valid, and pretraining cuts data and compute
- **D)** Outputs are guaranteed to match a known natural fold

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 4

**RFdiffusion represents backbones as per-residue rigid frames and fine-tunes RoseTTAFold. What does this buy?**

- **A)** Side-chain identities are generated along with the backbone
- **B)** Training then needs no protein structures at all
- **✓ C) Bond geometry stays valid, and pretraining cuts data and compute**
- **D)** Outputs are guaranteed to match a known natural fold

> Why: Frames keep bond geometry valid, and reusing pretrained RoseTTAFold slashes the data and compute needed.

<!--
Option C captures both design choices at once: rigid frames carry ideal covalent geometry so bonds cannot drift, and starting from a network that already knows real protein geometry means far less data and compute than training an image-scale model from scratch. Option A is false because a frame gives backbone atoms only, which is precisely why a sequence-design step must follow in Section 4. Option B overshoots: RoseTTAFold was itself trained on the PDB, so structures are very much involved, just not repeated from zero. Option D confuses de novo generation with reproduction; iterating the denoiser can produce genuinely novel topologies, so a guaranteed match to a known fold is exactly what it does not promise. This transfer-learning move is the reusable lesson of the module, and it leads into how you steer the frozen model.
-->

---

<!-- _class: lead -->

## Section 3 of 5 · RFdiffusion: conditioning, and what each mode delivers

*5 slides · 2 quick checks*

---

## The Inference Loop: About 50 Steps From Pure Noise

- Start from random frames, or a partially noised known structure
- Apply the denoiser, step down the noise, repeat: about 50 steps
- Final output is one backbone: coordinates only, no sequence yet

![](img/04_generative_design/s28_img12.webp)

<!--
Draw the loop explicitly on the board: x_T, pure noise, into the denoiser, out comes x_T-1, and so on down to x_0, the final backbone. Around 50 steps is the usual inference setting, which is worth remarking on, because image diffusion models often use hundreds or thousands. Watch what happens along a trajectory: the overall topology, how many helices and how they pack, is essentially decided in the first third of the run, and the remaining steps refine loops, close the chain and tidy packing. Two practical consequences. If you dislike a topology, do not run more steps, change the seed. And every run is independent, so a design campaign is embarrassingly parallel: launch a hundred trajectories with a hundred seeds and get a hundred distinct hypotheses. One implementation detail worth stating here because it confuses people reading the code, and because it is a useful debugging tool. Many diffusion models predict epsilon, the noise added at step t, and subtract a scaled version of it. RFdiffusion instead predicts x0-hat, a complete estimate of the finished backbone, at every step, and then partially re-noises that estimate to get the input for the next step, which is exactly what a structure-prediction network is already good at: given partial and noisy information, output a whole structure. It also means you can dump x0-hat at any step and see what the model currently thinks the answer is. Early estimates are vague, roughly the right number of helices in roughly the right places; by step 15 or so the topology is locked and later estimates barely change. If a trajectory's x0 estimates never settle, that seed is not going to give you a clean backbone. Finally, say clearly what comes out: N, Ca, C and O coordinates and nothing else. No sequence, no side chains. Section 4 is about fixing that.

Fifty steps is far fewer than the hundreds or thousands used in image diffusion, and every run is independent, so a design campaign is embarrassingly parallel: a hundred seeds give a hundred distinct hypotheses.
-->

---

## Contig Maps: Fixed, Rebuilt or Newly Built

- The contig map is a string declaring what happens to each residue range
- Fixed ranges copy an input PDB; a range like 50-75 builds a new chain
- It is all inference configuration; the weights never change

![](img/04_generative_design/s29_img13.webp)

<!--
Walk this command line token by token, because you will read a version of it in the shipped log this afternoon and you will write one yourself if you take the extension. The input PDB is the reference structure your team committed to in Week 2, the one file the whole project inherits. The contigs string is the grammar that matters. A1-120 means take chain A residues 1 to 120 from that file and hold them fixed. The /0 marks a chain break. And 50-75 means build a brand new chain whose length is sampled in that range independently for each design, which is why your six backbones this afternoon are not all the same length. The hotspot residues are specific target surface positions, in the numbering of that same cleaned PDB, coming from the residues you nominated in Week 3. Get the numbering wrong and you will silently bias the design toward the wrong patch, so always re-read the residue numbers out of the file you actually pass in, never out of UniProt. num_designs is how many independent trajectories to run and T is the number of diffusion steps. For motif scaffolding the contigs string instead interleaves fixed motif segments with new segments, for example a discontiguous active site pinned in place with 20 to 40 new residues between the pieces, and you can force a chain break or leave the model to choose. Say the unifying thing once more, because it is the examinable point of this section: nothing here retrains anything. It is all configuration on one frozen set of fine-tuned weights.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**In an RFdiffusion contig map, what does a bare token like 50-75 specify?**

- **A)** Residues 50 to 75 copied unchanged from the input PDB
- **B)** A new chain whose length is sampled between 50 and 75 per design
- **C)** Fifty to seventy-five diffusion steps for this segment
- **D)** Hotspot residues 50 through 75 on the target surface

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 5

**In an RFdiffusion contig map, what does a bare token like 50-75 specify?**

- **A)** Residues 50 to 75 copied unchanged from the input PDB
- **✓ B) A new chain whose length is sampled between 50 and 75 per design**
- **C)** Fifty to seventy-five diffusion steps for this segment
- **D)** Hotspot residues 50 through 75 on the target surface

> Why: A bare numeric range builds a fresh chain of that sampled length; a fixed range names its chain, e.g. A1-120.

<!--
Option B is correct: a numeric range with no chain letter tells RFdiffusion to build a brand new chain whose length is drawn from that interval independently per design, which is why the six workshop backbones are not all the same length. Option A describes a fixed range, but those carry a chain letter such as A1-120; the missing letter is the whole tell. Option C invents a meaning; the number of diffusion steps is set separately by the T argument, not in the contig string. Option D confuses contigs with the hotspot specification, which lists target surface residues in the numbering of the cleaned PDB. Reading the contig grammar correctly matters because a numbering slip silently biases the design, and the next slide widens this into the four conditioning modes.
-->

---

## Four Conditioning Modes, One Frozen Denoiser

![](img/04_generative_design/s32_img14.png)

<!--
Take each branch in turn and say exactly what is fixed. Motif scaffolding fixes a small set of coordinates from an input PDB, possibly discontiguous, and diffuses everything else; this is how catalytic geometry and viral epitopes get transplanted onto new scaffolds. Binder design fixes the entire target chain and supplies hotspot residues that bias where the new chain lands, without dictating what fold it adopts. Symmetric design applies the same denoising update simultaneously to several copies of a chain related by a specified point group, Cn, Dn and so on, so the output is an exact symmetric assembly rather than something approximately symmetric: that is the route to nanoparticles and novel oligomers. Partial diffusion noises an existing design only part of the way up the schedule and denoises again, which explores nearby backbones and is the right tool for diversifying a promising scaffold instead of starting over. Stress the unifying point once more: none of these retrain the network, which is why one model supports so many jobs, and it is also why the sensible question to ask of a new design paper is not how big is the model but what can you condition it on. If anyone asks about combining modes, yes, symmetric motif scaffolding is a standard combination for nanoparticle antigen display, and partial diffusion composes with all three. The next two slides take the branches in the order that matters for you: binder design, which you spend the afternoon on, then motif scaffolding and symmetry together.

Summary bullets (moved off-slide): Motif scaffolding: pin a discontiguous motif and build new scaffold around it
Binder design: fix the target chain, bias a new chain toward chosen hotspots
Symmetric ties copies under Cn/Dn; partial diffusion diversifies a design
-->

---

## Binder Design: Fixed Target Plus Hotspot Residues

- Target structure is held fixed all trajectory: context, not output
- Hotspots are target surface residues you choose, from Week 3 picks
- Hotspots bias where the new chain packs; they do not dictate its fold
- This is the mode behind the backbones you judge this afternoon
- Binder mode: fixed target, chosen hotspots, freshly generated binder chain

![](img/04_generative_design/s33_img15.webp)

<!--
This is the mode that produced your workshop inputs, so be concrete about what each ingredient does. The target is context: its coordinates never move, and the denoiser sees them at every step. The hotspots are a small set of target surface residues, typically three to six, that you nominate as the patch you want covered, and internally they bias generation so the new chain packs against that region. They are a bias, not a constraint: RFdiffusion decides the binder's topology itself, and different seeds will cover the same hotspots with quite different folds. Choose hotspots that are genuinely exposed, spatially clustered and ideally functionally meaningful, which is exactly what your Week 3 residue nomination produced. Bad hotspot choices are the single most common reason a binder campaign produces nothing: a buried residue, or three scattered residues on opposite faces, gives the model an impossible brief, and step 1 of the workshop is checking the shipped hotspot set for exactly those two failures. Now the results, because this is where the mode earns its lecture time. Watson et al. 2023, Nature 620, pages 1089 to 1100, report experimentally validated de novo binders against a range of unrelated targets, cell-surface receptors, viral glycoproteins and cytokines, with no homology to any natural binding protein and, for some hits, picomolar to nanomolar affinity after minimal optimisation. Several of those targets had no known binder at all beforehand, so this was not reproducing a known antibody in a new fold, and the older route was to immunise an animal or screen a huge display library over months. You do not need the affinity numbers memorised, but do remember that these are wet-lab results and not benchmark scores. And be equally honest about status: what comes out of the run is a hypothesis, not a validated binder, which is why Section 4 exists.

Watson et al. 2023 report experimentally validated de novo binders against unrelated targets, some at picomolar to nanomolar affinity, but remember what comes out of a run is a hypothesis, not a validated binder.
-->

---

## Motif Scaffolding and Symmetry: The Other Two Modes

- Motif scaffolding pins the geometry that does the chemistry, rebuilds the rest
- Symmetric mode ties copies to one update, so a C3 trimer is exactly C3
- Geometry is necessary but not sufficient; designed enzymes need evolution

![](img/04_generative_design/s34_img16.webp)

<!--
Two application families in one slide, because the workshop designs a binder and these are the modes you will meet in the literature rather than in the lab today. Motif scaffolding put to work is enzyme and functional-site design. You take the geometry that does the chemistry, a catalytic triad such as Ser-His-Asp, or a metal-coordinating set of histidines and cysteines, and you pin those coordinates in the contig map. RFdiffusion then builds a fresh scaffold presenting them in the same relative arrangement, and the scaffold can be chosen to be more thermostable, more soluble or easier to express than the natural enzyme that carried the site. Two warnings. Fix the same positions in ProteinMPNN, because it will happily redesign your catalytic serine into a leucine if you let it. And geometric fidelity is necessary but not sufficient for catalysis: the second shell, electrostatics and substrate access all matter, which is why designed enzymes still typically show turnover well below natural ones and need directed evolution afterwards. Symmetry next. The same denoising update is applied simultaneously to several copies of one chain related by a point-group operator, and because the symmetry is imposed on the update rather than encouraged by a loss, the output is exactly symmetric: a C3 trimer is a genuine C3 trimer. Compose those subunits and you get cages, and the reason people care is vaccine design, because displaying many copies of an antigen on a nanoparticle crosslinks B-cell receptors and gives a stronger immune response than the same antigen in solution. Push the symmetry into helical or planar arrangements and you get filaments and 2D arrays for biomaterials. Note that the two modes compose: pin the epitope, impose the symmetry, design the rest. If you want to try either, both are one configuration change away and both are in this week's extension challenge.

A designed scaffold can be more soluble or thermostable than the natural host, and symmetric cages that display an antigen many times over are a real immunogen strategy for vaccines.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**A team wants binders, a symmetric cage and a scaffolded active site from RFdiffusion. How many trainings do they need?**

- **A)** None: every mode is inference-time configuration of frozen weights
- **B)** One training per conditioning mode, so three in total
- **C)** One, but only if the modes are never combined
- **D)** Two: generation and symmetry are trained separately

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 6

**A team wants binders, a symmetric cage and a scaffolded active site from RFdiffusion. How many trainings do they need?**

- **✓ A) None: every mode is inference-time configuration of frozen weights**
- **B)** One training per conditioning mode, so three in total
- **C)** One, but only if the modes are never combined
- **D)** Two: generation and symmetry are trained separately

> Why: All conditioning is inference-time; one frozen set of fine-tuned weights serves every mode, even combined.

<!--
Option A is the examinable point of the section: motif scaffolding, binder design, symmetry and partial diffusion are all inference-time configuration of one frozen set of weights, so no retraining is needed and the modes even compose, as in symmetric motif scaffolding for nanocages. Options B and D both assume that a new capability requires new weights, which is the exact misconception the section exists to dislodge; conditioning changes what the denoiser is told, not what it has learned. Option C smuggles the same error back in by claiming combination forces retraining, when in fact combining modes is a standard trick. The right question of any new design tool is therefore not how big is the model but what can you condition it on, which sets up why the output still needs a sequence.
-->

---

<!-- _class: lead -->

## Section 4 of 5 · The design-to-validation loop and self-consistency

*9 slides · 2 quick checks*

---

## RFdiffusion Gives Backbone Only: No Sequence

- Output is N, Ca, C, O coordinates: no side chains, no amino-acid identities
- A backbone is a shape hypothesis; many sequences might realise it, or none
- Hence inverse folding, the reverse of the Week 2 problem

![](img/04_generative_design/s38_img17.webp)

<!--
Open a design PDB in PyMOL on screen if you can. It looks like a protein, it has secondary structure, and the residues are all labelled GLY or ALA placeholders, because there is no sequence. That is the gap this section closes: between having a nice-looking backbone and having something you would consider ordering as a gene. Note the pleasing symmetry with Week 2. There we had a sequence and wanted the structure, which is folding. Here we have the structure and want a sequence, which is inverse folding. Inverse folding is in one sense easier, because many different sequences can fold to nearly the same backbone, so there are many acceptable answers rather than one. In another sense it is harsher: pick badly and the sequence folds into something else entirely, or does not fold at all, and you will not find out until the refold check or, worse, the wet lab. Two practical notes. First, this is why the file you shortlist in the workshop is a shape and nothing more, and why a beautiful backbone with a poor sequence is worth nothing. Second, the placeholder residue names are a real trap in scripts: if you compute a hydrophobicity or a charge on an RFdiffusion output you will get the composition of poly-glycine, which tells you precisely nothing.

You cannot order a gene for a backbone, so a sequence has to be assigned, and beware the placeholder residue names: computing charge or hydrophobicity on the raw output just gives you poly-glycine.
-->

---

## ProteinMPNN: Inverse Folding on a Residue Graph

- Graph net over residues: nodes residues, edges spatial neighbours
- Given the fixed backbone, predicts the amino acid at each position
- Far higher experimental success than physics-based Rosetta design
- Fast: seconds per sequence; temperature trades diversity vs confidence
- ProteinMPNN: message passing over a residue graph, amino acids out per position

![](img/04_generative_design/s39_img18.webp)

<!--
Dauparas et al., Science 2022, volume 378, pages 49 to 56. ProteinMPNN encodes the backbone as a graph, nodes for residues and edges to nearby residues carrying distances and relative orientations, runs message passing, and decodes an amino-acid distribution at each position. Two reasons it displaced Rosetta fixed-backbone design almost overnight. Accuracy: native sequence recovery roughly 50 percent versus about 33 percent for Rosetta on the same benchmarks and, far more importantly, much higher rates of designs that actually express, fold and function. And speed: seconds per sequence on a GPU rather than hours of Monte Carlo, which turns the workflow from picking one answer into sampling a population, typically eight sequences per backbone at temperature 0.1 for conservative sequences and higher when you want diversity. It handles multi-chain inputs and lets you fix positions, which matters when you scaffold a motif and must not redesign the catalytic residues. Two things to place around it. First, the tool landscape, because you will meet new names constantly and the examinable skill is sorting rather than recall. There are three jobs: backbone generation from noise, which is RFdiffusion, RFdiffusion2, Chroma and the Genie flow-matching family; inverse folding of a fixed backbone, which is ProteinMPNN, LigandMPNN, ESM-IF1 and PiFold; and sequence-space generation that never sees a structure, which is ProtGPT2, ProGen2 and EvoDiff. Given a tool released next year, place it in a box and you know what it can and cannot do. Second, the failure mode of this particular tool: ProteinMPNN's graph holds protein atoms only, so a haem, an NAD, a zinc or the small molecule you will dock in Week 5 is stripped, and it designs the pocket lining as though the cavity were empty, which means hydrophobic packing where you needed a hydrogen-bond donor. LigandMPNN adds those atoms as graph nodes; use it if you ever redesign a ligand-binding pocket. Plain ProteinMPNN is correct for our protein-protein binder.

Native-sequence recovery is roughly 50 percent versus about 33 percent for Rosetta, and it lets you fix positions, which matters when you scaffold a motif and must not redesign catalytic residues.
-->

---

## Design-Build-Test In Silico, Cheapest Filter First

![](img/04_generative_design/s40_img19.png)

<!--
This three-stage loop, generate backbone, design sequence, validate by re-prediction, is the de facto standard in published RFdiffusion work: design, build and test run in silico before anything is ordered. RFdiffusion gives N backbones, ProteinMPNN gives several sequences each, and every sequence is refolded independently with AlphaFold2 through ColabFold, Mirdita et al., Nature Methods 2022. Say why that check is not circular, because it is the intellectual core of the section: AlphaFold2 never trained on RFdiffusion outputs and never sees the designed backbone, only the sequence, so agreement is genuine evidence from an independent judge and disagreement means reject. Then put costs on the stages, because the ordering of the funnel is an economic argument. Cheap geometric filters come first, radius of gyration, secondary-structure content, clashes with the target, because they cost milliseconds. One AF2 monomer prediction is minutes on a GPU. AF2-Multimer on target plus binder is notably slower, and it is the one that says whether a binder docks rather than merely folds, so it goes late. Gene synthesis and assays cost money and weeks, so they go last. Hence the shape on screen: a thousand backbones, cheap filters, eight sequences each for the survivors, monomer refolds, a few dozen complexes, eight genes. Expect mostly rejects. When someone reports that 90 percent of their designs failed self-consistency, the process is working exactly as intended, and the only thing that matters is how many candidates you can afford to generate. That is also why the workshop ships the outputs of a batch rather than running one: the waiting is not the lesson, the filtering is.

The funnel is an economic argument: thousands of sequences generated, tens predicted as complexes, a handful ever ordered, and expecting mostly rejects is the process working as intended.

Summary bullets (moved off-slide): Loop: generate backbone, design sequences, refold each, score, filter
AF2 sees only the sequence, never the backbone: agreement is orthogonal
Order filters by cost: geometry, monomer refold, complex, then the wet lab
-->

---

## Quick Check 7 — Vote (A · B · C · D)

**Why is refolding a designed sequence with AlphaFold2 a genuine, non-circular check on the design?**

- **A)** AF2 was trained on RFdiffusion outputs, so it favours good designs
- **B)** AF2 and RFdiffusion share weights, so they agree when correct
- **C)** AF2 scores binding affinity directly, unlike the design step
- **D)** AF2 sees only the sequence, never the designed backbone

<!--
QUICK CHECK 7 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 7

**Why is refolding a designed sequence with AlphaFold2 a genuine, non-circular check on the design?**

- **A)** AF2 was trained on RFdiffusion outputs, so it favours good designs
- **B)** AF2 and RFdiffusion share weights, so they agree when correct
- **C)** AF2 scores binding affinity directly, unlike the design step
- **✓ D) AF2 sees only the sequence, never the designed backbone**

> Why: AF2 never sees the designed backbone and never trained on these designs, so agreement is independent evidence.

<!--
Option D is why the loop is not circular: AF2 receives only the sequence, has never seen the RFdiffusion backbone, and never trained on these designs, so when its refold lands on the shape you asked for, that agreement is real evidence from an independent judge, and disagreement is a reject. Option A is false and would destroy the independence; AF2 did not train on these outputs. Option B invents shared weights, which again would make the check circular rather than valid. Option C is a different error: AF2 monomer prediction does not score binding at all; that needs AF2-Multimer on the complex, which comes later in the funnel. Independence is the intellectual core of the section, and the very next slide shows how to read the two numbers the check produces.
-->

---

## Reading One Design's Scorecard

- scRMSD: backbone RMSD between the design and the AF2 refold of its sequence
- pLDDT: AF2's per-residue confidence; below 70, do not trust that region
- For the complex use AF2-Multimer: ipTM, interface PAE, contact counts

![](img/04_generative_design/s43_img20.webp)

<!--
Keep these four straight, because students routinely conflate them, and because this is the slide the workshop's decision step runs on. scRMSD compares two structures, your design and the AF2 refold of its sequence, and answers does the sequence fold to the shape I asked for; under 2 Angstroms is the common threshold. pLDDT is AF2's confidence in its own prediction and answers is this prediction trustworthy at all; a mean above 80 is good, below 70 is a warning, and it is the same metric with the same bands you learned to read in Week 2. Those two are independent and you need both, which is what the next slide's checkpoint exploits. For a binder, monomer metrics are not enough, because a design can fold perfectly and still not sit on the target. So predict the complex with AlphaFold2-Multimer and read ipTM and the cross-chain PAE, then count the actual interface contacts in the predicted complex. Two rules to state out loud. First, quote thresholds with the number of designs behind them: one design at scRMSD 1.9 Angstroms is not the same evidence as forty designs whose median is 1.9. Second, in this course a protein binder is evaluated by the predicted complex plus interface contacts, never by small-molecule docking scores. Docking is Week 5 and it is for ligands, not for protein-protein designs, and a docking score on a designed binder is one of the commonest things to see done wrongly in a report.

These are four numbers answering four different questions, and a design has to pass all of them; a protein binder is judged by the predicted complex and interface contacts, never by a small-molecule docking score.
-->

---

## Quick Check 8 — Vote (A · B · C · D)

**A design refolds with mean pLDDT 92 but scRMSD 6.5 A to the RFdiffusion backbone it was designed for. What do you conclude?**

- **A)** ProteinMPNN failed outright; raising temperature will fix it
- **B)** It folds confidently but to a different structure, so reject it
- **C)** AF2 never saw such backbones so it is unreliable; keep the design
- **D)** Nothing is wrong; pLDDT above 90 is enough to order the gene

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 8

**A design refolds with mean pLDDT 92 but scRMSD 6.5 A to the RFdiffusion backbone it was designed for. What do you conclude?**

- **A)** ProteinMPNN failed outright; raising temperature will fix it
- **✓ B) It folds confidently but to a different structure, so reject it**
- **C)** AF2 never saw such backbones so it is unreliable; keep the design
- **D)** Nothing is wrong; pLDDT above 90 is enough to order the gene

> Why: High pLDDT means AF2 is confident, but 6.5 A scRMSD means it is confident about the wrong shape; reject.

<!--
Option B is correct: pLDDT and scRMSD are independent, and here AF2 is confidently predicting a well-folded protein that is simply not the one you designed, so the design fails self-consistency and you discard it however pretty the confidence. Option A is wrong in mechanism, because raising sampling temperature increases diversity and usually lowers confidence rather than fixing agreement, though resampling more sequences at low temperature is a reasonable next move. Option C inverts the value of AF2's independence: never having seen these backbones is exactly what makes the disagreement informative, not a reason to ignore it. Option D is the headline mistake the slide exists to prevent, treating confidence as if it were agreement. Keep the two numbers separate, because the next slide puts real costs on the whole filtering funnel.
-->

---

## In-Silico Pass Rates Are Not Wet-Lab Success

- Five hurdles: plausible backbone, sequence fits, refold agrees, express, bind
- In-silico metrics cover the first three; the last two need a bench
- Pass rate and wet-lab success differ by roughly an order of magnitude

![](img/04_generative_design/s46_img21.png)

<!--
Treat a design as having to clear five hurdles in series. The backbone must be physically plausible, which RFdiffusion is good at. The sequence must be compatible with it, which ProteinMPNN is good at. An independent predictor must agree, which is what scRMSD and pLDDT measure. Then it must express and stay soluble, and finally it must bind. Multiply the conditionals and the tail is thin, which is why campaigns test tens of candidates rather than one. Notice where measurement stops: only the first three bars are visible before you spend money, and the gap between in-silico pass rate and bench success is roughly an order of magnitude. Name the failures the filters cannot see. Expression fails for codon, toxicity or folding-kinetics reasons. A design can fold as predicted and aggregate at working concentration. A binder can be right in shape and lose to entropy or desolvation. The converse happens too, and a marginal design sometimes works. So write up ranked hypotheses: my top design has scRMSD 0.9 Angstroms and ipTM 0.72 and is the one I would test first, not I designed a binder. Two honest codas. First, the recipe we teach is the 2023 one, and the field has moved: BindCraft, Pacesa et al. 2025, hallucinates binders by backpropagating through AlphaFold2 against an interface-confidence loss and reports experimental hit rates far above the sub-percent rates typical of RFdiffusion campaigns, and BoltzDesign1 does the same on top of Boltz-1, an open AlphaFold3-class co-folding model. We keep the RFdiffusion route because every stage leaves a separate artefact you can inspect and criticise, a backbone, a sequence, a refold, and because an end-to-end differentiable objective is much harder to debug when it fails and can drift into sequences that fool the predictor rather than fold. Second, that thin tail is exactly what makes the next section necessary: the same pipeline, pointed elsewhere, is what the biosecurity community worries about.

The invisible failures are codon and toxicity effects, aggregation at working concentration and interface entropy, so report a design as a ranked hypothesis, never as a working protein.
-->

---

## 4

![](img/04_generative_design/s47_img22.png)

- BindCraft: Hallucinate the Binder Through AlphaFold2
- Open-source, hallucinates a binder by backpropagating through AlphaFold2 (Pacesa 2025)
- ProteinMPNN re-sequences core and surface; AF2 re-predicts and filters the complex
- Authors' guide: ~100 trajectories for an easy target, 1,000–10,000 for a hard one

<!--
BindCraft (Pacesa et al., Nature 2025; Correia lab, EPFL) is an open-source, automated pipeline for de novo binder design against a given target. Pipeline as documented on the project's GitHub wiki: (1) Hallucination: the binder sequence is optimised by backpropagating a composite loss through the AlphaFold2 multimer network in single-sequence (MSA-free) mode; the sequence is first relaxed (soft) and then converted to one-hot so that it converges to a real sequence; each step randomly switches among the five AF2-multimer models. Loss terms include hotspot contacts, backbone distance restraints, globularity and folding terms; a negative helicity loss is used for the beta-sheet settings (exact terms and weights are in the paper's Methods and were not checked). (2) ProteinMPNN redesigns core and surface composition; default is the soluble-protein weights and the hallucinated interface is kept fixed (interface redesign only with the _mpnn settings files). (3) The redesigned binder is re-predicted with the AlphaFold2 monomer model in complex with the target; the binder alone is also re-predicted to check that it folds without the target (Binder_RMSD filter). (4) Filters: pLDDT, ipTM and iPAE are named as the most discriminative AF2 metrics; PyRosetta interface scores are added (numerical thresholds not shown on the wiki; the authors advise leaving the defaults). (5) Accepted designs are ranked by ipTM. The authors say ipTM is a good yes/no predictor of binding but not of affinity. Compute guidance from the wiki: about 100 trajectories for an easy target, 1,000 to 10,000 for a difficult one, aim for at least 100 designs that pass the computational filters; usually 10 designs are enough to screen for nanomolar binders, 50 to 100 if you want picomolar ones. Teaching point: contrast with the RFdiffusion route on the previous slides, where a diffusion model proposes the backbone and AF2 only judges. Sources: github.com/martinpacesa/BindCraft wiki (De novo binder design with BindCraft); preprint bioRxiv 10.1101/2024.09.30.615802. Schematic, not real BindCraft output.
-->

---

## 4

![](img/04_generative_design/s48_img23.png)

- BindCraft vs the RFdiffusion Route
- RFdiffusion: a diffusion model proposes backbones, AF2 only judges
- BindCraft: AF2 proposes and judges, so agreement is less independent evidence
- ipTM calls binders yes/no, not affinity: screen ~10 designs (nM) to 50–100 (pM)

<!--
Comparison of the two routes. RFdiffusion route: diffusion model proposes the backbone, ProteinMPNN writes the sequence, AF2 refolds it as an independent judge (see Quick Check 7). BindCraft route: AF2-multimer gradients propose backbone and sequence together, ProteinMPNN adjusts core and surface, and AF2 (monomer model, plus binder alone) judges. Because the same family of networks both designs and judges, agreement is less independent evidence than in the RFdiffusion route. This is the instructor's interpretation: BindCraft uses different AF2 weights for design (multimer) and for re-prediction (monomer) and adds PyRosetta scoring, which gives partial independence. The authors' own advice: ipTM is a good binary predictor but not predictive of affinity; screen about 10 designs for nanomolar binders, 50 to 100 for picomolar. Reported results (Nature 2025, from the abstract): experimental success rates of 10-100 percent per target and nanomolar affinities, on targets such as cell-surface receptors, common allergens, de novo proteins and multi-domain nucleases (CRISPR-Cas9); applications reported include reduced IgE binding to a birch allergen in patient samples, modulation of Cas9 activity, reduced cytotoxicity of a bacterial enterotoxin and redirecting AAV capsids to receptors. Caveat for discussion: these success rates come from the authors' own chosen targets; the blind competitions on the next slides give a less flattering but more comparable picture.
-->

---

## 4

![](img/04_generative_design/s49_img24.png)

- Binder Design Competitions: Blind Wet-Lab Hit Rates
- Blind, same target, same assay: hit rates of only 3–13 % across five competitions
- EGFR round 2: best de novo binder 82 nM; an antibody-framework variant won at 1.21 nM
- Bits to Binders read out by CAR-T enrichment, so its 5.9 % is not directly comparable

<!--
Blind competitions: many groups design against the same target and all designs are expressed and measured in one wet lab. Adaptyv EGFR round 1 (summer to Sept 2024): 726 sequences submitted by about 50 designers, 201 tested, 5 valid binders (2.5 percent), best 491 nM (a BindCraft default helical de novo design). Adaptyv EGFR round 2 (Oct to Dec 2024, with Valence Labs, Modal compute, Twist DNA): 1,131 submissions, 400 tested, 95 percent expressed, 53 binders (about 13 percent). Overall winner was a Cradle cetuximab scFv framework variant at 1.21 nM versus 9.94 nM for cetuximab; best de novo design 82 nM. Assay: biolayer interferometry on cell-free expressed protein. Paper: bioRxiv 10.1101/2025.04.17.648362. Nipah glycoprotein G (Oct 2025 to Jan 2026): about 1,200 tested, 1,028 expressed (86 percent), 111 binders (9.3 percent), best 0.37 nM; selection of 600 designs by ipSAE, 200 by experts and 200 by community vote. GEM x Adaptyv RBX1 (Feb to Apr 2026, results announced 26 April at the GEM workshop, ICLR 2026): 322 tested, 2.8 percent hit rate, best 23.7 nM; de novo, at most 250 aa, at most 75 percent identity to known proteins. Bits to Binders (Kosonocky et al., bioRxiv 10.64898/2026.03.03.709355, 2026): human CD20, 80-aa binders used as CAR binding domains; 12,000 designs from 28 teams, pooled CAR-T proliferation screen; 707 designs (about 5.9 percent) enriched at least 2-fold; best SPR KD 643 nM versus 1.75 nM for the scFv. This readout differs from the BLI assay of the Adaptyv rounds, so the percentages are not directly comparable. Sources: Proteinbase competition pages and the papers above; numbers were taken from reports and should be re-checked against the papers before publication.
-->

---

## 4

![](img/04_generative_design/s50_img25.png)

- What Competitions Taught Us About In-Silico Scores
- Expression is the first failure: 73 % in round 1, 86–95 % after solubility filters
- ipTM and pLDDT were weak predictors of binding (AUC ≈ 0.55–0.64); none ranked affinity
- BindCraft: 7 of 8 de novo binders in EGFR round 2; shared tooling means shared failures

<!--
Lessons. (1) Expression is the first wall: 73 percent expressed in EGFR round 1, 95 percent in round 2 and 86 percent for Nipah after soluble ProteinMPNN and solubility filters were adopted; Bits to Binders found that almost all non-recovered designs came from (soluble) ProteinMPNN with lysine/glutamate-rich helices, and simple sequence filters raised recovery from 56.8 to 81.2 percent. (2) Confidence scores are weak rankers: in the Adaptyv analysis ipTM and pLDDT predicted binding only weakly (AUC about 0.55-0.64) and no ranking metric correlated with affinity; in Bits to Binders global confidence metrics (ipTM, pLDDT, ipSAE, pDockQ, Rosetta) did not predict outcome. (3) Monoculture: 7 of 8 de novo binders in EGFR round 2 came from BindCraft; RFdiffusion was the most used method overall; in Bits to Binders RFdiffusion plus ProteinMPNN pipelines failed in correlated ways. Right panel: Anthropic x Adaptyv 2026 (Sept to Dec 2026) has five challenges (conditional EGFR binder, TNF-alpha, GLP1R agonist, conditional TfR1 binder, mutation-specific pMHC for KRAS G12D) with 5,000+ designs to be tested at no cost; results are scheduled for 15 Dec 2026 and were not out when this slide was made (19 Nov 2026). Check the competition page before the lecture. Left panel: percent of tested designs that expressed and that bound, from the Adaptyv EGFR and Nipah reports.
-->

---

<!-- _class: lead -->

## Section 5 of 5 · Biosecurity, dual use and deciding what to make

*6 slides · 2 quick checks*

---

## Dual-Use Research of Concern, Defined

![](img/04_generative_design/s52_img26.webp)

<!--
Start from the definition and slow down. Dual-use research of concern is research conducted for legitimate purposes that could be misapplied to cause harm. The label attaches to capability, not motive, which is why perfectly well-intentioned work lands in the category. Then make the specific-to-this-course point without melodrama: everything you do this afternoon, judging designed binders against a chosen benign target, is a pedagogically scoped exercise. But the identical three-step pipeline, scaled up and pointed at a different target, is precisely the capability the biosecurity community is concerned about, and that concern is sharper than it was for older design methods because the barrier is so much lower. Ten years ago designing a functional novel binder took a specialised lab years. Today it takes a GPU, a weekend and the skills you are acquiring right now. That asymmetry, not any single experiment, is why this section exists and why it gets real lecture time rather than a rushed final slide. Set expectations for the next twenty minutes explicitly, because students assume ethics content is decorative: there is a written, assessed deliverable at the end of this afternoon's session, you will write it in the room rather than at home, and it is marked alongside your technical results. The four slides after this one give you what you need to write it: where screening actually happens, why it does not see designs like yours, what the governance layers are, and the habits that make the whole thing routine.

Summary bullets (moved off-slide): DURC: legitimate research that could be misapplied to cause harm
Generative design lowers the technical barrier, raising the stakes of misuse
Your workshop is benign; the same pipeline scaled and retargeted is not
-->

---

## The One Real Chokepoint: DNA Synthesis Screening

- A designed sequence is inert until someone synthesises the DNA that encodes it
- Almost all long constructs flow through a few commercial providers
- Reputable providers screen orders against sequences of concern first

![](img/04_generative_design/s53_img27.webp)

<!--
Trace the path from a sequence on your screen to a protein in a tube, and note first that the design itself is inert. Something has to make the DNA. In practice essentially all synthesis of long DNA and RNA constructs today flows through a small number of commercial providers, and reputable providers screen incoming orders against databases of sequences of concern, select-agent toxins and pathogen-associated sequences, before synthesising anything, alongside checks on the customer and the institution. That makes synthesis screening the single most practical chokepoint currently available, which is why it is the reference point for the reflection you write this afternoon. Walk the boxes concretely, because the reflection asks what would happen if you ordered your top design today: your ProteinMPNN amino-acid sequence is reverse-translated and codon-optimised, submitted with an account tied to your institution, screened, and only then made. Two honest caveats. Screening is not universal, since benchtop synthesisers and less scrupulous suppliers exist and the requirement is guidance rather than universal law. And screening is a filter, not a proof, which is the subject of the next slide. Still, it is the one place where a technical control meets a real transaction, and it is the reason the field has invested in making that filter better rather than in unenforceable rules about who may run a model.

The classic flags are select-agent toxins and pathogen-associated sequences, but screening is a filter, not a proof, and it is not universal, since benchtop synthesisers and less scrupulous suppliers exist.
-->

---

## Why Homology Screening Misses De Novo Designs

- Homology screening asks: does this sequence look like a known hazard?
- A de novo design can be functionally similar with almost no identity
- So a sequence screen can be evaded without any intent to evade
- Hence structure- and function-aware screening (IBBIS Common Mechanism)
- The gap sequence-homology screening leaves for de novo designed proteins

![](img/04_generative_design/s54_img28.webp)

<!--
This is the technically interesting part of the section, so give it care, and note that it follows directly from what you learned about generative models in Section 1. Sequence-homology screening works by asking whether an ordered sequence resembles something on a hazard list. That logic is sound for natural-sequence orders, where a hazardous protein is essentially always a close relative of a catalogued one. Generative design breaks the assumption. A diffusion plus inverse-folding pipeline can produce a sequence with very low identity to anything in any database while still being designed to bind or to do a concerning thing, because the design objective was structure and function, not sequence. Emphasise that this can happen without any intent to evade: nobody optimised for low identity, it is simply what de novo design produces, and you will see it in your own shipped sequences this afternoon when you BLAST one out of curiosity and it hits nothing. Read the three circles carefully, because the interesting region is the part of risky function that neither the hazard list nor identity-based search reaches. That is exactly why newer mechanisms, notably the IBBIS Common Mechanism, aim to flag orders on structural and functional grounds alongside sequence homology, and why the developers of RFdiffusion and ProteinMPNN engaged with screening-tool development and staged weight release rather than unconditional open release.
-->

---

## Quick Check 9 — Vote (A · B · C · D)

**Why can a de novo designed binder slip past sequence-homology screening even when no one is trying to evade it?**

- **A)** Providers only screen orders above a set length
- **B)** Homology tools ignore reverse-translated DNA orders
- **C)** It targets structure and function, so identity to hazards is near zero
- **D)** The order is hidden from the provider until synthesis

<!--
QUICK CHECK 9 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 9

**Why can a de novo designed binder slip past sequence-homology screening even when no one is trying to evade it?**

- **A)** Providers only screen orders above a set length
- **B)** Homology tools ignore reverse-translated DNA orders
- **✓ C) It targets structure and function, so identity to hazards is near zero**
- **D)** The order is hidden from the provider until synthesis

> Why: De novo sequences can match a hazardous function while sharing almost no sequence identity with anything catalogued.

<!--
Option C follows directly from what generative design is: the objective was structure and function, not sequence, so the output can be functionally similar to something concerning while having very low identity to anything in any database, and this happens with no intent to evade because nobody optimised for low identity. Option A is false; screening is triggered by sequence content, not merely length, and long constructs are the ones most scrutinised. Option B is wrong because homology tools operate perfectly well on the protein or nucleic-acid sequence regardless of reverse translation. Option D invents secrecy that does not exist in the workflow. This gap is exactly why structure- and function-aware tools like the IBBIS Common Mechanism were built, which leads into the layered governance around the pipeline.
-->

---

## Governance Layers Around the Same Pipeline

- No single control is sufficient, so the response is layered
- Guidance for providers and users, plus better screening tools
- Institutional review before anything is expressed in a living system
- Staged release of model weights, and norms on what to publish
- Five layers of governance now wrapped around generative protein design

![](img/04_generative_design/s57_img29.webp)

<!--
Nobody believes any one of these is sufficient, which is the point of layering. The U.S. Office of Science and Technology Policy screening framework guidance for providers and users of synthetic nucleic acids, updated in 2023, sets expectations for who screens what and creates funding-linked pressure to use screened providers. The International Biosecurity and Biosafety Initiative for Science, IBBIS, launched its Common Mechanism in 2023 to 2024 as a free, shared screening tool, explicitly designed so that smaller providers are not priced out of screening and so that flags can go beyond plain sequence identity. Institutional biosafety review is the local layer, and it is the one that applies to you: nothing gets expressed in a living system without committee sign-off, and knowing which committee and which form is a genuinely useful thing to learn before you need it. Staged release of powerful model weights and community norms about what to publish and when are the softest layers and the most debated, but note that the RFdiffusion and ProteinMPNN developers themselves engaged with them rather than treating openness as unconditional. If the room wants to argue about whether open weights help or harm, let them for two minutes and then name the asymmetry that actually structures the debate: open weights raise the ceiling for defenders, screening developers and thousands of academic groups, and they also lower the floor for anyone else, and no layer on this list resolves that on its own.
-->

---

## Professional Habits You Start Building Today

- Order synthesis only through providers that screen sequences
- Be able to say in one sentence why your design target is benign
- Keep records, and know the reporting path before you need it

![](img/04_generative_design/s58_img30.webp)

<!--
None of this is meant to be alarmist about a single classroom exercise. The point is that you are learning the technical pipeline right now, at exactly the career stage when habits form, so the professional practice should be learned alongside it rather than bolted on later. Four habits. Order synthesis only through providers that perform biosecurity screening. Be able to articulate, in one sentence, why the target you chose is benign, and write that sentence down. Keep records of what was designed, against what target, with what hotspots and for what purpose, because reconstructing intent months later is impossible, and note that the shipped log and hotspot file you read this afternoon are exactly that record, kept by us for you. And know the institutional and legal reporting pathway before you need it, so that if something looks concerning you escalate rather than sit on it. Notice that the failure column is mostly not malice, it is drift: assuming novelty equals safety, treating the reflection as paperwork, deciding alone. The field is actively trying to normalise the left-hand column among exactly this population, people using these tools for the first time. Say plainly that the same habits are what make the work publishable and reproducible, so this is not a tax on good science; the design log that satisfies a biosafety officer is the same log that lets you answer a reviewer asking which seed produced figure 3.
-->

---

## Deciding Whether a Design Should Be Made

- Four questions: what is it, who asks, could it be misused, what would catch it
- Weigh plausible misuse against legitimate benefit, and act on the quadrant
- Most academic work is proceed-and-document; the skill is spotting when it is not

![](img/04_generative_design/s59_img31.webp)

<!--
End with the deliverable, because it is assessed and because it happens in the session rather than at home. Alongside your technical results you write a short biosecurity screening reflection on the designed binder sequences you have spent the afternoon judging, applying screening-style thinking with four questions: what is this sequence, who is asking for it, could it plausibly be misused, and what screening step would catch a problem if there were one. Then place the design on this grid. Most academic work sits in the top-left quadrant, proceed and document, and that is where your design should land; the skill being trained is recognising the day something does not. Top-right, real benefit and real risk, is the escalate case, and escalation means a supervisor and an institutional committee, not a private judgement. Bottom-right needs no deliberation. Say why it is timetabled inside the session, since students always ask: the reflection is worth more when it is written while the sequences are in front of you and while there are colleagues in the room to disagree with, and the version written alone at midnight tends to be a paraphrase of this slide. It is also assessed, so the fifteen minutes are protected. This is not busywork. It is the professional habit the field is trying to normalise among people learning these tools for the first time, which as of this afternoon is you.
-->

---

## Quick Check 10 — Vote (A · B · C · D)

**Under layered biosecurity governance, which is the single most practical technical chokepoint available today?**

- **A)** Restricting who may download model weights
- **B)** Peer review of design papers before publication
- **C)** Institutional review of the final manuscript
- **D)** Screening of synthesised DNA orders by commercial providers

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 10

**Under layered biosecurity governance, which is the single most practical technical chokepoint available today?**

- **A)** Restricting who may download model weights
- **B)** Peer review of design papers before publication
- **C)** Institutional review of the final manuscript
- **✓ D) Screening of synthesised DNA orders by commercial providers**

> Why: Synthesis screening is the one place a technical control meets a real transaction, so it is the practical chokepoint.

<!--
Option D is correct because a designed sequence is inert until someone makes the DNA, and almost all long constructs flow through a small number of providers who screen orders, so that is the one point where a technical control meets a real transaction. Option A is a genuine but softer and much-debated layer: open weights raise the ceiling for defenders and lower the floor for others, and no one treats download restriction as the practical chokepoint. Option B, publication norms, is softer still and easily bypassed. Option C is misdirected, since institutional review governs expression in a living system rather than the synthesis order itself, and it is local rather than the field-wide bottleneck. Recognising synthesis screening as the real leverage point is what the afternoon's assessed reflection is built around.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ Diffusion beat GANs on stable training, sample diversity and cheap inference-time conditioning
- ✓ Backbones diffuse as SE(3) rigid frames, and the denoiser is a fine-tuned RoseTTAFold
- ✓ All conditioning is inference-time: contigs, hotspots, symmetry, partial diffusion, no retraining
- ✓ A design is a hypothesis until an independent refold agrees: scRMSD under 2 A and pLDDT above 80
- ✓ In-silico pass rates overstate wet-lab success roughly tenfold; blind competitions show only 3–13 % hit rates
- ✓ Homology screening cannot see de novo designs, which is why the Common Mechanism exists

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 4 Workshop — Workshop: Judge the Designs, Then Decide What to Order

- Generation is precomputed today: six backbones, MPNN sequences and ColabFold refolds are shipped
- Judge the backbones against the documented hotspot set before you look at any score
- Read the self-consistency table against scRMSD under 2 A and pLDDT above 80, and rank
- Write the assessed biosecurity screening reflection in the room, on your own designs

<!--
So: conditioning is configuration, and a design is a hypothesis until an independent refold agrees. This afternoon you do the judging. We are not running RFdiffusion and we are not running ColabFold, because even six backbones plus nine refolds does not fit in ninety minutes and the queue is not the lesson. You get six binder backbones generated against the reference structure you froze in Week 2, using a hotspot set we documented in a JSON file, eight ProteinMPNN sequences each for the best three backbones, monomer ColabFold refolds of the top nine sequences, and a self-consistency table with scRMSD and mean pLDDT already computed. You also get the run logs, so you can see the exact commands, seeds and wall-clock cost of what we ran for you. Six steps. Check our hotspot set against the residues your own team nominated last week and say whether you would have chosen differently. Judge the six backbones on contacts, packing and secondary structure, and shortlist. Read the sequences. Read the self-consistency table, recompute one scRMSD yourself so you trust the column, and classify every design against the thresholds. Then decide, out loud and in writing, which single design you would spend money on and what the weakest line of evidence for it is. The last fifteen minutes are the biosecurity screening reflection, written in the room on the sequences in front of you, because it is assessed. Generating your own designs against your own hotspots is the extension challenge, and it is the one thing a strong student should do this week.
-->

---

## Key References

- Watson et al. (2023) De novo design … with RFdiffusion. Nature 620:1089–1100
- Dauparas et al. (2022) ProteinMPNN sequence design. Science 378:49–56
- Pacesa et al. (2025) BindCraft: one-shot design of functional protein binders. Nature
- Adaptyv EGFR binder design competition (2025). bioRxiv 10.1101/2025.04.17.648362
- Kosonocky et al. (2026) Bits to Binders (CD20). bioRxiv 10.64898/2026.03.03.709355
- Ho, Jain & Abbeel (2020) Denoising diffusion probabilistic models. NeurIPS 33
- Mirdita et al. (2022) ColabFold. Nature Methods 19:679–682
- Kingma & Welling (2014) Auto-encoding variational Bayes. ICLR
- IBBIS Common Mechanism (2023–24); US OSTP Screening Framework Guidance (2023)
