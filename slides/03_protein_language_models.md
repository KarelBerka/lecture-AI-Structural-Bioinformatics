---
marp: true
theme: upol-16x9
lang: en
paginate: true
math: katex
---

<!-- _class: lead -->

# 03 · Protein Language Models and Learned Representations

## Module 2: Representation & Generative Design

MUNI C3760 · AI in Structural Bioinformatics — Lecture Session (90 minutes)

---

## Opener — Vote (A · B · C · D)

**ESM-2 is trained only on unaligned sequences, with no structures. What does it end up knowing about 3D residue contacts?**

- **A)** Nothing, because no structure is ever shown during training
- **B)** Only local helix and strand patterns from short sequence windows
- **C)** Contacts emerge, because predicting masked residues requires them
- **D)** Contacts appear only after fine-tuning the whole model on the PDB

<!--
OPENER — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Opener

**ESM-2 is trained only on unaligned sequences, with no structures. What does it end up knowing about 3D residue contacts?**

- **A)** Nothing, because no structure is ever shown during training
- **B)** Only local helix and strand patterns from short sequence windows
- **✓ C) Contacts emerge, because predicting masked residues requires them**
- **D)** Contacts appear only after fine-tuning the whole model on the PDB

> Why: Contact information emerges as a side effect of masked-residue prediction; only a tiny add-on head ever sees structures.

<!--
Correct is C. To predict a hidden buried residue well, the model has to implicitly model what it is packed against, so contact information emerges in the attention maps without supervision. A is the intuitive prior this lecture overturns. B is half-true: some heads do track i to i+4 helical geometry, but others map long-range tertiary contacts. D catches a real detail misread: a small logistic-regression contact head is trained on structures, but the language model itself is never fine-tuned. Keep your vote in mind; we start with why a sliding window cannot see a fold.
-->

---

## Learning Objectives — By the end of this lecture you can…

1. Explain how self-attention lets any two residues interact in a single layer
2. State the masked-language-model objective and why it yields useful representations with no labels
3. Choose between a per-residue and a per-protein embedding, and justify the layer you took it from
4. Compute a masked-marginal score, say what a negative value means, and avoid the averaging pitfall
5. Read a predicted contact map against a solved structure and use contact degree as a burial proxy
6. Triangulate tolerance, contacts and embeddings into a shortlist, and say what the score is not

<!--
State the objectives explicitly — students should be able to check themselves against these at the end of the session.
-->

---

## Today's Roadmap

1. **Self-attention and transformers for sequences** — *6 slides · 2 quick checks*
2. **The ESM family and masked language modelling** — *6 slides · 2 quick checks*
3. **Per-residue and per-protein embeddings** — *5 slides · 2 quick checks*
4. **Zero-shot variant scoring and contact prediction** — *5 slides · 2 quick checks*
5. **Applications: homology, function, binding sites** — *7 slides · 2 quick checks*

<!--
The session opens with a warm-up question and has two ABCD quick checks per section: about 16–18 minutes of the 90 in total. If time runs short, drop the first quick check of a section, never the second.
-->

---

<!-- _class: lead -->

## Section 1 of 5 · Self-attention and transformers for sequences

*6 slides · 2 quick checks*

---

## Why a Sliding Window Cannot See a Fold

- Example: Residues 12 and 88 can touch in 3D, but are 76 positions apart in sequence

![](img/03_protein_language_models/s07_img01.png)

<!--
Start with the picture, not the algebra. Ask the class to imagine a beta hairpin: residue 12 and residue 88 are hydrogen-bonded neighbours in the folded protein but 76 positions apart in the string we feed the model. A convolution with a 9-residue kernel sees plus or minus four neighbours per layer, so it needs roughly ten stacked layers before those two positions can influence each other at all, and by then the signal has been averaged through ten nonlinearities. An RNN can in principle carry information 76 steps, but the gradient that would teach it to do so decays multiplicatively, which is the classic vanishing-signal problem. Self-attention removes the distance entirely: in a single layer, position 12 computes a weight against position 88 directly, with no intermediate hops. That is the whole reason transformers took over protein sequence modelling. This first section is a deliberate recap of the ML-foundations material from Week 1, re-grounded in proteins, before we meet the ESM family. It also connects straight back to last week: the pairs that matter here are exactly the coevolving column pairs Week 2 read out of an MSA, except that today nothing will ever build an alignment.

On-slide points (now shown as schematics):
Residues 12 and 88 can touch in 3D while 76 apart in sequence
A 9-residue CNN needs about ten layers to link them; RNN gradients vanish
Self-attention links any pair in one layer: a global receptive field
-->

---

## A Protein Is a Token Sequence

![](img/03_protein_language_models/s08_img02.webp)

<!--
The modelling move is to treat a protein exactly as a sentence: a sequence of tokens drawn from a small vocabulary. The vocabulary is the 20 standard amino acids plus special tokens. CLS is prepended and EOS appended, so a 300-residue protein becomes a 302-token input; MASK is the token we will substitute in when we do zero-shot scoring later today; PAD fills out batches. Ambiguity codes such as X, B, Z and U exist in UniRef and get their own tokens. Emphasise that at initialisation the embedding for leucine has no more in common with isoleucine than with proline: any chemistry the model exploits is learned from the training objective, not built in. This matters for a claim we will make repeatedly this week, that the model was never told anything about structure or chemistry, so whatever structural competence appears is emergent. Flag the CLS offset now, because the single most common workshop bug is reporting residue 45 when you sliced token 45. There is a second offset waiting for you this afternoon: the residue numbering in the reference PDB you froze in Week 2 almost certainly does not start at 1 and may have gaps, so you have two index frames to reconcile, the FASTA frame the model works in and the PDB frame your report must quote.

Summary bullets (moved off-slide): 20 amino acids plus special tokens: CLS opens, EOS closes, MASK hides
X, B, Z and U cover unknown or ambiguous residues
Tokens carry no chemistry a priori; the model must learn it
-->

---

## Scaled Dot-Product Attention, Written Out

- Each residue emits a query, a key and a value vector
- Query-key dot products score how much residue i should read residue j
- Scale by sqrt(d_k), then a row-wise softmax: each row's weights sum to 1

![](img/03_protein_language_models/s09_img03.webp)

<!--
Write the equation and then read it as a protein operation. Every residue projects its current representation into three vectors. The dot product of residue i's query with residue j's key is a compatibility score: how relevant is j to i right now. Collecting all of those gives an L by L matrix, which is already the same shape as a contact map, and hold on to that, because we come back to it twice today. The division by the square root of the key dimension is not cosmetic: with d_k of 64 or 128, raw dot products grow with dimension, the softmax saturates, one entry takes all the mass and gradients die. After the row-wise softmax each residue holds a probability distribution over the chain, and the output for residue i is the weighted average of all value vectors under that distribution. Note the cost: the L by L matrix means compute and memory scale quadratically in sequence length, which is why long chains are the practical limit on plain transformer protein language models, and why a 2000-residue multi-domain target is a different proposition from the 300-residue reference you are carrying.
-->

---

## Self-Attention, Step by Step

![](img/03_protein_language_models/s10_img04.png)

<!--
Self-attention mechanism (one head). Each residue emits query/key/value vectors; qi·kj scores all pairs; softmax turns scores into weights; the new representation of residue i is the weighted sum of all value vectors. This is how a residue mixes in context from the entire chain in a single step; stacking heads and layers builds ESM's representations.
-->

---

## Quick Check 1 — Vote (A · B · C · D)

**Self-attention on a 300-residue chain is extended to 600 residues. Roughly how does the attention-matrix memory change?**

- **A)** About 2x, because memory grows linearly with chain length
- **B)** About 4x, because the L x L weight matrix grows quadratically
- **C)** About 8x, because Q, K and V projections each double in size
- **D)** Unchanged, because the key dimension d_k fixes the cost

<!--
QUICK CHECK 1 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 1

**Self-attention on a 300-residue chain is extended to 600 residues. Roughly how does the attention-matrix memory change?**

- **A)** About 2x, because memory grows linearly with chain length
- **✓ B) About 4x, because the L x L weight matrix grows quadratically**
- **C)** About 8x, because Q, K and V projections each double in size
- **D)** Unchanged, because the key dimension d_k fixes the cost

> Why: The attention matrix is L by L, so doubling L quadruples its size: long chains are the practical limit.

<!--
Correct is B. Every residue scores every other residue, so the weight matrix is L by L, and 600 squared is four times 300 squared. A is the intuition from convolutions and RNNs, where cost per layer grows linearly. C multiplies three linear growths that do not compound: Q, K and V are each L by d_k and grow linearly. D confuses d_k, which sets the per-pair dot-product cost, with the number of pairs. This is why a 2000-residue multi-domain target is a different proposition. Next: multiple heads learn different relationships.
-->

---

## Different Heads Learn Different Relationships

- Multi-head attention runs many attention maps in parallel per layer
- One head can track i to i+4: local helical backbone geometry
- Another lights up long-range tertiary contact pairs
- Vig et al. 2021 map specific heads onto contact maps almost exactly
- Illustrative attention map of one head

![](img/03_protein_language_models/s13_img05.png)

- How to read the map
- Row = query residue, column = key residue
- 1 Diagonal: near neighbours, i to i+4
- 2 Stripes: shared long-range partners
- Darker = higher attention weight

<!--
A single head can only express one notion of relatedness, so transformers use many heads per layer, each with its own Q, K and V projections, and concatenate the results. In protein language models this specialisation is visible and has been catalogued. Vig et al., BERTology meets biology, ICLR 2021, inspect trained ESM heads and find some that fire almost exclusively on i to i+4 offsets, which is the alpha-helical backbone period, others that pick out beta-bridge partners, and others that align strikingly well with experimental residue-residue contact maps. The key teaching point, and the through-line of this whole lecture: no head was ever shown a structure. The only training signal was recovering masked residues from sequence context. Structure appears in the attention because you cannot predict a buried hydrophobic residue well without implicitly modelling what it is packed against. Structure is a side effect of the objective, not a supervised target, and in section 4 we will take these very maps, run a tiny classifier over them and get a contact map you will compare against the structure you froze last week.

How to read the figure: each row is one query residue, each column a key residue; the colour is the attention weight that query puts on that key. Marker 1, the diagonal band: the head mostly looks at nearby residues, the i to i+4 pattern of the helical backbone. Marker 2, the vertical stripes: many different queries put weight on the same few distant positions, which is how long-range partners such as tertiary contacts show up. The map is an illustrative schematic of the patterns reported for trained protein language models, not the output of one specific ESM head.
-->

---

## One Encoder Stack, Bidirectional, With Rotary Positions

- Encoder-only and bidirectional (BERT-style), not next-token prediction
- Attention is order-blind; ESM-2 adds rotary positions to query-key
- Each block: multi-head self-attention, then a position-wise feed-forward
- Output is L x d per layer, so 33 blocks give 33 views of each residue
- One encoder block; 33 stacked = 650M

![](img/03_protein_language_models/s14_img06.png)
![](img/03_protein_language_models/s14_img07.png)

<!--
Two structural facts follow from folding. First, a residue's environment is set by partners both before and after it in sequence, so context must flow in both directions; a left-to-right autoregressive model is blind to everything downstream at the moment it commits to a prediction. That is why ESM is encoder-only and bidirectional, in the BERT family rather than the GPT family, and why its natural uses are representation and scoring rather than sampling new sequences. Second, raw attention is permutation-invariant: it computes a set of pairwise interactions with no notion of order, so shuffling the residues would return the same set of outputs, and without positional information the model cannot know that residues i and i+1 are peptide-bonded. Early ESM used learned absolute position embeddings, which caps the usable length; ESM-2 switched to rotary embeddings, which encode relative offsets directly in the query-key dot product and generalise better across lengths. That is the answer when someone asks why ESM-2 handles long chains more gracefully than ESM-1b. Now the stack itself, which is deliberately unexciting and stays at this level of detail today. Each block does multi-head self-attention, which moves information between residues, then a position-wise feed-forward network, which refines each residue in place, with residual connections and LayerNorm around both so that gradients survive 33 layers. Name that alternation out loud, because it is the whole architecture: attention moves information between residues, the feed-forward refines each residue in place. The output of every block is a tensor of shape L by d, one vector per token per layer. For esm2_t33_650M_UR50D, d is 1280 and there are 33 blocks, so a single forward pass gives 33 candidate representations of each residue rather than one, which is exactly the choice we confront in section 3 when we pick a layer. Everything else that changed from ESM-1 to ESM-2 is engineering rather than concept: normalisation and initialisation fixes that make the very large models trainable.

BERT-style figure (bottom left): some input tokens are replaced by MASK; the bidirectional encoder lets every position, masked or not, attend to every other one, left and right; the model then predicts the hidden residue only at the masked positions. A GPT-style decoder would instead read left to right and predict the next token, so it could not use the residues downstream of the gap.
-->

---

## Quick Check 2 — Vote (A · B · C · D)

**Why is ESM-2 built as a bidirectional encoder rather than a left-to-right, next-token model?**

- **A)** Bidirectional models need no positional information at all
- **B)** Left-to-right models cannot be trained at UniRef scale
- **C)** Only an encoder can generate new sequences residue by residue
- **D)** A residue's environment depends on partners before and after it

<!--
QUICK CHECK 2 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 2

**Why is ESM-2 built as a bidirectional encoder rather than a left-to-right, next-token model?**

- **A)** Bidirectional models need no positional information at all
- **B)** Left-to-right models cannot be trained at UniRef scale
- **C)** Only an encoder can generate new sequences residue by residue
- **✓ D) A residue's environment depends on partners before and after it**

> Why: Folding makes each residue's context two-sided, so ESM reads the whole chain at once, BERT-style.

<!--
Correct is D. A residue's structural environment is set by partners both upstream and downstream in sequence, and a left-to-right model is blind to everything downstream when it predicts. A is wrong: attention is permutation-invariant, so ESM-2 must inject order explicitly, via rotary embeddings. B is false; scale is not the reason, and autoregressive models train at large scale. C reverses the families: residue-by-residue generation is the GPT-style decoder's natural job, while encoders are for representation and scoring. Next we meet the ESM family and its masked-language-model training.
-->

---

<!-- _class: lead -->

## Section 2 of 5 · The ESM family and masked language modelling

*6 slides · 2 quick checks*

---

## Masked Language Modelling: Hide a Residue, Predict It

![](img/03_protein_language_models/s18_img08.png)

<!--
Introduce the training game before any ESM numbers. Take a real sequence, hide about 15 percent of the residues, and ask the network to name the hidden one using everything around it. Walk the four rows: the sequence, the masked input, an encoder in which every position sees both left and right context, and a probability distribution over the 20 amino acids at the masked position. The residue that was actually there is the label, so the data annotates itself and no structure or alignment is needed. The loss is the negative log probability of the true residue, counted at masked positions only; the next slides give the 80/10/10 recipe and write the loss as an equation. Only then do we meet ESM as the largest, best-known instance of this recipe.
-->

---

## The 80/10/10 Masking Recipe, Step by Step

- Sample about 15% of positions in each training sequence
- 80% of those become MASK, 10% a random residue, 10% stay unchanged
- Loss only on sampled positions; the unchanged 10% blocks copy shortcuts

![](img/03_protein_language_models/s19_img09.png)

<!--
Walk this concretely for a 300-residue protein. About 45 positions are sampled. Of those, roughly 36 are replaced by the MASK token, about 4 or 5 are replaced by a randomly chosen amino acid, and about 4 or 5 are left exactly as they are. Loss is only computed at the sampled positions. Students always ask why not mask everything. Two reasons. The random-replacement slice forces the model to treat every input token as potentially corrupted, so it cannot blindly trust what it reads; the unchanged slice means the model must still produce the correct residue at positions that look completely normal, so it cannot learn the shortcut mask-here-means-predict-here. Together they close the train-test gap, because at inference time, including in the scoring we do in section 4, we feed sequences that contain a MASK we care about and many ordinary tokens we do not. Note also that masking is resampled every epoch, so the same protein poses a different puzzle each time it is seen, and over enough epochs every position in every training protein gets hidden many times in many different contexts.
-->

---

## The Masked-Language-Model Objective

- Minimise cross-entropy of the true residue at every masked position
- To fill a gap the model must infer what fold and function allow there
- Structure is never supervised; it emerges as a side effect

![](img/03_protein_language_models/s20_img10.png)

<!--
This one equation is the entire training signal behind everything else this week, so spend time on it. Read it aloud: for each masked position, take the model's log-probability of the residue that was actually there, sum over masked positions, and make it as large as possible. Now the interpretive step, which is the reason we care and the answer to the question of why a self-supervised model produces useful representations at all. To predict a hidden residue well you must implicitly know what that site tolerates: whether it is buried, whether it is catalytic, what it is packed against, what a homologue would put there. Conservation is learnable because conserved sites are predictable; co-variation is learnable because knowing residue j narrows residue i. So the constraints that make a residue conserved get compressed into the weights as a by-product of the reconstruction task, and the hidden states become a description of each residue's environment rather than a re-encoding of its letter. Nothing about structure is supervised, and no functional assay is ever seen. Keep both facts in mind when we reuse the very same head for variant scoring in section 4: the distribution P becomes our proxy for tolerance, and it was never fitted to a single measurement on any protein, let alone yours.

Conservation, co-variation and residue chemistry all become useful features for that reconstruction task.
-->

---

## Quick Check 3 — Vote (A · B · C · D)

**Under the 80/10/10 recipe, about how many positions of a 300-residue training sequence contribute to the loss?**

- **A)** About 45: every sampled position, including the unchanged ones
- **B)** About 36: only the positions actually replaced by MASK
- **C)** All 300, because the model outputs a prediction at every token
- **D)** About 9: only the random-replacement and unchanged positions

<!--
QUICK CHECK 3 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 3

**Under the 80/10/10 recipe, about how many positions of a 300-residue training sequence contribute to the loss?**

- **✓ A) About 45: every sampled position, including the unchanged ones**
- **B)** About 36: only the positions actually replaced by MASK
- **C)** All 300, because the model outputs a prediction at every token
- **D)** About 9: only the random-replacement and unchanged positions

> Why: About 15% of 300 = 45 positions are sampled, and the loss covers all of them, masked, randomised or unchanged.

<!--
Correct is A. Roughly 15 percent of positions, about 45, are sampled, and the loss is computed on all sampled positions, whichever of the three treatments they got. B counts only the 80 percent that became MASK, missing the point that the random and unchanged slices are also scored; scoring them is what stops the model learning mask-here-means-predict-here. C confuses producing an output with being trained on it: unsampled positions carry no loss. D keeps only the two small slices. Next, the objective itself and why it yields useful representations.
-->

---

## ESM: Evolutionary Scale Modeling in Numbers

- Meta AI / FAIR; ESM-1b (650M parameters) trained on 250M UniRef sequences (Rives et al., 2021)
- About 15% of residues masked or corrupted per training example
- No structures and no MSAs are used in pretraining at all
- Rives A. et al. (2021) PNAS 118(15): e2016239118 (ESM-1b)
- Devlin J. et al. (2019) NAACL-HLT, 4171-4186 (BERT masking)

![](img/03_protein_language_models/s23_img11.png)

<!--
ESM stands for Evolutionary Scale Modeling, developed at Meta AI / FAIR. The training corpus is UniRef, clustered at 50 percent or 90 percent identity to control redundancy, so tens to hundreds of millions of sequences depending on the release; the original ESM-1b paper, Rives et al., PNAS 2021, reports scaling unsupervised learning to 250 million protein sequences. The objective is BERT-style masked language modelling: corrupt roughly 15 percent of residues and recover them from context. Two things are worth stressing because they surprise students. First, pretraining uses no labels at all in the supervised sense, since the amino acid you hid is the label, so the data annotates itself. Second, no structures and no multiple sequence alignments are involved, which is the sharpest contrast with everything in Week 2. Labels only appear later, and only for tiny add-on heads such as the contact predictor. That is what makes the whole approach cheap to reuse: we will get three separate signals out of one frozen checkpoint without training anything substantial, and the three artefacts you interpret this afternoon all come from that same set of weights.

Self-supervision only: the label is the sequence itself. Citations on the slide: Rives et al. 2021 (ESM-1b) and Devlin et al. 2019 (BERT masking scheme).
-->

---

## Two Heads, One Frozen Backbone

- MLM head: distribution over amino acids, reused for zero-shot scoring
- Contact head: logistic regression on the internal attention maps
- The hidden states themselves are the third, label-free output

![](img/03_protein_language_models/s24_img12.png)

<!--
One pretrained backbone, three reusable outputs, and this slide is the map of the rest of the lecture and of the workshop. The MLM head turns a hidden state into a distribution over amino acids; it was trained as part of pretraining and we will reuse it frozen for zero-shot scoring in section 4. The contact head is different in kind: it is a small logistic regression fitted on the model's internal attention maps to output residue-residue contact probabilities, so it does need structural labels, but only a handful of parameters are learned and the language model itself is never fine-tuned. The hidden states are the third output and need no head at all. Two checkpoint names to know. ESM-1b is the single best model from the original scaling paper, at roughly 650 million parameters. ESM-1v, Meier et al. 2021, is a family of five models trained specifically for variant-effect prediction, usually ensembled, and that paper is where our masked-marginal method comes from. Also stress the input contract, because it is the thing people get wrong when they compare this week with last week: ESM sees a single unaligned sequence at inference, never an MSA.
-->

---

## Which ESM-2 Checkpoint, and What It Costs to Run

- ESM-2 spans 8M to 15B parameters; perplexity falls from about 10 to 6.4
- The course runs esm2_t33_650M_UR50D: 33 layers, 1280-d, 2.5 GB in fp32
- Never compare scores or distances across checkpoints; pin one, record it

![](img/03_protein_language_models/s25_img13.webp)

<!--
Read the naming convention once and it stops being intimidating: esm2_t33_650M_UR50D means ESM-2, 33 transformer layers, 650 million parameters, deduplicated UniRef50. The number after t is the layer count, which is also the index of the final layer. First the trend behind the table. ESM-2, Lin et al., Science 2023, is not one model but a family from 8 million to 15 billion parameters, all trained with the same masked-language-model objective on the same data recipe, so the comparison across sizes is clean: validation perplexity falls from roughly 10 at 8M to roughly 6.4 at 15B, long-range contact precision climbs near log-linearly over the same range, and the returns above about 3B are clearly diminishing. Take the shape as the lesson rather than the digits. Embedding width becomes your downstream feature dimension, 320 at 8M up to 5120 at 15B, and wider is not automatically better: with a few hundred labelled residues, 5120 features overfit faster than 1280. Now the honest reason we run 650M. About 2.5 GB of weights in fp32 and half that in fp16, so it loads inside one shared session, and a full masked scan of a 300-residue chain is minutes on a T4-class GPU rather than hours. Its contact precision sits within about 0.09 of the 15B model, which wants twenty times the memory and several GPUs. Choose the smallest checkpoint that can answer your question. Then the rule that bites in the lab: never compare across checkpoints or layers, because a 650M score and a 3B score are on different scales, as are embedding distances. Pin one checkpoint with its revision, write the exact name into your results file, and keep it for the whole project. Lineage in three sentences, since the names recur. ESM-1b, Rives et al. 2021, established that pretraining alone yields embeddings encoding secondary structure, contacts and homology. ESM-1v is five 650M models built for variant effects. ESM-3, Hayes et al. 2024, masks and reconstructs sequence, structure and function tokens together, so it proposes proteins rather than only describing them, and that is where Week 4 picks up.
-->

---

## Quick Check 4 — Vote (A · B · C · D)

**A variant scores -1.8 with the 650M ESM-2 model and -2.6 with the 3B model. Which conclusion is defensible?**

- **A)** The 3B model is right, so the variant is more deleterious than thought
- **B)** The 650M score should be discarded because the smaller model is weaker
- **C)** The two scores are on different scales and cannot be compared directly
- **D)** The 650M model is miscalibrated because its perplexity is higher

<!--
QUICK CHECK 4 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 4

**A variant scores -1.8 with the 650M ESM-2 model and -2.6 with the 3B model. Which conclusion is defensible?**

- **A)** The 3B model is right, so the variant is more deleterious than thought
- **B)** The 650M score should be discarded because the smaller model is weaker
- **✓ C) The two scores are on different scales and cannot be compared directly**
- **D)** The 650M model is miscalibrated because its perplexity is higher

> Why: Scores from different checkpoints live on different scales: pin one checkpoint, record it and rank within it.

<!--
Correct is C. Each checkpoint defines its own likelihood scale, so -1.8 and -2.6 from different models are not two measurements of one quantity; the rule is to pin one checkpoint and never compare across. A assumes bigger means more correct and that the numbers share a scale. B overstates the gap: 650M sits within about 0.09 contact precision of 15B and is the course's pinned model. D misuses perplexity, a whole-model average fit to held-out sequences, as if it calibrated a single variant score. Next section: what an embedding actually is.
-->

---

<!-- _class: lead -->

## Section 3 of 5 · Per-residue and per-protein embeddings

*5 slides · 2 quick checks*

---

## What a Per-Residue Embedding Actually Is

![](img/03_protein_language_models/s29_img14.webp)

<!--
Define this carefully, because everything in the workshop is built on it. Run a forward pass and every transformer block emits one vector per token. Take the vectors from a chosen layer and you have a per-residue embedding matrix of shape L by d, where d is 1280 for the 650M checkpoint. The crucial property is context-dependence: the vector for alanine 45 is not a code for alanine, it is a description of position 45 given the whole chain. Two alanines in the same protein, one buried in a helix and one exposed on a loop, get different vectors, and that difference is what makes binding-site probes work. Contrast with the classical alternative: a one-hot code or a BLOSUM row is identical for every alanine everywhere, carrying no environment information at all. When students later find that a small probe works better than expected from 200 labels, this is why, because the representation has already done the hard part. This is also the shape of the first file you open this afternoon: an L by 1280 tensor, one row per residue of the reference sequence you froze last week, with CLS and EOS already stripped for you.

Summary bullets (moved off-slide): The hidden state at one token position in one transformer layer
esm2_t33_650M: 1280-d per residue, so 300 residues give a 300 x 1280 matrix
It encodes the residue in context, not the amino-acid identity
-->

---

## Extraction in Six Lines, Including the CLS Trap

- Tokenize, run one pass under torch.no_grad(), take last_hidden_state
- Strip index 0 (CLS) and the final index (EOS) before anything else
- An off-by-one here silently shifts every residue number you report

![](img/03_protein_language_models/s30_img15.webp)

<!--
This is the whole extraction workflow, and it is short enough to memorise. Tokenize the sequence, run one forward pass under no_grad with the model in eval mode, and read last_hidden_state. Then the two traps. First, the returned tensor has L+2 rows because CLS was prepended and EOS appended, so h[1:-1] recovers exactly the residues, in order, matching your sequence one-to-one. Skip that slice and every index you report is shifted by one; the failure is silent, your heatmap looks fine, and your nominated catalytic residue is the neighbour of the real one. Second, if you want a per-protein vector, mean over the residue axis after stripping, never before, or CLS and EOS contaminate the average. If you need a non-final layer, pass output_hidden_states=True and index hidden_states, remembering that index 0 is the embedding layer, not block 1. Whatever you choose, record it. Say plainly why this code is on the slide rather than in the lab: nine lines are not worth ninety minutes of GPU queue, so we ship you the extracted tensors from exactly this code, at layer 33 and at layer 24, with the checkpoint, layer and pooling recorded alongside. Your first job this afternoon is the assertion in reverse, that the shipped matrix has exactly as many rows as your sequence has residues, and that the mean of those rows equals the shipped protein vector. Running it yourself on your own sequence is the extension challenge.
-->

---

## Quick Check 5 — Vote (A · B · C · D)

**ESM-2 returns a 302 x 1280 tensor for a 300-residue protein. Which recipe gives the recommended per-protein vector?**

- **A)** Mean over all 302 rows, with the CLS and EOS rows included
- **B)** Take row 0 (CLS) alone, since it summarises the whole protein
- **C)** Mean over the 1280 features to get one value per residue
- **D)** Strip CLS and EOS, then mean over the 300 residue rows

<!--
QUICK CHECK 5 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 5

**ESM-2 returns a 302 x 1280 tensor for a 300-residue protein. Which recipe gives the recommended per-protein vector?**

- **A)** Mean over all 302 rows, with the CLS and EOS rows included
- **B)** Take row 0 (CLS) alone, since it summarises the whole protein
- **C)** Mean over the 1280 features to get one value per residue
- **✓ D) Strip CLS and EOS, then mean over the 300 residue rows**

> Why: Strip CLS and EOS first, then mean-pool over residues; pooling before stripping contaminates the average.

<!--
Correct is D. The extra two rows are CLS and EOS, so slice h[1:-1] to get exactly the 300 residues, then average over the residue axis to get one 1280-d vector. A pools before stripping, which lets the special tokens contaminate the mean. B is a real option but usually weaker than the mean, so it is not the recommended recipe. C averages over the wrong axis and destroys the feature dimension, leaving 300 scalars rather than one protein vector. Next: what pooling costs, and which layer to take the vectors from.
-->

---

## Per-Residue Versus Per-Protein: What Pooling Costs

- Mean-pooling turns 300 x 1280 into 1 x 1280, a 300-fold compression
- You keep what kind of protein this is; you lose which residue mattered
- Residue-level tasks need residue-level vectors: contacts, sites, PTMs

![](img/03_protein_language_models/s33_img16.webp)

<!--
One forward pass gives you two products, and choosing between them is choosing your question. Per-residue embeddings keep one vector per position and are what residue-level tasks need: contact prediction, binding-site and catalytic-residue nomination, PTM site prediction. Per-protein embeddings come from mean-pooling those vectors, or less commonly from the CLS vector, and support whole-protein tasks: homology search, clustering, family and function classification. Be blunt about the cost. Averaging 300 vectors of length 1280 into one is a 300-fold compression, and what gets destroyed is exactly the positional information, so the pooled vector can tell you this looks like a serine hydrolase but it cannot tell you which serine. There is a second, subtler effect: because it is an average, a long protein with one small functional site dilutes that site's contribution, so pooled vectors are systematically less informative for long multi-domain chains, and if your Week 2 assessment trimmed a disordered tail, that trimming changes the pooled vector while leaving the per-residue rows for the folded core untouched. Both tensors are shipped to you today. Use the pooled one only for the whole-protein question of which relatives this protein has; every site nomination must come from the per-residue tensor.

CLS-token pooling exists as an alternative, but it is usually weaker than the mean.
-->

---

## Layer Choice: Middle-to-Late Beats the Very Last

- The final layer is specialised for reconstructing masked tokens
- Middle-to-late layers carry the richest general structural signal
- Probe accuracy typically peaks around layers 20-30 of 33
- Record your layer: layer 24 and layer 33 are not comparable
- Why 'use the last layer' is a habit rather than a rule.

![](img/03_protein_language_models/s34_img17.webp)

<!--
Everyone defaults to the final layer because that is what last_hidden_state gives you, but think about what the final layer is for: it feeds the MLM head, so it is optimised to predict the identity of a masked token, which is a narrower job than describing a residue. Probing studies consistently find that general structural and functional information peaks earlier, in the middle-to-late blocks, somewhere around layers 20 to 30 of 33 for this checkpoint, and then dips slightly as the representation specialises for reconstruction. Treat the plotted values as the characteristic shape, not exact benchmarks. Two practical rules follow. First, if you have any labelled data at all, sweep two or three layers and pick with a validation split rather than by convention. Second, layer index is part of your method: a score from layer 24 and one from layer 33 are different measurements, so never mix them in one ranking and always state the layer in your results file. This is why you get two tensors this afternoon, layer 33 and layer 24, from the same forward pass. If your embedding-space reading changes between them, that is not a bug, it is the calibration you are being asked to notice, and the honest way to report a shortlist that depends on the layer is to say so.
-->

---

## PCA, t-SNE and UMAP on the Same Embeddings

- PCA to about 50 dimensions denoises, speeds up and stabilises UMAP
- Residues cluster by structural context with no structural label used
- UMAP distances are local: do not over-read global geometry

![](img/03_protein_language_models/s35_img18.png)

<!--
The visualisation recipe in the workshop is PCA to about 50 components, then UMAP to two dimensions, and the ordering is deliberate. PCA is a cheap linear denoiser: it strips low-variance directions that are mostly noise, cuts the input dimension from 1280 to 50 so the nearest-neighbour computation inside UMAP is far faster, and, because it fixes a deterministic basis first, it makes the resulting layout noticeably more stable across runs and seeds. Then read the plot honestly. What you should see is residues organising by structural context and local environment, helix interiors together, strand cores together, exposed loops elsewhere, even though no structural label was ever used in training or in the projection. That is the emergence claim made visible, and it is what you reproduce today: you will colour your own projection by secondary structure and by solvent accessibility computed from the reference structure you froze last week, which is the honest test of whether the organisation is really there in your protein or just in this idealised figure. The caveat: UMAP preserves local neighbourhoods, not global distances, so cluster separation on the page is not a metric. Never quantify anything from UMAP coordinates; quantify in the original embedding space, and use the picture only to generate the question.

The three panels show exactly the same 1,500 vectors (1280 dimensions, simulated here with three structural classes and some overlap) projected by PCA, by t-SNE and by UMAP; t-SNE and UMAP were run on the first 50 principal components. PCA is linear and deterministic: it keeps the global layout and the relative distances between group centres, but overlapping classes stay overlapped. t-SNE separates local neighbourhoods very well, yet the size of a blob and the gap between blobs carry no quantitative meaning. UMAP is faster, preserves more global structure than t-SNE, but its distances are still not metric, and results depend on n_neighbors and min_dist. Use PCA to check the global picture, t-SNE or UMAP to look for local groups, and never read a distance between two clusters off either of them. In the workshop, replace the simulated data with your own ESM-2 embeddings.
-->

---

## Quick Check 6 — Vote (A · B · C · D)

**In a UMAP of per-residue embeddings, clusters P and Q sit at opposite corners of the plot. What can you conclude?**

- **A)** They are more dissimilar than any pair of closer clusters
- **B)** Little about their true distance; measure in embedding space
- **C)** They must differ in secondary structure, helix versus strand
- **D)** The layout is unreliable because PCA was applied before UMAP

<!--
QUICK CHECK 6 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 6

**In a UMAP of per-residue embeddings, clusters P and Q sit at opposite corners of the plot. What can you conclude?**

- **A)** They are more dissimilar than any pair of closer clusters
- **✓ B) Little about their true distance; measure in embedding space**
- **C)** They must differ in secondary structure, helix versus strand
- **D)** The layout is unreliable because PCA was applied before UMAP

> Why: UMAP preserves local neighbourhoods, not global distances; quantify only in the original embedding space.

<!--
Correct is B. UMAP keeps local neighbourhoods but not global geometry, so separation on the page is not a metric; use the picture to generate a question and measure in the original embedding space. A over-reads global geometry, the exact trap on the slide. C jumps to one explanation: residues organise by structural context broadly, including burial and exposure, so a far cluster need not be a different secondary structure. D inverts the recipe: PCA to about 50 dimensions first makes the layout more stable, not less. Next section: scoring variants zero-shot.
-->

---

<!-- _class: lead -->

## Section 4 of 5 · Zero-shot variant scoring and contact prediction

*5 slides · 2 quick checks*

---

## Masked-Marginal Scoring, Defined Precisely

- Freeze everything; reuse the pretrained MLM head as a fitness proxy
- Mask position i, read 20 log-probabilities, score mutant minus wild type
- More negative means the model finds that substitution less tolerated

![](img/03_protein_language_models/s39_img19.webp)

<!--
This is the technical core of the lecture and it must be unambiguous, because it is exactly what produced the score matrix you will read this afternoon. Zero-shot variant effect prediction means no task-specific fine-tuning at all: we take the pretrained MLM head as it is and treat its learned amino-acid distribution as a proxy for evolutionary tolerance at that site. The procedure, from Meier et al., NeurIPS 2021: replace position i with MASK, run one forward pass, take the log-softmax over the 20 standard amino acids at position i, then score each candidate substitution as the mutant log-probability minus the wild-type log-probability. Note three things. The comparison is always mutant against wild type, at the same position, from the same distribution. The difference of logs is a log-likelihood ratio, so zero means the model is indifferent and negative means it prefers the wild type. And all 19 substitutions come out of that one masked pass, because the mask does not depend on which mutant you are scoring. Say the last point twice, because it sets the cost model: one masked pass per position, not per mutation, which is why a full 300-residue matrix is 300 passes and is a thing an instructor can ship you rather than something you wait for.
-->

---

## Worked Example: Scoring A45V in One Pass

![](img/03_protein_language_models/s40_img20.png)

<!--
Do this on the board slowly. Position 45, wild type alanine. Mask it, one forward pass, and the model's log-probability for alanine is minus 1.2, while for valine it is minus 3.4. The masked-marginal score is minus 3.4 minus minus 1.2, which is minus 2.2. Exponentiate to make it concrete: the model considers alanine about nine times more likely than valine at this site, so A45V is predicted intolerant and this position looks constrained. Sign conventions are where marks are lost, so say it twice: mutant first, wild type subtracted, more negative means more deleterious. A score near zero means the model is indifferent and the substitution is probably tolerated; a positive score means the model actually prefers the mutant, which happens and is interesting, often at positions where your particular sequence differs from the family consensus. Finally note the efficiency: we never computed anything valine-specific, so the other 18 substitutions are already in that same logit vector, free. One consistency check you can apply to any score matrix, including the one shipped to you: the wild-type cell in every row must be exactly zero, because the formula subtracts that number from itself. If it is not, the row is misaligned with the sequence.

On-slide summary (now shown in the figure): Wild type A45, mutant V: log P(A) = -1.2 and log P(V) = -3.4 when masked | Score = -3.4 - (-1.2) = -2.2, so V is predicted intolerant here | The other 18 substitutions read off the same logit vector for free
-->

---

## The Averaging Mistake, and Two Legitimate Variants

- Wrong: mutant minus the mean over all 20; it never uses the wild type
- Wild-type-marginal: no masking, one pass per sequence, cheaper but weaker
- Mutant-marginal or pseudo-likelihood scores whole mutant sequences

![](img/03_protein_language_models/s41_img21.png)

<!--
Pre-empt the mistake that recurs every year. Some students compute a residue's log-probability and subtract the mean log-probability over all 20 amino acids, then call it a variant score. It is not one. That quantity collapses every possible substitution into a single number about the position, and it never mentions a specific mutant or the wild type, so it simply cannot answer is A45V tolerated. Masked-marginal answers exactly that, per mutation, from one masked pass per position. Two genuine alternatives do exist and are worth naming. Wild-type-marginal reads the logits at the position without masking it, so a single forward pass scores every position in the sequence, which is very cheap, but the model can see the wild-type residue it is being asked about, which weakens the signal. Mutant-marginal, or pseudo-likelihood scoring, evaluates the entire mutant sequence and is expensive for many variants. Empirically masked-marginal correlates best with deep mutational scanning data, at the cost of one forward pass per scored position, which is why it is what we shipped. The last line on the bad list is the one that ruins reports: a score from one checkpoint and layer is not comparable with a score from another, so a table that mixes them is not a ranking of positions, it is a ranking of nothing.
-->

---

## Quick Check 7 — Vote (A · B · C · D)

**ESM-2 gives log P(A | masked) = -1.2 and log P(V | masked) = -3.4 at position 45, where wild type is A. What is the masked-marginal score for A45V?**

- **A)** -2.2, mutant minus wild type: predicted intolerant
- **B)** +2.2, wild type minus mutant: predicted tolerated
- **C)** -3.4, the mutant log-probability on its own
- **D)** -2.3, mutant minus the mean log-probability over all 20

<!--
QUICK CHECK 7 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: A.
-->

---

## Answer — Quick Check 7

**ESM-2 gives log P(A | masked) = -1.2 and log P(V | masked) = -3.4 at position 45, where wild type is A. What is the masked-marginal score for A45V?**

- **✓ A) -2.2, mutant minus wild type: predicted intolerant**
- **B)** +2.2, wild type minus mutant: predicted tolerated
- **C)** -3.4, the mutant log-probability on its own
- **D)** -2.3, mutant minus the mean log-probability over all 20

> Why: Score = log P(V) - log P(A) = -3.4 - (-1.2) = -2.2; negative means the model disfavours V at this site.

<!--
Correct is A: mutant minus wild type, -3.4 minus -1.2, gives -2.2, predicted intolerant. B has the right magnitude with the sign flipped, the most common implementation bug, which makes a plausible-looking heatmap that ranks tolerant substitutions as most damaging. C forgets that a bare log-probability is not a variant score: rare amino acids such as tryptophan would look deleterious everywhere. D is the averaging mistake in numerical disguise, close to the right value, which is why it survives code review. Ask what +0.4 would mean: the model prefers the mutant. Next: reading a full heatmap.
-->

---

## Reading a Mutation Heatmap on 12 Curated Positions

- Rows: the 10-15 positions you chose; columns: the 20 amino acids
- The boxed wild-type cell scores exactly zero by construction
- A dark row is intolerant to nearly everything: likely functional
- Chemically coherent rows reveal which constraint is being enforced
- Zero-shot scores for 12 candidate positions; dark rows mark intolerant residues.

![](img/03_protein_language_models/s44_img22.webp)

<!--
This is the artefact at the centre of the workshop, so learn to read it. Rows are your curated positions, columns the 20 amino acids, colour is the masked-marginal score. The boxed cell in each row is the wild-type residue and it is exactly zero by construction, because the formula subtracts its own log-probability. Now the interpretation. A row that is dark across almost every column is a position the model will not let you change, so it is a candidate catalytic or structurally critical residue and a strong entry for the shortlist. A row that is mostly pale is tolerant and a good site to diversify next week. Look also for chemically coherent patterns: a row dark everywhere except for other small residues suggests a packing constraint, while one that tolerates only negatives suggests an electrostatic requirement, and those readings are the difference between a heatmap and an argument. Twelve rows are 228 substitution scores; the full matrix you are given is 300 rows and about 5700 numbers, which nobody reads, and that is exactly why curating a dozen positions with a written reason is a skill rather than an inconvenience. Pick your twelve from conservation, known motifs and pocket proximity in your Week 2 structure before you look at any score, because a shortlist chosen after seeing the scores cannot be defended as independent evidence.
-->

---

## Contacts from Attention, Same Frozen Backbone

- Stack attention maps from all layers and heads as pair features
- A small logistic regression maps them to a contact probability
- Only that head is trained on structures; the language model stays frozen
- Off-diagonal spots are long-range pairs: your burial and degree proxy
- Predicted contact map from attention; contact degree per residue proxies burial.

![](img/03_protein_language_models/s45_img23.webp)

<!--
Contact prediction reuses the same backbone in a parallel way to variant scoring. For a chain of length L, every layer and head gives an L by L attention matrix, so stack them and each residue pair has a feature vector with one entry per head. Fit a logistic regression on those features against known contacts from PDB structures and you get a contact probability per pair. The language model itself is never fine-tuned on structural data; only the tiny head is trained, which is why this transfers so cheaply, and it is the concrete cash-out of Rao et al. 2020, transformer protein language models are unsupervised structure learners. Students who met MSA-based contact prediction last week will ask where the structural information comes from if ESM never sees an alignment, and the answer is a change of bookkeeping rather than of physics: two coupled MSA columns imply a contact, classical methods estimate those couplings per query at query time, and a language model instead compresses the same evolutionary statistics from hundreds of millions of sequences into its weights, so at inference a single unaligned sequence is enough. The trade-off is real. No per-query alignment means speed and coverage for orphan sequences, but a shallow-family query gets whatever the weights already encode and you cannot deepen an MSA to help it. Read the map the way you read any contact map: the diagonal is trivial, near-diagonal bands are secondary structure, and the information is in the long-range off-diagonal spots. This afternoon you compare exactly this map against the Cα contacts of the reference structure you froze in Week 2, and score precision on the top L over 5 long-range predictions. For the site-nomination task we mostly want the derived scalar, contact degree, the number of predicted partners per residue, which acts as a proxy for burial.
-->

---

## Quick Check 8 — Vote (A · B · C · D)

**ESM never sees an MSA at inference, yet its attention maps predict contacts. Where does that contact information come from?**

- **A)** A per-query alignment the model builds internally at inference
- **B)** Fine-tuning the whole language model on PDB structures
- **C)** Co-evolution statistics compressed into weights in pretraining
- **D)** Positional encodings that store typical fold distances

<!--
QUICK CHECK 8 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: C.
-->

---

## Answer — Quick Check 8

**ESM never sees an MSA at inference, yet its attention maps predict contacts. Where does that contact information come from?**

- **A)** A per-query alignment the model builds internally at inference
- **B)** Fine-tuning the whole language model on PDB structures
- **✓ C) Co-evolution statistics compressed into weights in pretraining**
- **D)** Positional encodings that store typical fold distances

> Why: Pretraining compresses evolutionary co-variation from millions of sequences into the weights; one sequence then suffices.

<!--
Correct is C. Coupled columns imply contacts; classical methods estimate couplings per query from an MSA at query time, while a language model compresses the same statistics from hundreds of millions of sequences into its weights. A is wrong: no alignment is built at inference, which is why a shallow family cannot be helped by deepening one. B is wrong: only a tiny logistic-regression head is trained on structures; the backbone stays frozen. D misreads rotary embeddings, which encode relative order, not distances. Next section: applying these signals to homology and site nomination.
-->

---

<!-- _class: lead -->

## Section 5 of 5 · Applications: homology, function, binding sites

*7 slides · 2 quick checks*

---

## Remote Homology Below the Twilight Zone

- Below roughly 20-25% identity, alignment scores stop being decisive
- Embedding cosine distance measures learned similarity, not identity
- Pool and cache each database sequence once; rank the query by cosine
- Sanity-check hits by fold or function, never by identity alone
- Illustrative curves: embeddings front-load hits

![](img/03_protein_language_models/s49_img24.png)

<!--
The twilight zone is an old observation with a precise meaning: as pairwise identity drops towards 20 to 25 percent, the score distributions for true homologues and for unrelated pairs overlap, so an alignment score can no longer separate them and you cannot assign significance. Below that band BLAST and HMMER-style profile methods lose sensitivity, and that is precisely where the interesting cases sit, remote homologues that share a fold and an active site while sharing almost no sequence. Two enzymes at 18 percent identity can share a mechanism while BLAST returns no significant hit. Protein language model embeddings help because they are not measuring identity: they encode learned structural and evolutionary similarity, so two proteins that fold the same way and do the same job land near each other in embedding space even when an alignment sees noise. The mechanics are pleasingly simple. Mean-pool each database sequence into a per-protein vector once and cache it, then for a new query compute one embedding and rank by cosine distance; cosine is the usual choice because vector norms vary with sequence length and you rarely want that in the comparison. This is also why the pooled representation is the right one for clustering and family classification, the other whole-protein tasks. Two disciplines to keep. Verify hits by fold, motif or function rather than by re-measuring the identity you deliberately stopped using, and remember that embedding neighbours can be close for uninteresting reasons, shared composition bias, low-complexity regions or similar length, so eyeball your top hits. And do not over-claim the zone: being below it does not mean unrelated, it means undetectable by identity, which is a statement about the method rather than about the proteins.
-->

---

## Triangulating Three Independent Signals

- Signal 1: strongly negative masked-marginal scores across substitutions
- Signal 2: high predicted contact degree, i.e. buried and tightly packed
- Signal 3: outlier or distinct-cluster membership in embedding space
- Catalytic residues usually show all three; noise rarely does
- No single signal is definitive; agreement of three rarely happens by chance.

![](img/03_protein_language_models/s50_img25.png)

<!--
Take a concrete case. A catalytic residue in an enzyme active site typically shows two things at once: very negative masked-marginal scores across nearly every substitution, because evolution has not tolerated changes there, and high predicted contact degree with substantial burial, because it sits in a packed pocket. Neither signal alone is definitive. Mutational intolerance also flags residues that are merely structurally critical, like a buried glycine at a tight turn, and high contact degree flags every buried residue in the protein whether or not it does anything. Add the third, independent view from section 3: does the residue sit as an outlier or in a distinct cluster in embedding space. The argument is statistical rather than mechanistic, since three signals derived from different aspects of the same frozen model rarely agree by chance, so their intersection is enriched for genuinely functional sites. Frame this for students as unsupervised evidence triangulation, and be clear that it produces a ranked hypothesis list, not an annotation. If your group has labels from anywhere, there is a cheaper fourth route worth knowing: a logistic regression or shallow MLP on the frozen 1280-d vectors trains in seconds from a few hundred labelled residues and flags catalytic, PTM and ligand-binding positions with no MSA and no structure as explicit input. Two warnings if you try it as take-home work: neighbouring residues in one protein are not independent samples, so split evaluation by protein or family, and a probe fitted on one fold will not transfer to another.
-->

---

## Quick Check 9 — Vote (A · B · C · D)

**A buried glycine at a tight turn has very negative scores and high contact degree, but no embedding-outlier flag. What is the best call?**

- **A)** A catalytic residue, since two strong signals are enough
- **B)** Likely structurally critical; weak evidence for a functional site
- **C)** Noise, since the masked-marginal scores must be unreliable here
- **D)** A tolerant position, suitable for diversifying next week

<!--
QUICK CHECK 9 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: B.
-->

---

## Answer — Quick Check 9

**A buried glycine at a tight turn has very negative scores and high contact degree, but no embedding-outlier flag. What is the best call?**

- **A)** A catalytic residue, since two strong signals are enough
- **✓ B) Likely structurally critical; weak evidence for a functional site**
- **C)** Noise, since the masked-marginal scores must be unreliable here
- **D)** A tolerant position, suitable for diversifying next week

> Why: Intolerance plus burial also flags structurally critical residues; only three-way agreement enriches for function.

<!--
Correct is B. Mutational intolerance flags structurally critical residues as well as functional ones, and high contact degree flags every buried residue, so without the independent embedding signal this looks like a structural glycine, not a nominated site. A treats two correlated signals as sufficient, which the triangulation argument rejects. C throws away a real signal: the scores are likely correct, they just answer a different question. D reverses the sign: very negative scores mean intolerant, so this is the last place to diversify. Next: turning the triangulation into a shortlist.
-->

---

## From 300 Residues to a Three-Site Shortlist

- Start from the full chain, end with a handful of defensible nominations
- Curate by conservation, motifs, pocket; then score, threshold, intersect
- The shortlist, not the raw heatmap, is what Week 4 consumes

![](img/03_protein_language_models/s53_img26.webp)

<!--
This is the shape of the workshop deliverable. You start with a 300-residue chain, which is 5700 possible single substitutions, and you have the whole matrix, so the constraint is attention rather than compute. Curate roughly 12 candidate positions using cheap prior information, conservation from an alignment you already have, known motifs, and proximity to the pocket you identified in Week 2, and write down why each was chosen, because that rationale is part of the result. Then read those rows, keep the ones that are strongly intolerant, intersect with high predicted contact degree, and finally require the embedding signal to agree. You will land on a handful of sites, each surviving with a stated reason. The numbers on this funnel are illustrative; your target will give different ones, and a funnel that ends with zero sites is a real result too, usually meaning your curation step rather than the model needs revisiting. Then name the artefact so nobody loses it: a ranked candidate-residue file for your team's target, one row per position, carrying the masked-marginal summary score, the predicted contact degree, the embedding flag and a one-line rationale, with residues numbered in the PDB frame of the reference you froze last week. Write the method into the header of the file itself rather than a lab notebook: esm2_t33_650M_UR50D with its revision pinned, the layer, mean pooling after stripping CLS and EOS, masked-marginal scoring, and the position list with its selection rationale. We used ESM embeddings is not a reproducible statement, because changing the checkpoint, the layer, the pooling or the scoring variant moves every number, sometimes enough to reorder the shortlist.
-->

---

## Evolutionary Constraint Is Not Thermodynamics

- pLM scores summarise what evolution kept, across whole databases
- They are not free energies, not rate constants, not binding affinities
- Every nomination is a hypothesis; Weeks 4-6 add structure and physics checks

![](img/03_protein_language_models/s54_img27.webp)

<!--
End on what these numbers are and are not, because this is the sentence that belongs in every report you write this term. A masked-marginal score is a language-model likelihood ratio. It reflects population-level evolutionary constraint learned from sequence databases, so it says this substitution is rare in the kinds of proteins the model has seen. It is not a folding free energy, not a change in melting temperature, not a kinetic rate, not a binding affinity, and it has never been calibrated against any assay on your protein. So a very negative score means an evolutionarily unusual substitution, which is often but not always a functionally damaging one, and the reverse also happens, since a tolerated-looking site can still be essential for something the training data never sampled. The stance that follows: zero-shot scores are noisy hypotheses that prioritise expensive follow-up, not validated functional annotations. It is also worth knowing that deleterious is not one quantity, because different tools answer different questions. ESM-1v, five 650M models averaged, is the purpose-built zero-shot version of what we did today. DeepSequence fits a VAE to one family's alignment and often wins when the alignment is deep, but must be refitted per family. AlphaMissense scores human missense pathogenicity, which is what clinicians cite and is silent on whether your engineered enzyme gets more stable. Never quote one score as if it answered another. Finally, watch the compounding on this plot: nominate a site at moderate confidence, use it as a design constraint, evaluate the design with another predictor, and the uncertainties multiply, so report the weakest link. Week 4 onwards is where the structural and physical sanity checks come in.
-->

---

## 5

![](img/03_protein_language_models/s55_img28.png)

- Foldseek: Structure Search via a Learned 3Di Alphabet
- Encodes each residue's tertiary contact as one of 20 “3Di” states — structure becomes a sequence
- Then searches at sequence speed: ~10,000× faster than TM-align or DALI, with similar sensitivity
- Searches the PDB and all of AlphaFold DB; built into the AFDB website
- LoL-align (2026) adds a sensitive probabilistic alignment, built into Foldseek
- Foldseek: search.foldseek.com · github.com/steineggerlab/foldseek
- LoL-align: nature.com/articles/s41592-026-03249-w

<!--
van Kempen et al., Nat Biotechnol 2024. The 3Di alphabet is a learned structural alphabet (a VQ-VAE over each residue's nearest-neighbour geometry), so a 3D fold is rewritten as a 20-letter sequence and searched with MMseqs2. Use Foldseek to find remote structural homologs that sequence search misses; ProstT5 translates sequence to 3Di and Foldseek-Cluster groups the whole AFDB.

LoL-align: Reifenrath, Söding & Steinegger, Nat Methods 2026. A distance-based probabilistic aligner (Local Log-odds score) used as the accurate alignment step after the Foldseek 3Di prefilter; ~7-10% more sensitive than DALI/TM-align on single domains, ~50% better on full-length AFDB searches.
-->

---

## 5

![](img/03_protein_language_models/s56_img29.png)

- LoL-align: Local Log-odds Structure Alignment
- Distance-based: iteratively optimises a novel Local-Log-odds (LoL) score
- LoL-score: evidence that a residue pair is homologous, from C-alpha distances within 20 Å
- About 5x faster than TM-align and 20x faster than Dali, with higher sensitivity on SCOPe40
- Refines Foldseek prefilter hits: use it from Foldseek (alignment type 3) or the web server
- LoL-align: nature.com/articles/s41592-026-03249-w
- Preprint: biorxiv.org/content/10.1101/2025.11.24.690091v1

<!--
LoL-align (Reifenrath, Soding and Steinegger, Nature Methods 2026) is a structure aligner built on a Local-Log-odds score. Unlike TM-align it does not superimpose the structures in 3D; it works on C-alpha to C-alpha distances, which makes it more tolerant of conformational flexibility. Walk the loop: seed from the top ten aligned 7-mers and refine the best three; compute the LoL-score matrix for the current anchors (distances within a 20 angstrom neighbourhood); run a Forward-Backward alignment whose match scores sum 3Di and amino-acid substitution scores, giving posterior alignment probabilities; add residues above a probability threshold to the anchor set; repeat until nothing new is added. Reported on SCOPe40 superfamily level: about 10 percent higher average sensitivity than TM-align and 7 percent higher than Dali, and roughly five times faster than TM-align and twenty times faster than Dali. It is available inside Foldseek, where it re-aligns the top prefilter hits. The figure is redrawn from the workflow described in the paper, not copied from it.
-->

---

## 5

![](img/03_protein_language_models/s57_img30.png)

- AlphaFind: Embedding Search Across All of AlphaFold DB
- Turns each structure into a learned descriptor vector and searches by approximate nearest neighbour
- Query by UniProt or PDB ID, or an uploaded model; similar folds across 200M+ AFDB in seconds
- v2 adds domain-level search over TED domains — match a domain across different structural contexts
- AlphaFind v2: alphafind.ics.muni.cz
- Paper (NAR 2026): doi.org/10.1093/nar/gkag372

<!--
Procházka et al., Nucleic Acids Res 2024 (W182–W186); v2 2026. A Czech tool (Masaryk University / ELIXIR CZ). It complements Foldseek: instead of a 3Di alignment it stores one learned vector per structure and does approximate-nearest-neighbour search, so a whole-proteome query returns in under a second. v2 searches TED domains, matching a domain even when it sits in a different overall structure.
-->

---

## Quick Check 10 — Vote (A · B · C · D)

**A substitution scores -4.0 by masked-marginal scoring with ESM-2. Which statement is defensible?**

- **A)** It destabilises folding by about 4 kcal/mol
- **B)** It lowers binding affinity roughly e^4-fold
- **C)** It is pathogenic in humans, as a clinical score would state
- **D)** It is evolutionarily unusual: a hypothesis for follow-up

<!--
QUICK CHECK 10 — ask the room to vote (show of hands, A–D cards or a polling app). Allow about 45–60 seconds, ask one or two students to justify their choice, then advance to the answer slide.

Correct answer: D.
-->

---

## Answer — Quick Check 10

**A substitution scores -4.0 by masked-marginal scoring with ESM-2. Which statement is defensible?**

- **A)** It destabilises folding by about 4 kcal/mol
- **B)** It lowers binding affinity roughly e^4-fold
- **C)** It is pathogenic in humans, as a clinical score would state
- **✓ D) It is evolutionarily unusual: a hypothesis for follow-up**

> Why: A masked-marginal score is a likelihood ratio reflecting evolutionary constraint, not a free energy or clinical label.

<!--
Correct is D. The score is a log-likelihood ratio: the model finds the mutant far less likely than the wild type in proteins it has seen, which prioritises follow-up but is not a validated annotation. A treats a likelihood ratio as a folding free energy, and it has never been calibrated against any assay on your protein. B exponentiates correctly but attaches the ratio to affinity, a quantity the model never saw. C swaps in a different question: human missense pathogenicity is what AlphaMissense scores. Next: the takeaways, and this afternoon's reading of the shipped matrices.
-->

---

## Key Takeaways

*If you remember nothing else from today, remember these.*

- ✓ One frozen ESM-2 yields three signals: embeddings, mutation tolerance and predicted contacts
- ✓ Masked-marginal score is log P(mutant) minus log P(wild type) at one masked position
- ✓ Never average over all 20 amino acids: that never compares the mutant with the wild type
- ✓ Pool to one vector only for whole-protein questions; site calls need per-residue vectors
- ✓ A likelihood ratio is not a stability or affinity change, and it fits no assay on your protein
- ✓ Record checkpoint, layer, pooling and scoring variant or the result is irreproducible

<!--
Close the lecture on these. Each one maps back to a section.
-->

---

## Week 3 Workshop — Workshop: Read the Three Signals, Then Nominate Sites

- Inference is precomputed: embeddings, the full score matrix and the contact map are shipped
- Project the per-residue embeddings and read them against your Week 2 structure
- Curate twelve positions with written reasons before you look at a single score
- Leave with a ranked hotspot file, headed by its method, that Week 4 conditions on

<!--
So: one frozen model, three signals, and a scoring formula that is a likelihood ratio rather than a measurement. This afternoon you do the reading. We are not running ESM-2, because a checkpoint download plus 300 masked forward passes plus a UMAP fit does not fit in ninety minutes and the waiting is not the skill. You get the per-residue and per-protein embeddings for the reference sequence you froze last week, at layer 33 and at layer 24, the complete 300 by 20 masked-marginal score matrix with every wild-type cell at zero, and the attention-derived contact map alongside the Cα contacts of your own reference structure. Six steps. Check the shapes and reconcile the FASTA and PDB index frames, because every wrong residue number this term starts there. Project the embeddings and colour them by secondary structure and solvent accessibility to see whether the organisation is real in your protein. Curate twelve positions and write one line of justification for each, before you look at any score, and we will test that curation against random position sets. Read your rows of the score matrix. Judge the contact map against the structure and derive contact degree. Then fuse the three signals, label each nominated residue fix, diversify or hotspot, and package the file with checkpoint, layer, pooling and scoring variant in its header. That file is what next week's generative design run conditions on, so a nomination you cannot defend out loud does not belong in it. Running the model on your own sequence is the take-home extension.
-->

---

## Key References

- Rives, A. et al. (2021). Biological structure and function emerge from scaling unsupervised learning to 250 million protein sequences. PNAS 118(15). (ESM-1/ESM-1b)
- Meier, J. et al. (2021). Language models enable zero-shot prediction of the effects of mutations on protein function. NeurIPS 34. (ESM-1v; masked-marginal scoring)
- Devlin, J. et al. (2019). BERT: pre-training of deep bidirectional transformers for language understanding. NAACL-HLT 2019, 4171-4186. (masked-language-model objective)
- Rao, R. et al. (2020). Transformer protein language models are unsupervised structure learners. ICML/bioRxiv. (attention-map contact prediction)
- Lin, Z. et al. (2023). Evolutionary-scale prediction of atomic level protein structure with a language model. Science 379(6637). (ESM-2 / ESMFold)
- Vig, J. et al. (2021). BERTology meets biology: interpreting attention in protein language models. ICLR 2021.
- Hayes, T. et al. (2024). Simulating 500 million years of evolution with a language model. bioRxiv / Science. (ESM-3)
- van Kempen, M. et al. (2024) Fast and accurate protein structure search with Foldseek. Nat Biotechnol 42, 243–246.
- Procházka, D. et al. (2024) AlphaFind: discover structure similarity across the proteome in AlphaFold DB. Nucleic Acids Res 52, W182–W186.
- Reifenrath, L., Söding, J. & Steinegger, M. (2026) LoL-align: sensitive and fast probabilistic protein structure alignment. Nat Methods.
