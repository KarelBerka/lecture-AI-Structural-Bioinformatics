#!/usr/bin/env python3
"""
Week 5 precompute: build the docking demo bundle the workshop notebook reads.

Self-contained: it downloads its own receptor (an AlphaFold model) and generates synthetic but
internally consistent docking inputs. The numeric scores are illustrative (the real Vina/GNINA/
RF-Score runs are the extension), but the file shapes, pocket box and pose geometry are real so
every analysis cell runs and the plots make sense.

    python week05_precompute.py                 # receptor = CYP2C9 (UniProt P11712)
    python week05_precompute.py --uniprot P24941

Writes into the current folder (where you run the notebook):
    receptor_protonated.pdb
    pocket.conf
    p2rank_out/receptor_protonated.pdb_predictions.csv
    vina_poses/<lig>_top.sdf           (prop vina_affinity)
    diffdock_poses/<lig>_rank1.sdf     (prop confidence)
    benchmark_docked_rescored.csv      (actives / decoys / candidates + 3 scores)
"""
import os, sys, json, argparse, urllib.request
import numpy as np

LIGANDS = {  # 12 candidate ligands (drug-like); identities are illustrative
    'lig00': 'CC(=O)Oc1ccccc1C(=O)O', 'lig01': 'CC(C)Cc1ccc(C(C)C(=O)O)cc1',
    'lig02': 'CN1C=NC2=C1C(=O)N(C)C(=O)N2C', 'lig03': 'OC(=O)c1ccccc1O',
    'lig04': 'CC(=O)Nc1ccc(O)cc1', 'lig05': 'Cc1ccc(cc1)S(=O)(=O)N',
    'lig06': 'COc1ccc2cc(ccc2c1)C(C)C(=O)O', 'lig07': 'Clc1ccccc1C(=O)O',
    'lig08': 'CCN(CC)CCNC(=O)c1ccccc1', 'lig09': 'Fc1ccc(cc1)C(=O)O',
    'lig10': 'c1ccc(cc1)C(=O)Nc1ccccc1', 'lig11': 'CC1=CC(=O)CC(C)(C)C1',
}


def log(*a):
    print(*a); sys.stdout.flush()


def fetch_receptor(uniprot, out='receptor_protonated.pdb'):
    if not os.path.exists(out):
        api = 'https://alphafold.ebi.ac.uk/api/prediction/' + uniprot
        url = json.loads(urllib.request.urlopen(api, timeout=60).read().decode())[0]['pdbUrl']
        log('downloading receptor', url.split('/')[-1])
        urllib.request.urlretrieve(url, out)
    from Bio.PDB import PDBParser
    st = PDBParser(QUIET=True).get_structure('r', out)
    ca = np.array([r['CA'].coord for r in st[0].get_residues() if r.has_id('CA')])
    return ca


def pocket_from_structure(ca):
    """A plausible buried pocket: the CA closest to the protein centroid, then its neighbourhood."""
    c = ca.mean(0)
    centre = ca[np.argmin(np.linalg.norm(ca - c, axis=1))]
    return centre


def write_pocket(centre, size=22.0):
    with open('pocket.conf', 'w') as fh:
        for k, v in zip(['center_x', 'center_y', 'center_z'], centre):
            fh.write('%s = %.3f\n' % (k, v))
        for k in ['size_x', 'size_y', 'size_z']:
            fh.write('%s = %.1f\n' % (k, size))
    os.makedirs('p2rank_out', exist_ok=True)
    rng = np.random.default_rng(0)
    rows = ['name,score,center_x,center_y,center_z']
    for i in range(3):
        off = centre + (0 if i == 0 else rng.normal(0, 6, 3))
        rows.append('pocket%d,%.2f,%.3f,%.3f,%.3f' % (i + 1, 12.0 - 3 * i, off[0], off[1], off[2]))
    open('p2rank_out/receptor_protonated.pdb_predictions.csv', 'w').write('\n'.join(rows) + '\n')


def make_poses(centre):
    from rdkit import Chem
    from rdkit.Chem import AllChem
    os.makedirs('vina_poses', exist_ok=True)
    os.makedirs('diffdock_poses', exist_ok=True)
    rng = np.random.default_rng(1)
    for i, (lid, smi) in enumerate(sorted(LIGANDS.items())):
        m = Chem.AddHs(Chem.MolFromSmiles(smi))
        if AllChem.EmbedMolecule(m, randomSeed=i) != 0:
            AllChem.EmbedMolecule(m, randomSeed=i, useRandomCoords=True)
        AllChem.MMFFOptimizeMolecule(m)
        m = Chem.RemoveHs(m)
        conf = m.GetConformer()
        xyz = conf.GetPositions()
        xyz = xyz - xyz.mean(0) + centre                      # drop it into the pocket
        for a in range(m.GetNumAtoms()):
            conf.SetAtomPosition(a, tuple(xyz[a]))
        vina_aff = -4.0 - 6.0 * rng.random()                  # kcal/mol, -4 .. -10
        m.SetProp('vina_affinity', '%.2f' % vina_aff)
        w = Chem.SDWriter('vina_poses/%s_top.sdf' % lid); w.write(m); w.close()   # SDWriter keeps SD tags

        # DiffDock "pose": same molecule with per-atom displacement (GetBestRMS removes rigid motion,
        # so the disagreement must be conformational). sigma cycles to fill agree/partial/disagree bands.
        sigma = [0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.8, 3.2, 3.6, 6.0, 7.0, 8.0][i % 12]
        d = Chem.Mol(m); dc = d.GetConformer()
        for a in range(d.GetNumAtoms()):
            p = np.array(dc.GetAtomPosition(a)); dc.SetAtomPosition(a, tuple(p + rng.normal(0, sigma, 3)))
        d.ClearProp('vina_affinity'); d.SetProp('confidence', '%.2f' % (rng.random() * 2 - 1))
        w = Chem.SDWriter('diffdock_poses/%s_rank1.sdf' % lid); w.write(d); w.close()


def write_benchmark():
    """48 compounds: the 12 candidates (label NaN) + 24 actives (1) + 12 decoys (0), with signal."""
    import pandas as pd
    rng = np.random.default_rng(2)
    rows = []
    for lid in LIGANDS:                                        # candidates
        rows.append((lid, np.nan, -4 - 4 * rng.random(), 5 + 2 * rng.random(), 5 + 2 * rng.random()))
    for i in range(24):                                        # actives score better
        rows.append(('act%02d' % i, 1, -8 - 2 * rng.random(), 7 + 2 * rng.random(), 7 + 2 * rng.random()))
    for i in range(12):                                        # decoys score worse
        rows.append(('dec%02d' % i, 0, -3 - 2 * rng.random(), 3 + 2 * rng.random(), 3 + 2 * rng.random()))
    df = pd.DataFrame(rows, columns=['compound_id', 'label', 'vina_score', 'gnina_cnn_affinity', 'rfscore'])
    df.to_csv('benchmark_docked_rescored.csv', index=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--uniprot', default='P11712')
    ap_ns = ap.parse_args()
    log('== receptor ==')
    ca = fetch_receptor(ap_ns.uniprot)
    centre = pocket_from_structure(ca)
    log('pocket centre %.1f %.1f %.1f' % tuple(centre))
    write_pocket(centre)
    log('== poses (RDKit) =='); make_poses(centre)
    log('== benchmark =='); write_benchmark()
    log('\nDone. Open Week05_Workshop.ipynb in this folder and run it.')


if __name__ == '__main__':
    main()
