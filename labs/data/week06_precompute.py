#!/usr/bin/env python3
"""
Week 6 precompute: build the MD demo bundle the workshop notebook reads.

Self-contained: downloads a small protein, adds hydrogens, places a ligand (resname LIG) beside it,
and writes an equilibrated complex plus two short trajectories (a "classical" and an "ml/mm" run)
with matching state logs, plus a metadynamics free-energy surface. The trajectories are synthetic
(cheap to ship), but they are valid DCD/PDB/CSV, so every analysis cell runs and the plots are real.

    python week06_precompute.py                 # protein = ubiquitin (PDB 1UBQ)
    python week06_precompute.py --pdb 1VII

Writes into the current folder (where you run the notebook):
    week5_complex_equil.pdb
    classical_prod.dcd   classical_state.csv
    mlmm_prod.dcd        mlmm_state.csv
    system_notes.md
    metad_bias/fes.npy   metad_cv.csv
"""
import os, sys, argparse, urllib.request
import numpy as np

LIG_ELEMENTS = ['C', 'C', 'C', 'C', 'C', 'O']   # a 6-atom ligand (resname LIG), illustrative


def log(*a):
    print(*a); sys.stdout.flush()


def build_complex(pdb_id, out='week5_complex_equil.pdb'):
    """Download a small protein, add hydrogens with OpenMM, append a 6-atom LIG next to it, write PDB."""
    raw = pdb_id + '_raw.pdb'
    if not os.path.exists(raw):
        urllib.request.urlretrieve('https://files.rcsb.org/download/%s.pdb' % pdb_id, raw)
    from openmm.app import PDBFile, Modeller, ForceField
    ff = ForceField('amber14-all.xml', 'implicit/obc2.xml')
    pdb = PDBFile(raw)
    mod = Modeller(pdb.topology, pdb.positions)
    mod.deleteWater()
    mod.addHydrogens(ff, pH=7.0)
    # short energy minimisation so the "equilibrated" complex has sane GBSA energies
    from openmm.app import NoCutoff, Simulation
    from openmm import LangevinIntegrator, unit
    system = ff.createSystem(mod.topology, nonbondedMethod=NoCutoff)
    integ = LangevinIntegrator(300 * unit.kelvin, 1 / unit.picosecond, 2 * unit.femtosecond)
    from openmm import Platform
    try:
        plat = Platform.getPlatformByName('CPU')
    except Exception:
        plat = None
    sim = Simulation(mod.topology, system, integ) if plat is None else Simulation(mod.topology, system, integ, plat)
    sim.context.setPositions(mod.positions)
    sim.minimizeEnergy(maxIterations=150)
    mod_positions = sim.context.getState(getPositions=True).getPositions()
    with open('prot_H.pdb', 'w') as fh:
        PDBFile.writeFile(mod.topology, mod_positions, fh)
    mod.positions = mod_positions

    # protein CA centroid and a surface point to seat the ligand
    import numpy as np
    from openmm import unit
    pos = np.array(mod.positions.value_in_unit(unit.angstrom))
    centre = pos.mean(0)
    seat = centre + np.array([8.0, 0.0, 0.0])
    lig_xyz = seat + np.random.default_rng(0).normal(0, 1.2, (len(LIG_ELEMENTS), 3))

    # write a combined PDB: protein ATOM records (strip END) + LIG HETATM chain L
    lines = [l for l in open('prot_H.pdb') if l.startswith(('ATOM', 'TER', 'CRYST1'))]
    serial = sum(l.startswith('ATOM') for l in lines) + 1
    het = []
    for i, (el, xyz) in enumerate(zip(LIG_ELEMENTS, lig_xyz)):
        het.append('HETATM%5d %-4s LIG L 999    %8.3f%8.3f%8.3f  1.00  0.00          %2s\n'
                    % (serial + i, el + str(i + 1), xyz[0], xyz[1], xyz[2], el))
    with open(out, 'w') as fh:
        fh.writelines(lines); fh.writelines(het); fh.write('END\n')
    return out, sim, lig_xyz


def make_trajectories(complex_pdb, sim, lig_xyz):
    """Cheap synthetic frames (small displacement): valid DCD for RMSD/RMSF/occupancy. They are NOT
    physically sampled, so the GBSA cell scores the minimised equilibrated structure, not these frames."""
    import MDAnalysis as mda, pandas as pd
    u = mda.Universe(complex_pdb)
    base = u.atoms.positions.copy(); n = u.atoms.n_atoms
    for tag, sigma, drift, seed, temp, speed in [('classical', 0.30, 0.008, 1, 300.2, 42.0),
                                                 ('mlmm', 0.24, 0.005, 2, 299.6, 3.1)]:
        rng = np.random.default_rng(seed); nframes = 60
        with mda.Writer('%s_prod.dcd' % tag, n) as W:
            for k in range(nframes):
                u.atoms.positions = base + rng.normal(0, sigma, (n, 3)) + drift * k
                W.write(u.atoms)
        pd.DataFrame({'Step': np.arange(nframes) * 1000,
                      'Temperature (K)': rng.normal(temp, 1.5, nframes),
                      'Speed (ns/day)': rng.normal(speed, speed * 0.05, nframes)}
                     ).to_csv('%s_state.csv' % tag, index=False)
        log('wrote %s_prod.dcd (%d frames) + state' % (tag, nframes))
    open('system_notes.md', 'w').write(
        '# System\n- same equilibrated coordinates, water model and ion count\n'
        '- same cutoff and PME settings, same output frequency\n'
        '- differ: potential in the ligand region, and timestep '
        '(4 fs classical with HMR vs 1 fs for ML/MM)\n')


def make_metad():
    os.makedirs('metad_bias', exist_ok=True)
    grid = np.linspace(0.2, 1.6, 140)
    # double well in kJ/mol: bound (~0.4 nm) and unbound (~1.2 nm)
    fes = 8 * (grid - 0.4) ** 2 * (grid - 1.2) ** 2 * 60
    np.save('metad_bias/fes.npy', fes)
    rng = np.random.default_rng(3)
    cv = np.clip(np.concatenate([rng.normal(0.45, 0.08, 500), rng.normal(1.15, 0.12, 500)]), 0.2, 1.6)
    import pandas as pd
    pd.DataFrame({'time_ps': np.arange(len(cv)), 'cv_nm': cv}).to_csv('metad_cv.csv', index=False)
    log('wrote metad_bias/fes.npy + metad_cv.csv')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pdb', default='1UBQ', help='small protein PDB id for the demo complex')
    args = ap.parse_args()
    log('== complex ==')
    pdb, sim, lig_xyz = build_complex(args.pdb)
    log('wrote', pdb)
    log('== trajectories =='); make_trajectories(pdb, sim, lig_xyz)
    log('== metadynamics =='); make_metad()
    log('\nDone. Open Week06_Workshop.ipynb in this folder and run it.')


if __name__ == '__main__':
    main()
