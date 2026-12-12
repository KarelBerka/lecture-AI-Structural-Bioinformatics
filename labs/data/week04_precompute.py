#!/usr/bin/env python3
"""
Week 4 precompute: build the demo backbone/design bundle the workshop notebook reads.

Self-contained: it downloads its own target (an AlphaFold model), marks three hotspot residues, and
generates six small helical "binder" backbones (each a real helical fragment placed against the
hotspots, so the geometry is valid), plus ProteinMPNN-style sequence files and a ColabFold-style
self-consistency table. The design content is synthetic and benign; the file shapes are real so
every analysis cell runs.

    python week04_precompute.py                 # target = CYP2C9 (UniProt P11712)
    python week04_precompute.py --uniprot P24941

Writes under week04/:
    week04/target_clean.pdb
    week04/rfdiffusion/hotspots.json, binder_000.pdb .. binder_005.pdb
    week04/mpnn/binder_00X_seqs.fa
    week04/colabfold/selfconsistency.csv, binder_001_seq1_rank_001.pdb
"""
import os, sys, json, argparse, urllib.request
import numpy as np

HOT = [31, 54, 58]                      # hotspot residue numbers on the target (match the notebook)
AA = list('ACDEFGHIKLMNPQRSTVWY')


def log(*a):
    print(*a); sys.stdout.flush()


def fetch_target(uniprot, out):
    if not os.path.exists(out):
        api = 'https://alphafold.ebi.ac.uk/api/prediction/' + uniprot
        url = json.loads(urllib.request.urlopen(api, timeout=60).read().decode())[0]['pdbUrl']
        log('downloading target', url.split('/')[-1])
        urllib.request.urlretrieve(url, out)
    from Bio.PDB import PDBParser
    return PDBParser(QUIET=True).get_structure('t', out)[0]


def helical_fragment(model, length=22):
    """Pick a helical window of chain A by phi/psi, return its residues (a real, valid backbone)."""
    from Bio.PDB.Polypeptide import PPBuilder
    best = None
    for pp in PPBuilder().build_peptides(model['A']):
        ang = pp.get_phi_psi_list()
        res = list(pp)
        for s in range(0, len(res) - length):
            win = ang[s:s + length]
            hel = sum(1 for a in win if a[0] and a[1]
                      and -100 < np.degrees(a[0]) < -30 and -80 < np.degrees(a[1]) < -5)
            if best is None or hel > best[0]:
                best = (hel, res[s:s + length])
    return best[1]


def write_binder(target_model, frag, chain_b_id, offset, out_path):
    """Write a 2-chain PDB: target as chain A + the fragment (translated by `offset`) as chain B."""
    from Bio.PDB import Structure, Model, Chain, Residue, Atom, PDBIO
    st = Structure.Structure('d'); m = Model.Model(0); st.add(m)
    # chain A: the target (copy)
    import copy
    a = copy.deepcopy(target_model['A']); a.id = 'A'; m.add(a)
    # chain B: the fragment, renumbered from 1, translated
    b = Chain.Chain(chain_b_id)
    for j, r in enumerate(frag, start=1):
        nr = Residue.Residue((' ', j, ' '), r.get_resname(), ' ')
        for at in r:
            if at.element == 'H':
                continue
            na = Atom.Atom(at.get_name(), at.coord + offset, at.get_bfactor(), at.get_occupancy(),
                           at.get_altloc(), at.get_fullname(), at.get_serial_number(), at.element)
            nr.add(na)
        b.add(nr)
    m.add(b)
    io = PDBIO(); io.set_structure(st); io.save(out_path)


def seat_offset(target_model):
    """Vector that moves a fragment's centroid to just outside the hotspot centroid."""
    import numpy as np
    chain = target_model['A']
    hot_xyz = np.array([chain[r]['CA'].coord for r in HOT])
    centre = hot_xyz.mean(0)
    out = centre + (centre - np.array([c['CA'].coord for c in chain if c.has_id('CA')]).mean(0))
    direction = (out - centre); direction = direction / (np.linalg.norm(direction) + 1e-6)
    return centre, direction


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--uniprot', default='P11712')
    args = ap.parse_args()
    os.makedirs('week04/rfdiffusion', exist_ok=True)
    os.makedirs('week04/mpnn', exist_ok=True)
    os.makedirs('week04/colabfold', exist_ok=True)

    log('== target ==')
    model = fetch_target(args.uniprot, 'week04/target_clean.pdb')
    json.dump({'chain': 'A', 'res': HOT, 'contigs': '[A1-490/0 20-30]'},
              open('week04/rfdiffusion/hotspots.json', 'w'))

    frag = helical_fragment(model)
    centre, direction = seat_offset(model)
    frag_centroid = np.array([a.coord for r in frag for a in r if a.element != 'H']).mean(0)

    log('== 6 binder backbones ==')
    rng = np.random.default_rng(0)
    for i in range(6):
        dist = 5.0 + 2.2 * i                               # binder 0 closest to the hotspots .. 5 farthest
        target_pt = centre + direction * dist + rng.normal(0, 1.0, 3)
        offset = target_pt - frag_centroid
        write_binder(model, frag, 'B', offset, 'week04/rfdiffusion/binder_%03d.pdb' % i)

    log('== ProteinMPNN-style sequences ==')
    L = len(frag)
    for i in range(6):
        with open('week04/mpnn/binder_%03d_seqs.fa' % i, 'w') as fh:
            for s in range(2):
                seq = ''.join(rng.choice(AA, L))
                fh.write('>design=%d, sample=%d, score=%.3f, global_score=%.3f, seqrec=%.2f\n%s\n'
                         % (i, s + 1, 0.8 + 0.6 * rng.random(), 1.0 + 0.6 * rng.random(), rng.random(), seq))

    log('== ColabFold-style self-consistency ==')
    import pandas as pd
    from Bio.PDB import PDBParser, PDBIO, Structure, Model, Chain, Residue, Atom
    rows = []
    for i in range(6):
        rows.append(dict(design=i, sequence=1, scrmsd=round(0.8 + 2.4 * rng.random(), 2),
                         mean_plddt=round(70 + 25 * rng.random(), 1)))
    pd.DataFrame(rows).to_csv('week04/colabfold/selfconsistency.csv', index=False)

    # a "refold" of binder_001 chain B as chain A (coords + small noise), for the scRMSD recompute
    b1 = PDBParser(QUIET=True).get_structure('b', 'week04/rfdiffusion/binder_001.pdb')[0]['B']
    st = Structure.Structure('r'); m = Model.Model(0); st.add(m); ch = Chain.Chain('A'); m.add(ch)
    for j, r in enumerate(b1, start=1):
        nr = Residue.Residue((' ', j, ' '), r.get_resname(), ' ')
        for at in r:
            nr.add(Atom.Atom(at.get_name(), at.coord + rng.normal(0, 1.1, 3), at.get_bfactor(),
                             at.get_occupancy(), at.get_altloc(), at.get_fullname(),
                             at.get_serial_number(), at.element))
        ch.add(nr)
    io = PDBIO(); io.set_structure(st); io.save('week04/colabfold/binder_001_seq1_rank_001.pdb')
    log('\nDone. Open Week04_Workshop.ipynb in this folder and run it.')


if __name__ == '__main__':
    main()
