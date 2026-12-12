# Running these workshops on MetaCentrum JupyterHub

The notebooks were modernised so that nothing depends on `py3Dmol` being importable: 3D views use
**Mol\*** loaded in the browser (no Python package), and figures are shown with a `show()` helper that
works even where inline plotting is misconfigured. The remaining requirement is a **Python ≥ 3.10
kernel** with the scientific packages. The default JupyterHub kernel is Python 3.6 and is too old.

## 1. Build the course kernel (once)

Open a **Terminal** in JupyterLab (File ▸ New ▸ Terminal) and run:

```bash
# conda/mamba is available on the hub images
conda env create -f environment.yml        # from the folder holding environment.yml
# or, if that is slow:  mamba env create -f environment.yml

conda activate ai4strucbio
python -m ipykernel install --user --name ai4strucbio --display-name "Python (ai4strucbio)"
```

`ipykernel` + `nb_conda_kernels` are already in `environment.yml`, which is what makes the kernel
show up in Jupyter. Your home (`/home/jovyan`) is persistent, so you do this **once**.

## 2. Pick the kernel in each notebook

Open any `Week01_Workshop.ipynb`–`Week07_Workshop.ipynb`, then **Kernel ▸ Change Kernel… ▸ Python (ai4strucbio)**.
Run the first cell (**Setup**): it imports [`course_utils.py`](course_utils.py) (auto-fetched on Google Colab if opened standalone), checks packages/tools, and unpacks that week's pre-computed bundle (`data/week02.zip`–`data/week07.zip`) automatically.

- `MISSING` Python package → verify you selected **Python (ai4strucbio)** (or run the printed `%pip install ...` command).
- `CLI tools: ...=fallback` (`mkdssp`, `TMalign`, `mmtbx.clashscore`) → **not fatal**: each notebook has a built-in Python fallback (`tmtools` or Kabsch for TM-align, PDB header fallback for DSSP, heavy-atom fallback for clashes).
- **Google Colab fallback:** every notebook can also be opened directly in Google Colab — `course_utils.py` and the matching `week02.zip`–`week07.zip` download automatically and lightweight missing packages (`biopython`, `biotite`, `rdkit`, `MDAnalysis`) install cleanly.

## 3. If you cannot build a new kernel

Install into the default kernel from inside the notebook, then **restart the kernel**:

```python
%pip install --user biotite umap-learn MDAnalysis rdkit metapredict
```

Use `%pip` (not `!pip`): it installs into the kernel actually running the notebook. Note that on
Python 3.6 some packages (biotite, recent MDAnalysis, umap-learn) will not install — that is exactly
why the course kernel above exists.

## What changed vs. the originals

- `py3Dmol` / PyMOL / ChimeraX views → **Mol\*** in the notebook, fed from public URLs (RCSB for PDB
  IDs, AlphaFold DB for your UniProt accession). For a **local** file — your own model, a docking
  pose, an MD frame — drag it onto <https://molstar.org/viewer>.
- Every plot is followed by `show()`, so figures appear even if `%matplotlib inline` alone fails.
- `mkdssp`, `TMalign`, `mmtbx.clashscore` each gained an approximate fallback so a missing binary
  no longer blocks the session.
- Two code bugs fixed in Week 6 (undefined `subset_topologies`; the GBSA ligand term now handled
  explicitly rather than crashing on a protein-only force field).
- No course-framework references in the self-check cells.

Files are named `_2` (and `Week01_..._7`) next to the originals, which are left untouched.
