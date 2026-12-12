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

Open a `WeekNN_Workshop_*.ipynb`, then **Kernel ▸ Change Kernel… ▸ Python (ai4strucbio)**.
Run the first cell (**Setup — run this first**). It prints a line per package/tool/input file:

```
ok       numpy              1.26.4
MISSING  metapredict        pip install --user metapredict
MISSING  TMalign            (command-line tool)
input files: all 5 present
```

- `MISSING` Python package → `pip install --user <name>` in the terminal (or add it to the env).
- `MISSING` command-line tool (`mkdssp`, `TMalign`, `mmtbx.clashscore`) → **not fatal**: each
  notebook has an **approximate built-in fallback** and says so in its output. For publication-grade
  numbers use the web servers (MolProbity, TM-align) named in the relevant step.
- `input files MISSING` → you don't have the instructor's pre-computed bundle for that week in the
  working directory. Download it and re-run.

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
