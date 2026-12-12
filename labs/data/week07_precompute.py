#!/usr/bin/env python3
"""
Week 7 precompute: build the Capstone toolkit & demo artefacts read by Week07_Workshop.ipynb.

Writes cleanly under `week07/`:
    week07/panels_template.py       - 3-panel Matplotlib figure builder (+ CLI for Step 5 repro check)
    week07/demo_artefacts/          - complete consistent Weeks 2-6 demo outputs
    week07/team_B_demo/             - minimal neighbour-team capstone tree for Step 5 reproducibility check
    week07/report_skeleton.md       - take-home report template
    week07/peer_review_rubric.md    - 5-criterion rubric for Step 6
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PANELS_TEMPLATE_PY = r'''"""Pre-wired 3-panel figure template for the Week 7 Capstone.

Students only fill `SLOTS` and `CAPTIONS`, then call `panel_A()`, `panel_B()`, `panel_C()`.
Also supports CLI execution for Step 5 cross-team reproducibility testing:
    python panels_template.py --panel A --slots slots.json --out panel_A.png
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SLOTS: dict[str, str] = {
    "A_confidence_png": "",
    "A_decision_csv": "",
    "A_reference_md": "",
    "B_hotspots_csv": "",
    "B_selfcons_csv": "",
    "C_ranking_csv": "",
    "C_evidence_csv": "",
}

CAPTIONS: dict[str, str] = {
    "A": "Panel A — Structure prediction confidence & reference choice.",
    "B": "Panel B — ESM-2 hotspot nomination & binder self-consistency.",
    "C": "Panel C — Consensus docking enrichment & MD evidence grades.",
}


def report_filled(panel: str) -> str:
    keys = [k for k in SLOTS if k.startswith(panel + "_")]
    filled = [k for k in keys if SLOTS[k] and Path(SLOTS[k]).exists()]
    return f"{len(filled)}/{len(keys)} ({', '.join(filled)})"


def panel_A(out: str = "capstone/figures/panel_A_structure_confidence.png") -> str:
    fig, axes = plt.subplots(2, 1, figsize=(5.2, 5.4), gridspec_kw={"height_ratios": [1.8, 1.0]})
    img_path = SLOTS.get("A_confidence_png", "")
    if img_path and Path(img_path).exists():
        axes[0].imshow(mpimg.imread(img_path))
        axes[0].axis("off")
        axes[0].set_title("A1. pLDDT & PAE (frozen reference)", fontsize=9, fontweight="bold")
    else:
        axes[0].text(0.5, 0.5, "Missing A_confidence_png", ha="center", va="center")
        axes[0].axis("off")

    csv_path = SLOTS.get("A_decision_csv", "")
    if csv_path and Path(csv_path).exists():
        df = pd.read_csv(csv_path)
        x = np.arange(len(df))
        axes[1].bar(x, df["mean_plddt"], color=["#006BAB", "#65CBF3"][: len(df)], width=0.5)
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(df["model"], fontsize=8)
        axes[1].set_ylim(0, 105)
        axes[1].set_ylabel("Mean pLDDT", fontsize=8)
        axes[1].axhline(70, ls="--", lw=0.8, color="#ED7D31")
        axes[1].set_title("A2. Candidate model comparison", fontsize=9, fontweight="bold")
    else:
        axes[1].text(0.5, 0.5, "Missing A_decision_csv", ha="center", va="center")
        axes[1].axis("off")

    fig.suptitle(CAPTIONS.get("A", ""), fontsize=8, y=0.02)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out


def panel_B(out: str = "capstone/figures/panel_B_representation_design.png") -> str:
    fig, axes = plt.subplots(2, 1, figsize=(5.2, 5.4))

    hot_path = SLOTS.get("B_hotspots_csv", "")
    if hot_path and Path(hot_path).exists():
        h = pd.read_csv(hot_path).head(8)
        labels = [f"{r.wt}{int(r.pdb_resid)}" for _, r in h.iterrows()]
        axes[0].barh(labels[::-1], h["mean_score"].values[::-1], color="#006BAB")
        axes[0].axvline(0, color="black", lw=0.7)
        axes[0].set_xlabel("ESM-2 mean masked-marginal", fontsize=8)
        axes[0].set_title("B1. Top nominated residues (Week 3)", fontsize=9, fontweight="bold")
    else:
        axes[0].text(0.5, 0.5, "Missing B_hotspots_csv", ha="center", va="center")
        axes[0].axis("off")

    sc_path = SLOTS.get("B_selfcons_csv", "")
    if sc_path and Path(sc_path).exists():
        sc = pd.read_csv(sc_path)
        passed = (sc["scrmsd"] < 2.0) & (sc["mean_plddt"] > 80.0)
        axes[1].scatter(sc.loc[passed, "scrmsd"], sc.loc[passed, "mean_plddt"], c="#2A9D8F", s=45, label="Pass")
        axes[1].scatter(sc.loc[~passed, "scrmsd"], sc.loc[~passed, "mean_plddt"], c="#E76F51", s=45, label="Reject")
        axes[1].axvline(2.0, ls="--", lw=0.8, color="#44546A")
        axes[1].axhline(80.0, ls="--", lw=0.8, color="#44546A")
        axes[1].set_xlabel("scRMSD (A)", fontsize=8)
        axes[1].set_ylabel("Mean pLDDT", fontsize=8)
        axes[1].legend(fontsize=7, loc="lower left")
        axes[1].set_title("B2. Binder self-consistency (Week 4)", fontsize=9, fontweight="bold")
    else:
        axes[1].text(0.5, 0.5, "Missing B_selfcons_csv", ha="center", va="center")
        axes[1].axis("off")

    fig.suptitle(CAPTIONS.get("B", ""), fontsize=8, y=0.02)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out


def panel_C(out: str = "capstone/figures/panel_C_docking_simulation.png") -> str:
    fig, axes = plt.subplots(2, 1, figsize=(5.2, 5.4))

    rk_path = SLOTS.get("C_ranking_csv", "")
    if rk_path and Path(rk_path).exists():
        df = pd.read_csv(rk_path)
        cand = df[df["label"].isna()].sort_values("consensus_rank").head(8)
        axes[0].barh(cand["compound_id"].values[::-1], cand["consensus_rank"].values[::-1], color="#44546A")
        axes[0].set_xlabel("Consensus rank (lower = better)", fontsize=8)
        axes[0].set_title("C1. Top candidate ligands (Week 5)", fontsize=9, fontweight="bold")
    else:
        axes[0].text(0.5, 0.5, "Missing C_ranking_csv", ha="center", va="center")
        axes[0].axis("off")

    ev_path = SLOTS.get("C_evidence_csv", "")
    if ev_path and Path(ev_path).exists():
        ev = pd.read_csv(ev_path)
        palette = {"solid": "#2A9D8F", "directional": "#E9C46A", "do not over-interpret": "#E76F51", "none": "#CCCCCC"}
        scores = {"solid": 3, "directional": 2, "do not over-interpret": 1, "none": 0.4}
        y = np.arange(len(ev))
        vals = [scores.get(str(t).strip().lower(), 1) for t in ev["trust"]]
        cols = [palette.get(str(t).strip().lower(), "#999999") for t in ev["trust"]]
        bars = axes[1].barh(y, vals, color=cols, edgecolor="#333333", lw=0.6)
        for bar, t in zip(bars, ev["trust"]):
            if str(t).strip().lower() == "none":
                bar.set_hatch("///")
        axes[1].set_yticks(y)
        axes[1].set_yticklabels(ev["finding"], fontsize=7)
        axes[1].set_xticks([0.4, 1, 2, 3])
        axes[1].set_xticklabels(["not\nmeas.", "do not\nover-int.", "direct.", "solid"], fontsize=7)
        axes[1].set_title("C2. Dynamics evidence grades (Week 6)", fontsize=9, fontweight="bold")
    else:
        axes[1].text(0.5, 0.5, "Missing C_evidence_csv", ha="center", va="center")
        axes[1].axis("off")

    fig.suptitle(CAPTIONS.get("C", ""), fontsize=8, y=0.02)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", choices=["A", "B", "C"], required=True)
    ap.add_argument("--slots", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    cfg = json.loads(Path(args.slots).read_text(encoding="utf-8"))
    SLOTS.update(cfg.get("slots", cfg))
    CAPTIONS.update(cfg.get("captions", {}))
    fn = {"A": panel_A, "B": panel_B, "C": panel_C}[args.panel]
    default_out = f"capstone/figures/panel_{args.panel}_regen.png"
    print("Regenerated:", fn(args.out or default_out))


if __name__ == "__main__":
    main()
'''


def make_demo_confidence_png(path: Path) -> None:
    rng = np.random.default_rng(5)
    x = np.arange(1, 491)
    plddt = np.clip(92 - 22 * np.exp(-((x - 160) / 18) ** 2) - 38 * np.exp(-((x - 15) / 10) ** 2) + rng.normal(0, 1.5, len(x)), 35, 99)
    fig, ax = plt.subplots(figsize=(5.5, 2.6))
    for y0, y1, c in [(90, 100, "#0053D6"), (70, 90, "#65CBF3"), (50, 70, "#FFDB13"), (0, 50, "#FF7D45")]:
        ax.axhspan(y0, y1, color=c, alpha=0.14)
    ax.plot(x, plddt, lw=1.2, color="#006BAB", label="AF3 top")
    ax.set_ylim(0, 100)
    ax.set_xlabel("Residue")
    ax.set_ylabel("pLDDT")
    ax.set_title("Demo CYP2C9 pLDDT trace (Week 2)")
    ax.legend(fontsize=8)
    plt.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    root = Path("week07")
    demo = root / "demo_artefacts"
    team_b = root / "team_B_demo"
    for d in [root, demo, team_b / "module1", team_b / "run", team_b / "capstone/figures"]:
        d.mkdir(parents=True, exist_ok=True)

    (root / "panels_template.py").write_text(PANELS_TEMPLATE_PY, encoding="utf-8")
    (team_b / "panels_template.py").write_text(PANELS_TEMPLATE_PY, encoding="utf-8")

    # Module 1 demo artefacts
    make_demo_confidence_png(demo / "confidence.png")
    make_demo_confidence_png(team_b / "module1/confidence.png")
    dec_df = pd.DataFrame([
        {"model": "AF3_top", "file": "cyp2c9-50ola_model.cif", "mean_plddt": 91.4, "min_plddt": 44.2, "ptm": 0.91, "clashscore": "approx 2.1 / 1000 atoms", "rama_outlier_pct": 0.4},
        {"model": "ESMFold", "file": "cyp2c9-88.pdb", "mean_plddt": 86.2, "min_plddt": 38.7, "ptm": None, "clashscore": "approx 3.4 / 1000 atoms", "rama_outlier_pct": 0.8},
    ])
    dec_df.to_csv(demo / "reference_structure_decision_matrix.csv", index=False)
    dec_df.to_csv(team_b / "module1/reference_structure_decision_matrix.csv", index=False)
    ref_md = (
        "# Frozen Reference Structure (Demo — CYP2C9 P11712)\n"
        "- Chosen file: `week02/af2/cyp2c9-50ola/cyp2c9-50ola_model.cif` (chain A, residues 1–490)\n"
        "- Flagged low-confidence regions: N-terminal transmembrane anchor (residues 1–28, pLDDT < 70)\n"
        "- Weakest line of evidence: no experimental holo conformation with our team ligand.\n"
    )
    (demo / "REFERENCE.md").write_text(ref_md, encoding="utf-8")
    (team_b / "module1/REFERENCE.md").write_text(ref_md, encoding="utf-8")

    # Module 2 demo artefacts
    pd.DataFrame([
        {"fasta_idx": 434, "pdb_resid": 435, "wt": "C", "mean_score": -6.82, "contact_degree": 14, "rel_sasa": 0.04, "role": "fix"},
        {"fasta_idx": 300, "pdb_resid": 301, "wt": "T", "mean_score": -5.41, "contact_degree": 11, "rel_sasa": 0.08, "role": "fix"},
        {"fasta_idx": 292, "pdb_resid": 293, "wt": "D", "mean_score": -4.95, "contact_degree": 10, "rel_sasa": 0.12, "role": "fix"},
        {"fasta_idx": 113, "pdb_resid": 114, "wt": "F", "mean_score": -3.88, "contact_degree": 9, "rel_sasa": 0.18, "role": "hotspot"},
        {"fasta_idx": 107, "pdb_resid": 108, "wt": "R", "mean_score": -3.52, "contact_degree": 8, "rel_sasa": 0.25, "role": "hotspot"},
        {"fasta_idx": 475, "pdb_resid": 476, "wt": "F", "mean_score": -2.90, "contact_degree": 7, "rel_sasa": 0.29, "role": "diversify"},
    ]).to_csv(demo / "hotspots.csv", index=False)

    pd.DataFrame([
        {"design": "binder_001", "sequence": 1, "scrmsd": 1.21, "mean_plddt": 88.4},
        {"design": "binder_001", "sequence": 2, "scrmsd": 1.42, "mean_plddt": 85.1},
        {"design": "binder_003", "sequence": 1, "scrmsd": 1.68, "mean_plddt": 83.7},
        {"design": "binder_001", "sequence": 3, "scrmsd": 1.55, "mean_plddt": 73.8},
        {"design": "binder_003", "sequence": 3, "scrmsd": 3.45, "mean_plddt": 87.6},
        {"design": "binder_004", "sequence": 2, "scrmsd": 4.18, "mean_plddt": 68.5},
    ]).to_csv(demo / "selfconsistency.csv", index=False)

    (demo / "ORDER.md").write_text(
        "# Order Decision (Demo)\n- Selected: `binder_001` seq 1 (scRMSD 1.21 A, pLDDT 88.4)\n"
        "- Ranked computational hypothesis; complex ipTM and wet-lab expression unmeasured.\n",
        encoding="utf-8",
    )
    (demo / "BIOSECURITY.md").write_text(
        "# Biosecurity Screening Reflection (Demo)\n- Screened gene-synthesis provider (IBBIS Common Mechanism).\n",
        encoding="utf-8",
    )

    # Module 3 demo artefacts
    pd.DataFrame([
        {"compound_id": "lig06", "label": np.nan, "vina_score": -8.9, "gnina_cnn_affinity": 7.6, "rfscore": 7.3, "consensus_rank": 6.3},
        {"compound_id": "lig01", "label": np.nan, "vina_score": -8.4, "gnina_cnn_affinity": 7.1, "rfscore": 6.9, "consensus_rank": 11.7},
        {"compound_id": "lig10", "label": np.nan, "vina_score": -7.8, "gnina_cnn_affinity": 6.6, "rfscore": 6.4, "consensus_rank": 18.0},
        {"compound_id": "lig00", "label": np.nan, "vina_score": -7.1, "gnina_cnn_affinity": 5.9, "rfscore": 5.8, "consensus_rank": 26.5},
        {"compound_id": "act00", "label": 1.0, "vina_score": -9.1, "gnina_cnn_affinity": 7.9, "rfscore": 7.7, "consensus_rank": 3.0},
        {"compound_id": "dec00", "label": 0.0, "vina_score": -6.2, "gnina_cnn_affinity": 5.1, "rfscore": 5.2, "consensus_rank": 38.0},
    ]).to_csv(demo / "consensus_ranking.csv", index=False)

    (demo / "run_manifest.json").write_text(
        json.dumps({"receptor": "week02_reference", "consensus": "rank average", "selected_complex": "lig06"}, indent=2),
        encoding="utf-8",
    )
    pd.DataFrame([
        ("ligand pose stability (RMSD)", "solid", "plateaued over 500 ps; local stability only"),
        ("pocket flexibility (RMSF)", "directional", "per-residue trends robust, magnitudes are not"),
        ("contact persistence", "directional", "occupancies from 60 frames, 500 ps window"),
        ("GBSA end-point score", "directional", "entropy omitted, single-trajectory, ranking only"),
        ("metadynamics FES", "do not over-interpret", "1 ns bias, surface unconverged"),
        ("binder dynamics evidence", "none", "no Week 4 complex trajectory produced this term"),
    ], columns=["finding", "trust", "justification"]).to_csv(demo / "week6_evidence.csv", index=False)

    # Neighbour team B demo repo for Step 5 reproducibility test
    (team_b / "run/seeds.json").write_text(json.dumps({"colabfold": 7, "rfdiffusion": 42, "vina": 11, "openmm": 2024}, indent=2), encoding="utf-8")
    (team_b / "run/manifest.json").write_text(json.dumps({"substituted": {}, "msa_db": "uniref30_2302"}, indent=2), encoding="utf-8")
    (team_b / "slots.json").write_text(json.dumps({
        "slots": {
            "A_confidence_png": "module1/confidence.png",
            "A_decision_csv": "module1/reference_structure_decision_matrix.csv",
            "A_reference_md": "module1/REFERENCE.md",
        },
        "captions": {"A": "Team B Panel A — regenerated cleanly."},
    }, indent=2), encoding="utf-8")

    # Skeleton & rubric docs
    (root / "report_skeleton.md").write_text(
        "# Capstone Report Skeleton (MUNI C3760)\n\n"
        "## 1. Headline Claim\n_One honest sentence matching your uncertainty dossier._\n\n"
        "## 2. Three-Panel Graphical Abstract\nInsert `capstone/figures/graphical_abstract.png`.\n\n"
        "## 3. Uncertainty Dossier\nInsert `capstone/report/uncertainty_dossier.csv` and state weakest link + correlated errors.\n\n"
        "## 4. Limitations & Single Cheapest Next Experiment\n\n"
        "## 5. Ethics & Biosecurity (Specific to Your Capability Class)\n",
        encoding="utf-8",
    )
    (root / "peer_review_rubric.md").write_text(
        "# Peer Review Rubric (1–5 scale per criterion)\n\n"
        "1. **Scientific rigour** — methods, controls, and units match claims.\n"
        "2. **Uncertainty handling** — weakest link named, unmeasured stages left blank, no overclaiming.\n"
        "3. **Reproducibility** — seeds, lockfile, manifest, and panel regeneration succeed.\n"
        "4. **Clarity** — graphical abstract legible at 25% zoom; caption consistent with dossier.\n"
        "5. **Ethics & biosecurity** — analyses the team's own capability class rather than generic AI.\n\n"
        "Include **2 strengths** and **2 actionable comments** (each naming a file/figure and a concrete change).\n",
        encoding="utf-8",
    )
    print("Done. Capstone toolkit & demo artefacts written under week07/.")


if __name__ == "__main__":
    main()
