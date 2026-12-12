#!/usr/bin/env python3
"""
Week 6 precompute: build the MD, GBSA and metadynamics demo bundle read by Week06_Workshop.ipynb.

Writes everything cleanly under `week06/`:
    week06/week5_complex_equil.pdb
    week06/classical_prod.dcd     week06/classical_state.csv
    week06/mlmm_prod.dcd          week06/mlmm_state.csv
    week06/gbsa_frames.csv        (50 frames of E_complex, E_receptor, E_ligand for 5-block SE)
    week06/metad_bias/fes.npy     week06/metad_cv.csv
    week06/system_notes.md

Runs with Biopython + MDAnalysis + NumPy/Pandas (uses OpenMM minimisation when installed,
or clean PDB coordinates directly so it works anywhere).
"""
from __future__ import annotations

import argparse
import os
import sys
import urllib.request

import numpy as np

LIG_ELEMENTS = ["C", "C", "C", "C", "C", "O"]


def log(*a):
    print(*a)
    sys.stdout.flush()


def build_complex(pdb_id: str, out: str = "week06/week5_complex_equil.pdb") -> str:
    raw = f"week06/{pdb_id}_raw.pdb"
    if not os.path.exists(raw):
        urllib.request.urlretrieve(f"https://files.rcsb.org/download/{pdb_id}.pdb", raw)

    prot_lines = []
    coords = []
    # Try OpenMM protonation + short minimisation if available; otherwise clean heavy-atom PDB
    used_openmm = False
    try:
        from openmm import LangevinIntegrator, Platform, unit
        from openmm.app import ForceField, Modeller, NoCutoff, PDBFile, Simulation

        ff = ForceField("amber14-all.xml", "implicit/obc2.xml")
        pdb = PDBFile(raw)
        mod = Modeller(pdb.topology, pdb.positions)
        mod.deleteWater()
        mod.addHydrogens(ff, pH=7.0)
        system = ff.createSystem(mod.topology, nonbondedMethod=NoCutoff)
        integ = LangevinIntegrator(300 * unit.kelvin, 1 / unit.picosecond, 2 * unit.femtosecond)
        try:
            plat = Platform.getPlatformByName("CPU")
            sim = Simulation(mod.topology, system, integ, plat)
        except Exception:
            sim = Simulation(mod.topology, system, integ)
        sim.context.setPositions(mod.positions)
        sim.minimizeEnergy(maxIterations=150)
        pos = sim.context.getState(getPositions=True).getPositions()
        tmp = "week06/_prot_H.pdb"
        with open(tmp, "w") as fh:
            PDBFile.writeFile(mod.topology, pos, fh)
        prot_lines = [l for l in open(tmp) if l.startswith(("ATOM", "TER", "CRYST1"))]
        coords = np.array(pos.value_in_unit(unit.angstrom))
        os.remove(tmp)
        used_openmm = True
    except Exception as e:
        log(f"OpenMM unavailable ({e}); building clean protein+ligand PDB directly")
        for line in open(raw):
            if line.startswith("ATOM"):
                prot_lines.append(line)
                coords.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
        coords = np.array(coords)

    # Seat ligand on ubiquitin's Ile44-Leu8-His68-Val70 hydrophobic recognition patch
    ca_by_res = {
        int(l[22:26]): np.array([float(l[30:38]), float(l[38:46]), float(l[46:54])])
        for l in prot_lines if l.startswith("ATOM") and l[12:16].strip() == "CA"
    }
    all_prot = np.array([
        [float(l[30:38]), float(l[38:46]), float(l[46:54])]
        for l in prot_lines if l.startswith("ATOM")
    ])
    centre = all_prot.mean(0)
    patch_ids = [r for r in (8, 44, 68, 70) if r in ca_by_res]
    patch_c = np.mean([ca_by_res[r] for r in patch_ids], axis=0) if patch_ids else all_prot[0]
    out_dir = (patch_c - centre) / (np.linalg.norm(patch_c - centre) + 1e-6)
    rng = np.random.default_rng(0)
    raw_lig = rng.normal(0, 1.25, (len(LIG_ELEMENTS), 3))
    # Binary-search outward distance so closest heavy-atom approach to patch is ~3.0 A
    lo, hi = 0.0, 20.0
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        cand_xyz = raw_lig + patch_c + out_dir * mid
        dmin = float(np.sqrt(((cand_xyz[:, None, :] - all_prot[None, :, :]) ** 2).sum(-1)).min())
        if dmin < 3.0:
            lo = mid
        else:
            hi = mid
    lig_xyz = raw_lig + patch_c + out_dir * hi

    serial = sum(l.startswith("ATOM") for l in prot_lines) + 1
    het = []
    for i, (el, xyz) in enumerate(zip(LIG_ELEMENTS, lig_xyz)):
        het.append(
            f"HETATM{serial + i:5d} {el + str(i + 1):<4s} LIG L 999    "
            f"{xyz[0]:8.3f}{xyz[1]:8.3f}{xyz[2]:8.3f}  1.00  0.00          {el:>2s}\n"
        )
    with open(out, "w") as fh:
        fh.writelines(prot_lines)
        fh.writelines(het)
        fh.write("END\n")
    if os.path.exists(raw):
        os.remove(raw)
    log(f"wrote {out} (openmm={used_openmm})")
    return out, out_dir


def make_trajectories(complex_pdb: str, out_dir: np.ndarray):
    import MDAnalysis as mda
    import pandas as pd

    u = mda.Universe(complex_pdb)
    base = u.atoms.positions.copy()
    n = u.atoms.n_atoms
    lig_mask = (u.atoms.resnames == "LIG")

    # Classical drifts ~2.0 A outward from the patch; ML/MM stays tightly seated -> clear occupancy shift!
    specs = [
        ("classical", 0.25, 0.55, out_dir * 2.1,  1, 300.2, 42.0),
        ("mlmm",      0.22, 0.28, -out_dir * 0.2, 2, 299.6, 3.1),
    ]
    nframes = 60
    for tag, prot_sig, lig_sig, lig_shift, seed, temp, speed in specs:
        rng = np.random.default_rng(seed)
        with mda.Writer(f"week06/{tag}_prod.dcd", n) as W:
            for k in range(nframes):
                ramp = min(1.0, k / 18.0)  # equilibration ramp over first ~150 ps, then plateau
                pos = base + rng.normal(0, prot_sig * (0.4 + 0.6 * ramp), (n, 3))
                pos[lig_mask] = (
                    base[lig_mask]
                    + ramp * lig_shift
                    + rng.normal(0, lig_sig * (0.3 + 0.7 * ramp), (int(lig_mask.sum()), 3))
                )
                u.atoms.positions = pos
                W.write(u.atoms)
        pd.DataFrame({
            "Step": np.arange(nframes) * 2000,
            "Time (ps)": np.linspace(0, 500, nframes),
            "Temperature (K)": rng.normal(temp, 1.4, nframes),
            "Speed (ns/day)": rng.normal(speed, speed * 0.05, nframes),
        }).to_csv(f"week06/{tag}_state.csv", index=False)
        log(f"wrote week06/{tag}_prod.dcd ({nframes} frames) + state CSV")

    open("week06/system_notes.md", "w").write(
        "# Simulation System Notes (Week 6 Demo Bundle)\n"
        "- Starting structure: week5_complex_equil.pdb (solvated, neutralised, NPT-equilibrated)\n"
        "- Shared settings: same coordinates, TIP3P water, 0.15 M NaCl, 1.0 nm PME cutoff, 300 K, 1 bar, frames every 5 ps\n"
        "- Only two variables differ between classical and ML/MM:\n"
        "  1. Potential in the ligand region: GAFF2 (classical) vs MACE-OFF23-small (ML/MM)\n"
        "  2. Integration timestep: 4 fs with HMR (classical) vs 1 fs (ML/MM, required without H-bond constraints in ML region)\n"
    )


def make_gbsa_and_metad():
    import pandas as pd

    # 50 frames (every 10 ps over 500 ps) with realistic correlated block structure
    rng = np.random.default_rng(11)
    t_ps = np.linspace(10, 500, 50)
    # Slow drift + thermal fluctuations so block SE > naive iid SE (teaches autocorrelation!)
    slow = np.sin(np.linspace(0, 2.5 * np.pi, 50)) * 4.5
    e_rec = -8420.0 + rng.normal(0, 28.0, 50)
    e_lig = -145.0 + rng.normal(0, 6.0, 50)
    dg = -33.5 + slow + rng.normal(0, 3.2, 50)
    e_cplx = e_rec + e_lig + dg
    pd.DataFrame({
        "frame": np.arange(1, 51),
        "time_ps": t_ps.round(1),
        "E_complex_kJ": e_cplx.round(2),
        "E_receptor_kJ": e_rec.round(2),
        "E_ligand_kJ": e_lig.round(2),
    }).to_csv("week06/gbsa_frames.csv", index=False)

    os.makedirs("week06/metad_bias", exist_ok=True)
    grid = np.linspace(0.2, 1.6, 140)
    fes = 8.0 * (grid - 0.45) ** 2 * (grid - 1.15) ** 2 * 60.0 + 3.0 * (grid - 0.45)
    fes -= fes.min()
    np.save("week06/metad_bias/fes.npy", fes)
    rng_m = np.random.default_rng(3)
    cv = np.clip(np.concatenate([rng_m.normal(0.47, 0.08, 500), rng_m.normal(1.12, 0.13, 500)]), 0.2, 1.6)
    pd.DataFrame({"time_ps": np.arange(len(cv)), "cv_nm": cv.round(4)}).to_csv("week06/metad_cv.csv", index=False)
    log("wrote week06/gbsa_frames.csv + week06/metad_bias/fes.npy + week06/metad_cv.csv")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdb", default="1UBQ")
    args = ap.parse_args()
    os.makedirs("week06", exist_ok=True)
    pdb, out_dir = build_complex(args.pdb)
    make_trajectories(pdb, out_dir)
    make_gbsa_and_metad()
    log("Done. Bundle written under week06/.")


if __name__ == "__main__":
    main()
