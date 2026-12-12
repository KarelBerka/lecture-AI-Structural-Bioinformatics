#!/usr/bin/env python3
"""
Week 3 precompute: build the ESM-2 input bundle the workshop notebook reads.

This script is SELF-CONTAINED. It does not depend on any other week's outputs: it downloads
its own reference structure from the AlphaFold database and runs ESM-2 on that sequence.

Run it ONCE (ideally on a GPU node; CPU works but the masked-marginal step is slow), then open
Week03_Workshop.ipynb from the same folder. Re-running is cheap: existing outputs are kept.

    python week03_precompute.py                      # defaults: CYP2C9 (UniProt P11712), ESM-2 150M
    python week03_precompute.py --uniprot P24941 --model facebook/esm2_t30_150M_UR50D
    python week03_precompute.py --model facebook/esm2_t33_650M_UR50D   # the big model
    python week03_precompute.py --quick              # wt-marginal (1 pass) instead of masked-marginal

Outputs (under week03/esm/ and week03/):
    week03/<target>_reference.fasta
    week03/<target>_reference.pdb
    week03/esm/<target>_emb_layer<L>.pt            # {'residue': LxD, 'protein': D, 'layer': L, 'seq': str}
    week03/esm/<target>_masked_marginal_full.csv   # columns: fasta_idx, wt, mut, score
    week03/esm/<target>_contacts.npy               # LxL predicted contact probabilities
    week03/esm/<target>_true_contacts.npy          # LxL, Cbeta-Cbeta < 8 A from the reference structure
"""
import os, sys, json, argparse, urllib.request
import numpy as np

AA = list('ACDEFGHIKLMNPQRSTVWY')


def log(*a):
    print(*a); sys.stdout.flush()


def fetch_reference(uniprot, target, outdir):
    """Download the AlphaFold model for a UniProt accession; write reference.pdb + reference.fasta.
    AlphaFold models cover the full sequence with no gaps, so structure and sequence line up 1:1."""
    os.makedirs(outdir, exist_ok=True)
    pdb_path = os.path.join(outdir, '%s_reference.pdb' % target)
    fasta_path = os.path.join(outdir, '%s_reference.fasta' % target)
    if not os.path.exists(pdb_path):
        api = 'https://alphafold.ebi.ac.uk/api/prediction/' + uniprot
        meta = json.loads(urllib.request.urlopen(api, timeout=60).read().decode())[0]
        log('downloading', meta['pdbUrl'].split('/')[-1])
        urllib.request.urlretrieve(meta['pdbUrl'], pdb_path)
    from Bio.PDB import PDBParser
    try:
        from Bio.PDB.Polypeptide import three_to_one as t3
    except ImportError:
        from Bio.Data.PDBData import protein_letters_3to1 as _m
        t3 = lambda r: _m.get(r, 'X')
    chain = next(PDBParser(QUIET=True).get_structure('r', pdb_path)[0].get_chains())
    residues = [r for r in chain if r.id[0] == ' ']
    seq = ''.join(t3(r.get_resname()) for r in residues)
    with open(fasta_path, 'w') as fh:
        fh.write('>%s\n%s\n' % (target, seq))
    return pdb_path, fasta_path, seq, residues


def true_contacts(residues, cutoff=8.0):
    """L x L boolean: Cbeta-Cbeta (CA for glycine) distance < cutoff."""
    import numpy as np
    def cb(r):
        a = 'CB' if r.has_id('CB') else 'CA'
        return r[a].coord if r.has_id(a) else None
    xyz = np.array([cb(r) for r in residues], dtype=float)
    d = np.linalg.norm(xyz[:, None, :] - xyz[None, :, :], axis=-1)
    return (d < cutoff).astype(np.int8)


def run_esm(seq, model_name, quick=False):
    """Return (residue_emb LxD, protein_emb D, layer, contacts LxL, masked_marginal DataFrame)."""
    import torch
    from transformers import AutoTokenizer, AutoModelForMaskedLM
    import pandas as pd

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    log('device:', device, '| model:', model_name)
    tok = AutoTokenizer.from_pretrained(model_name)
    try:
        model = AutoModelForMaskedLM.from_pretrained(model_name, output_hidden_states=True,
                                                     attn_implementation='eager').to(device).eval()
    except Exception:
        model = AutoModelForMaskedLM.from_pretrained(model_name, output_hidden_states=True).to(device).eval()
    layer = model.config.num_hidden_layers

    enc = tok(seq, return_tensors='pt').to(device)
    ids = enc['input_ids']
    with torch.no_grad():
        out = model(**enc)
    hs = out.hidden_states[layer][0]                      # (L+2, D) incl. CLS/EOS
    residue = hs[1:-1].float().cpu().numpy()              # strip CLS/EOS -> (L, D)
    protein = residue.mean(0)

    # contacts: ESM contact head if available, else |attention| symmetrised proxy
    base = model.esm if hasattr(model, 'esm') else model
    try:
        with torch.no_grad():
            contacts = base.predict_contacts(ids, enc['attention_mask'])[0].float().cpu().numpy()
    except Exception as e:
        log('contact head unavailable (%s); deriving a proxy from attention' % e)
        with torch.no_grad():
            att = model(**enc, output_attentions=True).attentions
        a = torch.stack(att, 0).mean(0).mean(1)[0][1:-1, 1:-1]   # avg layers+heads, strip CLS/EOS
        contacts = ((a + a.T) / 2).float().cpu().numpy()

    # per-position scores: masked-marginal (L passes) or wt-marginal (1 pass, --quick)
    mask_id = tok.mask_token_id
    aa_ids = {a: tok.convert_tokens_to_ids(a) for a in AA}
    rows = []
    if quick:
        log('scoring: wt-marginal (1 forward pass)')
        with torch.no_grad():
            logp = torch.log_softmax(model(**enc).logits[0], -1).cpu()
        for i, wt in enumerate(seq):
            base = logp[i + 1, aa_ids[wt]].item()
            for mut in AA:
                rows.append((i, wt, mut, logp[i + 1, aa_ids[mut]].item() - base))
    else:
        log('scoring: masked-marginal (%d forward passes)' % len(seq))
        for i, wt in enumerate(seq):
            masked = ids.clone(); masked[0, i + 1] = mask_id
            with torch.no_grad():
                logp = torch.log_softmax(model(input_ids=masked,
                                               attention_mask=enc['attention_mask']).logits[0, i + 1], -1).cpu()
            base = logp[aa_ids[wt]].item()
            for mut in AA:
                rows.append((i, wt, mut, logp[aa_ids[mut]].item() - base))
            if (i + 1) % 25 == 0:
                log('  %d / %d' % (i + 1, len(seq)))
    mm = pd.DataFrame(rows, columns=['fasta_idx', 'wt', 'mut', 'score'])
    return residue, protein, layer, contacts, mm


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--uniprot', default='P11712', help='UniProt accession for the reference (default CYP2C9)')
    ap.add_argument('--target', default=None, help='short name for output files (default: lowercased uniprot)')
    ap.add_argument('--model', default='facebook/esm2_t30_150M_UR50D', help='ESM-2 checkpoint on HuggingFace')
    ap.add_argument('--quick', action='store_true', help='wt-marginal (1 pass) instead of masked-marginal')
    ap.add_argument('--outdir', default='week03', help='output root (default: week03)')
    args = ap.parse_args()
    target = args.target or args.uniprot.lower()
    esmdir = os.path.join(args.outdir, 'esm')
    os.makedirs(esmdir, exist_ok=True)

    log('== reference ==')
    pdb_path, fasta_path, seq, residues = fetch_reference(args.uniprot, target, args.outdir)
    log('reference: %s  (%d residues)' % (target, len(seq)))

    tc_path = os.path.join(esmdir, '%s_true_contacts.npy' % target)
    np.save(tc_path, true_contacts(residues))
    log('wrote', tc_path)

    log('== ESM-2 ==')
    import torch
    residue, protein, layer, contacts, mm = run_esm(seq, args.model, quick=args.quick)
    emb_path = os.path.join(esmdir, '%s_emb_layer%d.pt' % (target, layer))
    torch.save({'residue': torch.tensor(residue), 'protein': torch.tensor(protein),
                'layer': layer, 'model': args.model, 'seq': seq}, emb_path)
    np.save(os.path.join(esmdir, '%s_contacts.npy' % target), np.asarray(contacts))
    mm.to_csv(os.path.join(esmdir, '%s_masked_marginal_full.csv' % target), index=False)
    log('wrote embeddings (layer %d, dim %d), contacts and scores for %s' % (layer, residue.shape[1], target))
    log('\nDone. Set TARGET = %r in Week03_Workshop.ipynb (it also auto-discovers it) and run the notebook.' % target)


if __name__ == '__main__':
    main()
