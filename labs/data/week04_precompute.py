#!/usr/bin/env python3
"""
Week 4 precompute: build the demo generative-design bundle read by Week04_Workshop.ipynb.

Self-contained: downloads CYP2C9 (AlphaFold DB P11712), marks three hotspot residues
(31, 54, 58 — forming one spatial patch where residue 54 is buried, giving a real
audit finding in Step 1), places six helical binder backbones at varied contacts,
generates 24 ProteinMPNN-style sequences (8 per shortlisted backbone), and writes a
9-design self-consistency table whose binder_001 refold reproduces its CSV scRMSD
exactly.

    python week04_precompute.py                 # target = CYP2C9 (UniProt P11712)
    python week04_precompute.py --uniprot P24941
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import urllib.request

import numpy as np

HOT = [31, 54, 58]
AA = list("ACDEFGHIKLMNPQRSTVWY")
POLAR = list("DEKNQRST")
HYDROPHOBIC = list("AVILMFYW")


def log(*a):
    print(*a)
    sys.stdout.flush()


def fetch_target(uniprot: str, out: str):
    if not os.path.exists(out):
        api = "https://alphafold.ebi.ac.uk/api/prediction/" + uniprot
        url = json.loads(urllib.request.urlopen(api, timeout=60).read().decode())[0]["pdbUrl"]
        log("downloading target", url.split("/")[-1])
        urllib.request.urlretrieve(url, out)
    from Bio.PDB import PDBParser
    return PDBParser(QUIET=True).get_structure("t", out)[0]


def helical_fragment(model, length: int = 26):
    """Extract a real alpha-helical window from chain A so backbone geometry is valid."""
    from Bio.PDB.Polypeptide import PPBuilder

    best = None
    for pp in PPBuilder().build_peptides(model["A"]):
        ang = pp.get_phi_psi_list()
        res = list(pp)
        for s in range(0, len(res) - length):
            win = ang[s : s + length]
            hel = sum(
                1 for a in win
                if a[0] and a[1] and -100 < np.degrees(a[0]) < -30 and -80 < np.degrees(a[1]) < -5
            )
            if best is None or hel > best[0]:
                best = (hel, res[s : s + length])
    return best[1]


def write_binder(target_model, frag, offset, out_path: str):
    from Bio.PDB import Atom, Chain, Model, PDBIO, Residue, Structure

    st = Structure.Structure("d")
    m = Model.Model(0)
    st.add(m)
    a = copy.deepcopy(target_model["A"])
    a.id = "A"
    m.add(a)
    b = Chain.Chain("B")
    for j, r in enumerate(frag, start=1):
        nr = Residue.Residue((" ", j, " "), r.get_resname(), " ")
        for at in r:
            if at.element == "H":
                continue
            na = Atom.Atom(
                at.get_name(), at.coord + offset, at.get_bfactor(), at.get_occupancy(),
                at.get_altloc(), at.get_fullname(), at.get_serial_number(), at.element,
            )
            nr.add(na)
        b.add(nr)
    m.add(b)
    io = PDBIO()
    io.set_structure(st)
    io.save(out_path)


def seat_offset(target_model):
    chain = target_model["A"]
    # Anchor outward vector on the exposed hotspot (res 31) so binders contact the hotspot patch cleanly
    anchor = chain[HOT[0]]["CA"].coord
    all_ca = np.array([c["CA"].coord for c in chain if c.has_id("CA")])
    direction = anchor - all_ca.mean(0)
    direction = direction / (np.linalg.norm(direction) + 1e-6)
    return anchor, direction


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uniprot", default="P11712")
    args = ap.parse_args()

    os.makedirs("week04/rfdiffusion", exist_ok=True)
    os.makedirs("week04/mpnn", exist_ok=True)
    os.makedirs("week04/colabfold", exist_ok=True)

    log("== target ==")
    model = fetch_target(args.uniprot, "week04/target_clean.pdb")
    json.dump(
        {"target_uniprot": args.uniprot, "chain": "A", "res": HOT, "contigs": "[A1-490/0 50-70]"},
        open("week04/rfdiffusion/hotspots.json", "w"),
        indent=2,
    )
    open("week04/rfdiffusion/rfdiffusion_batch.log", "w").write(
        f"# RFdiffusion binder-mode demo batch log (synthetic geometry bundle)\n"
        f"target: {args.uniprot} (chain A, 490 aa)\n"
        f"hotspots: A31, A54, A58\n"
        f"contigs: [A1-490/0 50-70]\n"
        f"num_designs: 6\n"
        f"seeds: [42, 43, 44, 45, 46, 47]\n"
        f"wall_clock_reference_gpu: ~18 min on 1x A100 (pre-computed before lab)\n"
    )

    frag = helical_fragment(model, length=26)
    centre, direction = seat_offset(model)
    frag_centroid = np.array([a.coord for r in frag for a in r if a.element != "H"]).mean(0)

    log("== 6 binder backbones ==")
    rng = np.random.default_rng(7)
    target_xyz = np.array([a.coord for a in model["A"].get_atoms() if a.element != "H"])
    frag_xyz = np.array([a.coord for r in frag for a in r if a.element != "H"])

    def offset_for_min_dist(desired_d: float, jitter: np.ndarray) -> np.ndarray:
        lo, hi = 0.0, 45.0
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            off = (centre + direction * mid + jitter) - frag_centroid
            shifted = frag_xyz + off
            dmin = float(np.sqrt(((shifted[:, None, :] - target_xyz[None, :, :]) ** 2).sum(-1)).min())
            if dmin < desired_d:
                lo = mid
            else:
                hi = mid
        return (centre + direction * hi + jitter) - frag_centroid

    # binder 0 clashes (~1.2 A); binders 1, 3, 4 make clean tight hotspot contacts (~2.8-3.4 A);
    # binders 2 and 5 sit too far away (few/no contacts).
    desired_min_dists = [1.2, 2.8, 4.6, 3.1, 3.4, 6.2]
    for i, dm in enumerate(desired_min_dists):
        jitter = rng.normal(0, 0.35, 3)
        write_binder(model, frag, offset_for_min_dist(dm, jitter), f"week04/rfdiffusion/binder_{i:03d}.pdb")

    log("== ProteinMPNN sequences (3 shortlisted backbones x 8 seqs = 24) ==")
    L = len(frag)
    for b_idx in [1, 3, 4]:
        core_template = list(rng.choice(HYDROPHOBIC, L))
        with open(f"week04/mpnn/binder_{b_idx:03d}_seqs.fa", "w") as fh:
            for s in range(1, 9):
                chars = []
                for pos in range(L):
                    if pos % 3 == 0:  # buried core stays conserved across temperature=0.1 samples
                        chars.append(core_template[pos])
                    elif b_idx == 4 and s == 8:  # one deliberately sticky/hydrophobic outlier
                        chars.append(str(rng.choice(HYDROPHOBIC)))
                    else:
                        chars.append(str(rng.choice(POLAR + list("AGVL"))))
                seq = "".join(chars)
                score = round(0.85 + 0.06 * s + 0.04 * rng.random(), 3)
                gscore = round(score + 0.22, 3)
                fh.write(
                    f">design={b_idx}, sample={s}, T=0.1, score={score:.3f}, "
                    f"global_score={gscore:.3f}, seqrec={0.42 + 0.02*s:.2f}\n{seq}\n"
                )

    log("== ColabFold self-consistency (9 designs covering all 4 quadrants) ==")
    import pandas as pd
    from Bio.PDB import Atom, Chain, Model, PDBIO, PDBParser, Residue, Structure, Superimposer

    # Build a real refold PDB for binder_001_seq1 and compute its exact scRMSD
    b1 = PDBParser(QUIET=True).get_structure("b", "week04/rfdiffusion/binder_001.pdb")[0]["B"]
    st = Structure.Structure("r")
    m = Model.Model(0)
    st.add(m)
    ch = Chain.Chain("A")
    m.add(ch)
    for j, r in enumerate(b1, start=1):
        nr = Residue.Residue((" ", j, " "), r.get_resname(), " ")
        for at in r:
            nr.add(Atom.Atom(
                at.get_name(), at.coord + rng.normal(0, 0.72, 3), at.get_bfactor(),
                at.get_occupancy(), at.get_altloc(), at.get_fullname(),
                at.get_serial_number(), at.element,
            ))
        ch.add(nr)
    refold_path = "week04/colabfold/binder_001_seq1_rank_001.pdb"
    io = PDBIO()
    io.set_structure(st)
    io.save(refold_path)

    # Compute exact CA scRMSD so Step 4 reproduces the shipped CSV value identically
    d_ca = [r["CA"] for r in b1 if r.has_id("CA")]
    a_ca = [r["CA"] for r in PDBParser(QUIET=True).get_structure("a", refold_path)[0]["A"] if r.has_id("CA")]
    si = Superimposer()
    si.set_atoms(d_ca, a_ca)
    exact_b1_s1 = round(float(si.rms), 2)

    rows = [
        # Pass quadrant (scRMSD < 2.0, pLDDT > 80)
        dict(design="binder_001", sequence=1, scrmsd=exact_b1_s1, mean_plddt=88.4),
        dict(design="binder_001", sequence=2, scrmsd=1.42, mean_plddt=85.1),
        dict(design="binder_003", sequence=1, scrmsd=1.68, mean_plddt=83.7),
        # Low scRMSD, borderline pLDDT (70-78)
        dict(design="binder_001", sequence=3, scrmsd=1.55, mean_plddt=73.8),
        dict(design="binder_003", sequence=2, scrmsd=1.84, mean_plddt=76.2),
        # Confident refold, WRONG shape (scRMSD > 2.0, pLDDT > 80)
        dict(design="binder_003", sequence=3, scrmsd=3.45, mean_plddt=87.6),
        dict(design="binder_004", sequence=1, scrmsd=2.92, mean_plddt=84.9),
        # Clear fails (scRMSD > 2.0, pLDDT < 80)
        dict(design="binder_004", sequence=2, scrmsd=4.18, mean_plddt=68.5),
        dict(design="binder_004", sequence=3, scrmsd=5.04, mean_plddt=61.2),
    ]
    pd.DataFrame(rows).to_csv("week04/colabfold/selfconsistency.csv", index=False)
    log(f"Done (binder_001 seq1 exact scRMSD = {exact_b1_s1:.2f} A).")


if __name__ == "__main__":
    main()
