# MUNI C3760 — AI in Structural Bioinformatics

Masaryk University (Faculty of Science, Brno) · Course **C3760**  
Lecturer: doc. RNDr. Karel Berka, Ph.D. (Department of Physical Chemistry, Palacký University Olomouc · Chemical Data Lab)

## Course Overview

A 7-week project-driven course (**90-minute lecture + 90-minute workshop per week**) in which student teams pick one protein target in Week 1 and carry it through structure prediction, protein language models, generative design, docking, virtual screening, and molecular dynamics to an integrative Week 7 capstone.

- **Structure:** three two-week modules plus an integrative capstone.
- **Lectures:** interactive decks (5 sections, ~24–25 content slides per week, opening ABCD warm-up and two ABCD quick checks per section with speaker notes).
- **Workshops:** 6-step Jupyter notebooks with pre-computed heavy inputs so lab time focuses on scientific interpretation, uncertainty analysis, and defensible decision-making.

## Weekly Schedule & Materials

| Week | Module | Lecture Slides (Marp) | Workshop Notebook | Open in Colab |
| --- | --- | --- | --- | --- |
| 01 | M1: Structure Prediction & Confidence | [Foundations: Protein Structure, ML Essentials, and Project Launch](slides/01_foundations_ml.md) | [Week01_Workshop.ipynb](labs/Week01_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week01_Workshop.ipynb) |
| 02 | M1: Structure Prediction & Confidence | [Predicting Structures and Judging Whether to Trust Them](slides/02_structure_prediction.md) | [Week02_Workshop.ipynb](labs/Week02_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week02_Workshop.ipynb) |
| 03 | M2: Representation & Generative Design | [Protein Language Models and Learned Representations](slides/03_protein_language_models.md) | [Week03_Workshop.ipynb](labs/Week03_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week03_Workshop.ipynb) |
| 04 | M2: Representation & Generative Design | [Generative Design: Diffusion, Sequence Design and Biosecurity](slides/04_generative_design.md) | [Week04_Workshop.ipynb](labs/Week04_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week04_Workshop.ipynb) |
| 05 | M3: Docking & Simulation | [Docking and Structure-Based Virtual Screening](slides/05_docking_virtual_screening.md) | [Week05_Workshop.ipynb](labs/Week05_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week05_Workshop.ipynb) |
| 06 | M3: Docking & Simulation | [Molecular Dynamics and Machine-Learned Potentials](slides/06_molecular_dynamics_mlip.md) | [Week06_Workshop.ipynb](labs/Week06_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week06_Workshop.ipynb) |
| 07 | Capstone | [Integrative Capstone: Assembling and Defending the Pipeline](slides/07_integrative_capstone.md) | [Week07_Workshop.ipynb](labs/Week07_Workshop.ipynb) | [Colab](https://colab.research.google.com/github/KarelBerka/lecture-AI-Structural-Bioinformatics/blob/main/labs/Week07_Workshop.ipynb) |

## Syllabus, Setup & Pre-computed Inputs

- **Full syllabus:** [`labs/Syllabus.md`](labs/Syllabus.md)
- **Week 1 target shortlist:** [`labs/shortlist.md`](labs/shortlist.md)
- **MetaCentrum JupyterHub & Conda setup:** [`labs/SETUP_MetaCentrum.md`](labs/SETUP_MetaCentrum.md) · [`labs/environment.yml`](labs/environment.yml)
- **Shared workshop helpers:** [`labs/course_utils.py`](labs/course_utils.py) (environment check, bundle unpacking, Mol\* 3D viewer, AF3/ESMFold/TM-align helpers — keeps every notebook concise).
- **Pre-computed inputs guide:** [`labs/PRECOMPUTED_INPUTS.md`](labs/PRECOMPUTED_INPUTS.md)
  - **Weeks 2–7 (ready on MetaCentrum & 1-click Colab):** compact pre-computed data bundles [`week02.zip`](labs/data/week02.zip)–[`week07.zip`](labs/data/week07.zip) are unpacked automatically by the Setup cell in every notebook (found locally in `labs/data/` on MetaCentrum or downloaded automatically from GitHub in Google Colab).
  - **Regenerating bundles on your own target:** use `week03_precompute.py`–`week07_precompute.py` in [`labs/data/`](labs/data/).
- **7-week vs. 10-week scope notes:** [`labs/CUT_LOG.md`](labs/CUT_LOG.md)

## Reading List & Citations

61 verified primary works grouped by week with DOIs and open-access status:

- Readable list: [`labs/Literature_List.md`](labs/Literature_List.md)
- Machine-readable exports: [`labs/literature/references.bib`](labs/literature/references.bib) · [`labs/literature/literature.json`](labs/literature/literature.json)

## License

- Lecture slides, syllabus, and original figures: [CC BY 4.0](LICENSE)
- Code, Jupyter notebooks, and precompute scripts: [MIT](LICENSE-CODE)
