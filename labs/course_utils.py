"""Shared lightweight helpers for MUNI C3760 (AI in Structural Bioinformatics) workshops.

Used on MetaCentrum JupyterHub (preinstalled `ai4strucbio` conda kernel) and as a
1-click fallback in Google Colab. Keeps every workshop notebook short and readable.
"""

from __future__ import annotations

import glob
import html
import importlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import warnings
import zipfile

import matplotlib.pyplot as plt
from IPython.display import HTML, Image, display

warnings.filterwarnings("ignore", message="Consider using IPython.display.IFrame")

REPO_RAW = (
    "https://raw.githubusercontent.com/"
    "KarelBerka/lecture-AI-Structural-Bioinformatics/main/labs"
)

PIP_NAMES = {
    "Bio": "biopython",
    "sklearn": "scikit-learn",
    "umap": "umap-learn",
    "PIL": "pillow",
    "yaml": "pyyaml",
    "MDAnalysis": "MDAnalysis",
    "rdkit": "rdkit",
}

MOLSTAR_CDN = "https://cdn.jsdelivr.net/npm/molstar@5.11.0/build/viewer"
PLDDT_BANDS = [
    (90, 101, "#0053D6"),
    (70, 90, "#65CBF3"),
    (50, 70, "#FFDB13"),
    (0, 50, "#FF7D45"),
]


# ---------------------------------------------------------------------------
# Environment, plotting, subprocess, and data-bundle helpers
# ---------------------------------------------------------------------------

def in_colab() -> bool:
    return "google.colab" in sys.modules


def show(dpi: int = 110) -> None:
    """Render the active matplotlib figure as PNG (works even if inline backend fails)."""
    buf = io.BytesIO()
    plt.gcf().savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
    plt.close()
    display(Image(buf.getvalue()))


def run(cmd, **kw):
    """Run a subprocess and return CompletedProcess with text stdout/stderr."""
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def _find_zip(name: str, depth: int = 3) -> str | None:
    cands = (
        [name, os.path.join("data", name)]
        + [os.path.join(*([".."] * i), name) for i in range(1, depth + 1)]
        + [os.path.join(*([".."] * i), "data", name) for i in range(1, depth + 1)]
        + [os.path.expanduser(f"~/Downloads/{name}"), os.path.expanduser(f"~/{name}")]
    )
    for p in cands:
        if os.path.isfile(p):
            return p
    return None


def unpack_bundle(
    zip_name: str,
    dest: str,
    marker: str | None = None,
    force: bool = False,
    url: str | None = None,
) -> str | None:
    """Locate (or download from GitHub) a workshop zip bundle and unpack it into `./<dest>/`."""
    if not force and marker and glob.glob(marker, recursive=True):
        print(f"data: {dest}/ already ready (set force=True to re-extract)")
        return dest

    zip_path = _find_zip(zip_name)
    if zip_path is None:
        dl_url = url or f"{REPO_RAW}/data/{zip_name}"
        print(f"downloading {zip_name} from GitHub ...")
        urllib.request.urlretrieve(dl_url, zip_name)
        zip_path = zip_name

    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if not n.startswith(("__MACOSX/", "."))]
        tops = {n.split("/")[0] for n in names if n}
        target = "." if tops == {dest} else dest
        os.makedirs(target, exist_ok=True)
        extracted = 0
        for n in names:
            if os.path.isabs(n) or ".." in n.split("/"):
                continue
            z.extract(n, target)
            if not n.endswith("/"):
                extracted += 1
    size_mb = os.path.getsize(zip_path) / 1e6
    print(f"data: unpacked {zip_path} ({size_mb:.2f} MB, {extracted} files) -> {dest}/")
    return dest


def setup(
    week: int,
    packages: tuple[str, ...] = (),
    tools: tuple[str, ...] = (),
    zip_name: str | None = None,
    dest: str | None = None,
    marker: str | None = None,
    check_files: tuple[str, ...] = (),
    colab_pip: tuple[str, ...] = (),
    force_unpack: bool = False,
) -> None:
    """One-call workshop setup: verify kernel, install light deps on Colab, unpack data."""
    env_label = "Google Colab" if in_colab() else "Jupyter / local"
    py = sys.version.split()[0]
    warn = "  <-- OLD kernel! Switch to 'Python (ai4strucbio)' (see SETUP_MetaCentrum.md)" if sys.version_info < (3, 9) else ""
    print(f"Week {week:02d} setup | Python {py} ({env_label}){warn}")

    # On Colab, silently install lightweight missing packages automatically.
    # On MetaCentrum, the prebuilt `ai4strucbio` kernel already has them.
    if in_colab() and colab_pip:
        to_install = []
        for mod in colab_pip:
            try:
                importlib.import_module(mod)
            except Exception:
                to_install.append(PIP_NAMES.get(mod, mod))
        if to_install:
            print("Colab: installing", ", ".join(to_install), "...")
            r = run([sys.executable, "-m", "pip", "install", "-q", *to_install])
            if r.returncode != 0:
                print("  pip warning:", (r.stderr or r.stdout)[-300:])
            importlib.invalidate_caches()

    missing_pkgs = []
    ok_pkgs = []
    for m in packages:
        try:
            mod = importlib.import_module(m)
            ver = getattr(mod, "__version__", "")
            ok_pkgs.append(f"{m} {ver}".strip())
        except Exception:
            missing_pkgs.append(m)
    if ok_pkgs:
        print("packages ok:", ", ".join(ok_pkgs))
    if missing_pkgs:
        pip_list = " ".join(PIP_NAMES.get(m, m) for m in missing_pkgs)
        print(f"MISSING packages: {', '.join(missing_pkgs)}")
        print(f"  -> On MetaCentrum: select kernel 'Python (ai4strucbio)' (SETUP_MetaCentrum.md)")
        print(f"  -> Or run: %pip install {pip_list}")

    if tools:
        t_status = [f"{t}={'ok' if shutil.which(t) else 'fallback'}" for t in tools]
        print("CLI tools:", ", ".join(t_status))

    if zip_name:
        target_dir = dest or f"week{week:02d}"
        unpack_bundle(zip_name, target_dir, marker=marker, force=force_unpack)

    if check_files:
        missing_f = [
            f for f in check_files
            if not (glob.glob(f, recursive=True) if ("*" in f or "?" in f) else os.path.exists(f))
        ]
        if missing_f:
            print("MISSING input files:", ", ".join(missing_f))
        else:
            print(f"inputs ok: all {len(check_files)} required patterns found")


# ---------------------------------------------------------------------------
# Mol* interactive 3D viewer (CDN, zero Python dependencies)
# ---------------------------------------------------------------------------

def N(kind: str, params: dict | None = None, *children) -> dict:
    node = {"kind": kind, "params": params or {}}
    if children:
        node["children"] = list(children)
    return node


def mol(url: str, fmt: str, *components) -> dict:
    return N(
        "download",
        {"url": url},
        N("parse", {"format": fmt}, N("structure", {"type": "model"}, *components)),
    )


def rcsb(pdb_id: str) -> str:
    return f"https://files.rcsb.org/download/{pdb_id.upper()}.cif"


def afdb(uniprot: str, key: str = "cifUrl") -> str:
    """Resolve current AlphaFold DB URL for a UniProt accession."""
    try:
        api = f"https://alphafold.ebi.ac.uk/api/prediction/{uniprot}"
        return json.loads(urllib.request.urlopen(api, timeout=30).read().decode())[0][key]
    except Exception as e:
        print(f"AlphaFold DB API unreachable ({e}); falling back to v4/v6 URL guess")
        return f"https://alphafold.ebi.ac.uk/files/AF-{uniprot}-F1-model_v4.cif"


def comp(selector, *children) -> dict:
    return N("component", {"selector": selector}, *children)


def rep(kind: str = "cartoon", color: str | None = None, by=(), **params) -> dict:
    params["type"] = kind
    colors = ([N("color", {"color": color})] if color else []) + [
        N("color", {"color": c, "selector": s}) for c, s in by
    ]
    return N("representation", params, *colors)


def res(chain: str, *numbers) -> list[dict]:
    return [{"auth_asym_id": chain, "auth_seq_id": int(n)} for n in numbers]


def span(chain: str, first: int, last: int) -> dict:
    return {"auth_asym_id": chain, "beg_auth_seq_id": int(first), "end_auth_seq_id": int(last)}


def label(text: str) -> dict:
    return N("label", {"text": text})


def focus() -> dict:
    return N("focus")


def plddt_colours(resnums, plddt, chain: str = "A") -> list:
    out = []
    for lo, hi, col in PLDDT_BANDS:
        sel = [span(chain, r, r) for r, p in zip(resnums, plddt) if lo <= p < hi]
        if sel:
            out.append((col, sel))
    return out


def molstar(*nodes, height: int = 460) -> None:
    """Display a MolViewSpec scene in an embedded Mol* iframe."""
    scene = {"kind": "single", "metadata": {"version": "1.8"}, "root": N("root", None, *nodes)}
    page = (
        f'<!DOCTYPE html><html><head><link rel="stylesheet" href="{MOLSTAR_CDN}/molstar.css">'
        f'<script src="{MOLSTAR_CDN}/molstar.js"></script>'
        '<style>html,body{margin:0;height:100%}#app{position:absolute;inset:0}</style></head>'
        '<body><div id="app"></div><script>'
        "molstar.Viewer.create('app',{layoutIsExpanded:false,layoutShowControls:false,"
        "layoutShowLog:false,layoutShowSequence:true,viewportShowExpand:true})"
        f".then(v=>v.loadMvsData({json.dumps(json.dumps(scene))},'mvsj'))"
        ".catch(e=>document.body.innerHTML='<pre>Mol* failed: '+e+'</pre>');"
        "</script></body></html>"
    )
    display(HTML(f'<iframe srcdoc="{html.escape(page)}" style="width:100%;height:{height}px;border:0"></iframe>'))


def show_local_structure(path: str, height: int = 440) -> None:
    """Display a local .pdb or .cif file directly inside Mol* (requires CDN JS in browser)."""
    fmt = "mmcif" if path.lower().endswith((".cif", ".mmcif")) else "pdb"
    with open(path, encoding="utf-8", errors="ignore") as fh:
        data = fh.read()
    page = (
        f'<!DOCTYPE html><html><head><link rel="stylesheet" href="{MOLSTAR_CDN}/molstar.css">'
        f'<script src="{MOLSTAR_CDN}/molstar.js"></script>'
        '<style>html,body{margin:0;height:100%}#app{position:absolute;inset:0}</style></head>'
        '<body><div id="app"></div><script>'
        "molstar.Viewer.create('app',{layoutIsExpanded:false,layoutShowControls:false,"
        "layoutShowLog:false,layoutShowSequence:true,viewportShowExpand:true})"
        f".then(v=>v.loadStructureFromData({json.dumps(data)},{json.dumps(fmt)}))"
        ".catch(e=>document.body.innerHTML='<pre>Mol* failed: '+e+'</pre>');"
        "</script></body></html>"
    )
    display(HTML(f'<iframe srcdoc="{html.escape(page)}" style="width:100%;height:{height}px;border:0"></iframe>'))


# ---------------------------------------------------------------------------
# Structure & confidence helpers (shared across Weeks 1–4)
# ---------------------------------------------------------------------------

def parse_structure(path: str, name: str = "m"):
    from Bio.PDB import MMCIFParser, PDBParser
    parser = MMCIFParser(QUIET=True) if path.lower().endswith((".cif", ".mmcif")) else PDBParser(QUIET=True)
    return parser.get_structure(name, path)


def chain_sequence(structure, chain: str = "A") -> str:
    from Bio.Data.PDBData import protein_letters_3to1 as map31
    return "".join(
        map31.get(r.get_resname(), "X")
        for r in structure[0][chain]
        if r.id[0] == " " and r.get_resname() != "UNK"
    )


def _plddt_from_bfactors(structure, chain: str = "A"):
    import numpy as np
    rn, pl = [], []
    for r in structure[0][chain]:
        if r.id[0] == " " and r.has_id("CA"):
            rn.append(r.id[1])
            pl.append(r["CA"].get_bfactor())
    return np.array(rn), np.array(pl)


def find_week02_runs(root: str = "week02"):
    """Discover AF3 run directories (most complete first) and ESMFold PDBs under `root`."""
    af3, esm = [], []
    for d, _, files in os.walk(root):
        if any(f.endswith("_model.cif") for f in files) and not os.path.basename(d).startswith("seed-"):
            af3.append(d)
        esm += [os.path.join(d, f) for f in files if f.endswith(".pdb") and "esm" in d.lower()]

    def completeness(d):
        has_sum = bool(glob.glob(os.path.join(d, "*_summary_confidences.json")))
        has_pae = any(
            not f.endswith("_summary_confidences.json")
            for f in glob.glob(os.path.join(d, "*_confidences.json"))
        )
        has_seeds = bool(glob.glob(os.path.join(d, "seed-*_sample-*", "*_model.cif")))
        return -(has_sum + has_pae + has_seeds), d

    return sorted(set(af3), key=completeness), sorted(set(esm))


def load_af3(run_dir: str, chain: str = "A") -> dict:
    """Load an AlphaFold3 output directory (model.cif, pLDDT, PAE, per-sample summaries)."""
    import numpy as np

    samples = []
    for f in sorted(glob.glob(os.path.join(run_dir, "seed-*_sample-*", "*_summary_confidences.json"))):
        s = json.load(open(f))
        samples.append(dict(
            sample=os.path.basename(os.path.dirname(f)),
            ptm=s.get("ptm"),
            iptm=s.get("iptm"),
            ranking_score=s.get("ranking_score"),
            has_clash=s.get("has_clash"),
            fraction_disordered=s.get("fraction_disordered"),
            cif=f.replace("_summary_confidences.json", "_model.cif"),
        ))
    samples.sort(key=lambda r: (r["ranking_score"] is None, -(r["ranking_score"] or 0)))

    cifs = sorted(glob.glob(os.path.join(run_dir, "*_model.cif"))) or [r["cif"] for r in samples]
    assert cifs, f"No *_model.cif found in {run_dir}"
    model_cif = cifs[0]
    sum_path = model_cif.replace("_model.cif", "_summary_confidences.json")
    conf_path = model_cif.replace("_model.cif", "_confidences.json")
    if not os.path.exists(sum_path) and samples:
        model_cif = samples[0]["cif"]
        sum_path = model_cif.replace("_model.cif", "_summary_confidences.json")
        conf_path = model_cif.replace("_model.cif", "_confidences.json")

    st = parse_structure(model_cif, "af3")
    rn, pl = _plddt_from_bfactors(st, chain)
    summary = json.load(open(sum_path)) if os.path.exists(sum_path) else {}
    pae = tok_res = tok_ch = None
    if os.path.exists(conf_path):
        c = json.load(open(conf_path))
        pae = np.asarray(c["pae"])
        tok_res = np.asarray(c["token_res_ids"])
        tok_ch = np.asarray(c["token_chain_ids"])
    return dict(
        model_cif=model_cif,
        structure=st,
        resnum=rn,
        plddt=pl,
        seq=chain_sequence(st, chain),
        summary=summary,
        samples=samples,
        pae=pae,
        token_res_ids=tok_res,
        token_chain_ids=tok_ch,
    )


def load_esmfold(pdb_path: str, chain: str = "A") -> dict:
    st = parse_structure(pdb_path, "esm")
    rn, pl = _plddt_from_bfactors(st, chain)
    return dict(pdb=pdb_path, structure=st, resnum=rn, plddt=pl, seq=chain_sequence(st, chain))


def match_esm(af: dict, esm_pdbs: list[str], chain: str = "A") -> str | None:
    for p in esm_pdbs:
        try:
            if load_esmfold(p, chain)["seq"] == af["seq"]:
                return p
        except Exception:
            continue
    return None


def clash_score(path: str, cutoff: float = 2.5) -> str:
    """Run mmtbx.clashscore if installed, else return an approximate heavy-atom clash rate."""
    if shutil.which("mmtbx.clashscore"):
        lines = run(["mmtbx.clashscore", path]).stdout.strip().splitlines()
        return lines[-1] if lines else "n/a"
    from Bio.PDB import NeighborSearch
    atoms = [a for a in parse_structure(path).get_atoms() if a.element != "H"]
    clashes = 0
    for a, b in NeighborSearch(atoms).search_all(cutoff):
        ra, rb = a.get_parent(), b.get_parent()
        if ra.get_parent() is rb.get_parent() and abs(ra.id[1] - rb.id[1]) < 2:
            continue
        if a.get_id() == "SG" and b.get_id() == "SG":
            continue
        clashes += 1
    return f"approx {1000.0 * clashes / max(len(atoms), 1):.1f} / 1000 atoms"


def tm_align(path_a: str, path_b: str) -> dict:
    """Compute TM-score and RMSD via TMalign CLI, tmtools, or residue-number Kabsch fallback."""
    import numpy as np

    if shutil.which("TMalign"):
        out = run(["TMalign", path_a, path_b]).stdout
        tm = [float(x) for x in re.findall(r"TM-score=\s*([0-9.]+)", out)]
        rmsd = re.search(r"RMSD=\s*([0-9.]+)", out)
        naln = re.search(r"Aligned length=\s*(\d+)", out)
        return {
            "tm": tm,
            "rmsd": float(rmsd.group(1)) if rmsd else None,
            "n_aligned": int(naln.group(1)) if naln else None,
            "method": "TMalign",
        }

    def _ca_and_seq(p):
        from Bio.Data.PDBData import protein_letters_3to1 as m31
        ch = next(parse_structure(p)[0].get_chains())
        ca, seq = {}, []
        for r in ch:
            if r.id[0] == " " and r.has_id("CA"):
                ca[r.id[1]] = r["CA"].coord
                seq.append(m31.get(r.get_resname(), "X"))
        return ca, "".join(seq)

    A, seq_a = _ca_and_seq(path_a)
    B, seq_b = _ca_and_seq(path_b)
    try:
        from tmtools import tm_align as _tmtools
        coords_a = np.array([A[k] for k in sorted(A)], float)
        coords_b = np.array([B[k] for k in sorted(B)], float)
        res_tm = _tmtools(coords_a, coords_b, seq_a, seq_b)
        return {
            "tm": [round(float(res_tm.tm_norm_chain1), 4), round(float(res_tm.tm_norm_chain2), 4)],
            "rmsd": round(float(res_tm.rmsd), 2),
            "n_aligned": int(sum(c != "-" for c in res_tm.seqxA)),
            "method": "tmtools",
        }
    except Exception:
        pass

    keys = sorted(set(A) & set(B))
    X = np.array([A[k] for k in keys], float)
    Y = np.array([B[k] for k in keys], float)
    L = len(B)
    d0 = max(0.5, 1.24 * np.cbrt(L - 15) - 1.8) if L > 21 else 0.5
    mask, best = np.ones(len(keys), bool), (0.0, None, 0)
    for _ in range(20):
        Pm, Qm = X[mask].mean(0), Y[mask].mean(0)
        U, _, Vt = np.linalg.svd((X[mask] - Pm).T @ (Y[mask] - Qm))
        D = np.diag([1.0, 1.0, float(np.sign(np.linalg.det(Vt.T @ U.T)))])
        Xa = (X - Pm) @ (Vt.T @ D @ U.T).T + Qm
        d = np.linalg.norm(Xa - Y, axis=1)
        tm = float(np.sum(1.0 / (1.0 + (d / d0) ** 2)) / L)
        if tm > best[0]:
            rmsd_val = float(np.sqrt((d[d < 5] ** 2).mean())) if (d < 5).any() else None
            best = (tm, rmsd_val, int((d < 5).sum()))
        nxt = d < max(d0, 4.0)
        if nxt.sum() < 3 or (nxt == mask).all():
            break
        mask = nxt
    return {
        "tm": [round(best[0], 4)],
        "rmsd": None if best[1] is None else round(best[1], 2),
        "n_aligned": best[2],
        "method": "approx (same-numbering Kabsch)",
    }
