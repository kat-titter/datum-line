"""Load the published E2 projection and E9 runs without copying data into this folder."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent.parent / "results"
SEEDS = range(100)


def replay():
    return json.loads((RESULTS / "e9-replay.json").read_text(encoding="utf-8"))["labs"]


def outcomes():
    path = RESULTS / "e10-certificate-predicts-answer.json"
    return json.loads(path.read_text(encoding="utf-8"))["batches"]


def load_plates():
    """Return plate metadata and an array of shape (plates, 8 vehicle wells, 2 PCs)."""
    labels = pd.DataFrame(
        dict(lab=lab, batch=b["batch"], run=b["run"], plate=plate,
             drift=b["from_baseline"], outside=b["verdict"] == "outside",
             count=b["cells_per_well"])
        for lab, site in replay().items() for b in site["batches"] for plate in b["plates"]
    )
    wells = pd.read_csv(RESULTS / "e2-embedding.csv", dtype={"plate": str})
    # E2 retains the entire example plate. Give all remaining plates equal weight.
    wells = wells.loc[~wells.target].merge(
        labels, on=["lab", "plate"], how="left", validate="many_to_one", indicator=True
    )
    unmatched = set(wells.loc[wells._merge == "left_only", "plate"])
    if unmatched != {"EC000157real"}:
        raise ValueError(f"Check E2 and E9 plate coverage. Missing from E9: {unmatched}")
    wells = (wells.loc[wells._merge == "both"]
             .sort_values(["lab", "run", "plate"], kind="stable")
             .reset_index(drop=True))
    wells["run"] = wells.run.astype(int)
    wells["outside"] = wells.outside.astype(bool)
    if not (wells.groupby(["lab", "plate"]).size() == 8).all():
        raise ValueError("Expected eight sampled vehicle wells per plate")
    plates = wells.iloc[::8][labels.columns].reset_index(drop=True)
    data = wells[["pc1", "pc2"]].to_numpy().reshape(len(plates), 8, 2)
    if len(plates) != 1870 or (plates.run > 1).sum() != 1646 or not np.isfinite(data).all():
        raise ValueError("Unexpected input coverage. Check SHA256SUMS against the source files.")
    return plates, data


def split_wells(data, rng):
    """Use four controls to estimate the plate mean and score the four other wells."""
    order = np.argsort(rng.random(data.shape[:2]), axis=1)
    controls, test = np.split(np.take_along_axis(data, order[..., None], axis=1), 2, axis=1)
    center = controls.mean(axis=1, keepdims=True)
    return controls - center, test - center
