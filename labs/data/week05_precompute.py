#!/usr/bin/env python3
"""
Week 5 precompute: build the docking & virtual screening demo bundle read by Week05_Workshop.ipynb.

Writes everything cleanly under `week05/`:
    week05/receptor_protonated.pdb
    week05/pocket.conf
    week05/p2rank_out/receptor_protonated.pdb_predictions.csv
    week05/vina_poses/<lig>_top.sdf          (12 candidates, prop vina_affinity)
    week05/diffdock_poses/<lig>_rank1.sdf    (12 candidates, prop confidence)
    week05/benchmark_docked_rescored.csv     (8 actives + 40 decoys = 48 labelled, + 12 candidates)

The 8 actives + 40 decoys = 48 benchmark matches the lecture EF1% degeneracy exercise
(top 1% = 1 compound -> EF1% can only be 0 or 6.0).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

import numpy as np

LIGANDS = {
    "lig00": "CC(=O)Oc1ccccc1C(=O)O",
    "lig01": "CC(C)Cc1ccc(C(C)C(=O)O)cc1",
    "lig02": "CN1C=NC2=C1C(=O)N(C)C(=O)N2C",
    "lig03": "OC(=O)c1ccccc1O",
    "lig04": "CC(=O)Nc1ccc(O)cc1",
    "lig05": "Cc1ccc(cc1)S(=O)(=O)N",
    "lig06": "COc1ccc2cc(ccc2c1)C(C)C(=O)O",
    "lig07": "Clc1ccccc1C(=O)O",
    "lig08": "CCN(CC)CCNC(=O)c1ccccc1",
    "lig09": "Fc1ccc(cc1)C(=O)O",
    "lig10": "c1ccc(cc1)C(=O)Nc1ccccc1",
    "lig11": "CC1=CC(=O)CC(C)(C)C1",
}


def log(*a):
    print(*a)
    sys.stdout.flush()


def fetch_receptor(uniprot: str, out: str = "week05/receptor_protonated.pdb"):
    if not os.path.exists(out):
        api = "https://alphafold.ebi.ac.uk/api/prediction/" + uniprot
        url = json.loads(urllib.request.urlopen(api, timeout=60).read().decode())[0]["pdbUrl"]
        log("downloading receptor", url.split("/")[-1])
        urllib.request.urlretrieve(url, out)
    from Bio.PDB import PDBParser
    st = PDBParser(QUIET=True).get_structure("r", out)
    ca = {r.id[1]: r["CA"].coord for r in st[0]["A"] if r.id[0] == " " and r.has_id("CA")}
    return ca


def pocket_from_structure(ca: dict):
    # Use CYP2C9 active-site residues if present, else protein centroid
    site = [r for r in (108, 114, 293, 301, 435, 476) if r in ca]
    if len(site) >= 4:
        return np.mean([ca[r] for r in site], axis=0)
    pts = np.array(list(ca.values()))
    c = pts.mean(0)
    return pts[np.argmin(np.linalg.norm(pts - c, axis=1))]


def write_pocket(centre, size: float = 22.0):
    with open("week05/pocket.conf", "w") as fh:
        for k, v in zip(["center_x", "center_y", "center_z"], centre):
            fh.write(f"{k} = {v:.3f}\n")
        for k in ["size_x", "size_y", "size_z"]:
            fh.write(f"{k} = {size:.1f}\n")

    os.makedirs("week05/p2rank_out", exist_ok=True)
    rng = np.random.default_rng(0)
    rows = ["name,score,center_x,center_y,center_z"]
    for i in range(3):
        off = centre + (np.array([0.8, -0.5, 0.4]) if i == 0 else rng.normal(0, 8.0, 3))
        rows.append(f"pocket{i+1},{14.2 - 3.8*i:.2f},{off[0]:.3f},{off[1]:.3f},{off[2]:.3f}")
    open("week05/p2rank_out/receptor_protonated.pdb_predictions.csv", "w").write("\n".join(rows) + "\n")


def make_poses(centre):
    from rdkit import Chem
    from rdkit.Chem import AllChem

    os.makedirs("week05/vina_poses", exist_ok=True)
    os.makedirs("week05/diffdock_poses", exist_ok=True)
    rng = np.random.default_rng(1)
    # 4 agree (<2 A), 4 partial (2-5 A), 4 disagree (>5 A)
    sigmas = [0.35, 0.55, 0.80, 1.05, 1.75, 2.25, 2.75, 3.20, 4.80, 5.60, 6.40, 7.20]
    vina_scores = {}

    for i, (lid, smi) in enumerate(sorted(LIGANDS.items())):
        m = Chem.AddHs(Chem.MolFromSmiles(smi))
        if AllChem.EmbedMolecule(m, randomSeed=i + 1) != 0:
            AllChem.EmbedMolecule(m, randomSeed=i + 1, useRandomCoords=True)
        AllChem.MMFFOptimizeMolecule(m)
        m = Chem.RemoveHs(m)
        conf = m.GetConformer()
        xyz = conf.GetPositions()
        xyz = xyz - xyz.mean(0) + centre
        for a in range(m.GetNumAtoms()):
            conf.SetAtomPosition(a, tuple(xyz[a]))
        vina_aff = round(-5.2 - 4.3 * rng.random(), 2)
        vina_scores[lid] = vina_aff
        m.SetProp("vina_affinity", f"{vina_aff:.2f}")
        w = Chem.SDWriter(f"week05/vina_poses/{lid}_top.sdf")
        w.write(m)
        w.close()

        d = Chem.Mol(m)
        dc = d.GetConformer()
        for a in range(d.GetNumAtoms()):
            p = np.array(dc.GetAtomPosition(a))
            dc.SetAtomPosition(a, tuple(p + rng.normal(0, sigmas[i], 3)))
        d.ClearProp("vina_affinity")
        dd_conf = round(float(rng.normal(0.6 if i < 4 else -0.4, 0.7)), 2)
        d.SetProp("confidence", f"{dd_conf:.2f}")
        w = Chem.SDWriter(f"week05/diffdock_poses/{lid}_rank1.sdf")
        w.write(d)
        w.close()
    return vina_scores


def write_benchmark(vina_scores: dict):
    """48 labelled benchmark compounds (8 actives + 40 decoys) + 12 unlabelled candidates."""
    import pandas as pd

    rng = np.random.default_rng(42)
    rows = []
    # 12 candidates (label NaN), using the exact vina_affinity from their top SDF poses
    for lid, vscore in sorted(vina_scores.items()):
        gnina = round(4.8 + (-vscore - 5.0) * 0.65 + rng.normal(0, 0.6), 2)
        rfs = round(5.2 + (-vscore - 5.0) * 0.55 + rng.normal(0, 0.7), 2)
        rows.append((lid, np.nan, vscore, gnina, rfs))
    # 8 documented actives (label=1): realistic overlap with decoys (consensus AUC ~0.86-0.91)
    for i in range(8):
        v = round(rng.normal(-8.1, 1.05), 2)
        g = round(rng.normal(6.9, 1.05), 2)
        r = round(rng.normal(7.0, 1.05), 2)
        rows.append((f"act{i:02d}", 1, v, g, r))
    # 40 property-matched decoys (label=0): weaker on average, plus 2 deliberately disputed compounds
    for i in range(40):
        if i == 0:  # disputed: Vina loves it, GNINA & RF-Score hate it (classic large-ligand bias)
            v, g, r = -9.8, 3.6, 4.1
        elif i == 1:  # disputed: GNINA loves it, Vina & RF-Score dislike it
            v, g, r = -5.1, 8.3, 4.4
        else:
            v = round(rng.normal(-6.9, 1.05), 2)
            g = round(rng.normal(5.8, 1.05), 2)
            r = round(rng.normal(5.8, 1.05), 2)
        rows.append((f"dec{i:02d}", 0, v, g, r))

    df = pd.DataFrame(rows, columns=["compound_id", "label", "vina_score", "gnina_cnn_affinity", "rfscore"])
    df.to_csv("week05/benchmark_docked_rescored.csv", index=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uniprot", default="P11712")
    args = ap.parse_args()
    os.makedirs("week05", exist_ok=True)
    log("== receptor ==")
    ca = fetch_receptor(args.uniprot)
    centre = pocket_from_structure(ca)
    log(f"pocket centre: {centre[0]:.2f}, {centre[1]:.2f}, {centre[2]:.2f}")
    write_pocket(centre)
    log("== poses (RDKit) ==")
    vina_scores = make_poses(centre)
    log("== benchmark (8 actives + 40 decoys + 12 candidates) ==")
    write_benchmark(vina_scores)
    log("Done. Bundle written under week05/.")


if __name__ == "__main__":
    main()
