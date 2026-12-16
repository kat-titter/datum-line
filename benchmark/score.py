"""Run the public normalization exercise. Python 3.10+ and NumPy only."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
METHODS = ("none", "center", "zscore", "robust")
DRUGS = ("AMG 900", "dexamethasone", "FK-866", "NVS-PAK1-1", "quinidine", "TC-S-7004", "aloxistatin")
BUDGETS = (16, 8, 4)


def dataset(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len({(r["source"], r["plate"], r["well"]) for r in rows}) == len(rows) == 2016
    features = [c for c in list(rows[0])[9:] if c != "Cells_AreaShape_FormFactor"]
    assert len(features) == 23
    assert sum(not r["Cells_AreaShape_FormFactor"] for r in rows) == 116
    plates = list(dict.fromkeys((r["source"], r["plate"], r["pair"]) for r in rows))
    assert len(plates) == 22
    data = []
    for source, plate, pair in plates:
        part = [r for r in rows if r["source"] == source and r["plate"] == plate]
        def group(role, treatment, n):
            g = sorted([r for r in part if r["role"] == role and r["treatment"] == treatment],
                       key=lambda r: int(r["rank"]))
            assert len(g) == n
            return [[float(r[c]) for c in features] for r in g]
        data.append(group("fit", "DMSO", 16) + group("check", "DMSO", 16)
                    + [v for drug in DRUGS for v in group("test", drug, 4)])
    data = np.array(data)
    assert np.isfinite(data).all() and data.shape == (22, 60, 23)
    return data, plates, features


def perturb(data, plates, features):
    """Synthetic stress test in feature space. Never change the source CSV."""
    changed = data.copy()
    b_plates = [i for i, (_, _, pair) in enumerate(plates) if pair == "B"]
    signal = [j for j, c in enumerate(features) if "_Intensity_" in c]
    assert len(b_plates) == 11 and len(signal) == 8
    changed[np.ix_(b_plates, np.arange(data.shape[1]), signal)] *= 4
    return changed


def fit(controls, method):
    """Add a method here and in METHODS. Learn only from this plate's allocated DMSO wells.
    Return a function that transforms each well independently, without accessing test labels.
    """
    if method == "none":
        return lambda x: x
    if method == "robust":
        location = np.median(controls, axis=0)
        scale = 1.4826 * np.median(np.abs(controls - location), axis=0)
    elif method in ("center", "zscore"):
        location = controls.mean(axis=0)
        if method == "center":
            return lambda x: x - location
        scale = controls.std(axis=0, ddof=1)
    else:
        raise ValueError(method)
    if np.any(scale <= 0):
        raise ValueError("Degenerate calibration scale")
    return lambda x: (x - location) / scale


def unit(a):
    norm = np.linalg.norm(a, axis=-1, keepdims=True)
    if np.any(norm == 0):
        raise ValueError("No direction in a zero profile")
    return a / norm


def score(data, plates, budget, method):
    adjusted = []
    for plate in data:
        controls = plate[:budget].copy()
        transform = fit(controls, method)
        # The unused fit wells never enter scoring, including the reference scale.
        adjusted.append(transform(np.vstack((controls, plate[16:]))))
    x = np.array(adjusted)
    if not np.isfinite(x).all():
        raise ValueError("Non-finite profiles")
    check = x[:, budget:budget + 16]
    total = check.var(axis=(0, 1))
    if np.any(total <= 0):
        raise ValueError("Constant feature on check wells")
    # Equal numbers per plate. R-squared for plate identity on each feature, then mean.
    variance = (check.mean(axis=1).var(axis=0) / total).mean()

    labels = np.array([s for s, _, _ in plates])
    drugs = x[:, budget + 16:].reshape(len(plates), len(DRUGS), 4, -1).mean(axis=2)
    predictions = np.full((len(plates), len(DRUGS)), -1)
    for lab in np.unique(labels):
        ref = labels != lab
        assert ref.sum() == 20
        # Put features in comparable units using only the other ten labs' fit controls.
        train = x[ref, :budget]
        mean, sd = train.mean(axis=(0, 1)), train.std(axis=(0, 1))
        if np.any(sd <= 0):
            raise ValueError("Reference feature has no variation")
        profiles = (drugs - mean) / sd
        references = unit(profiles[ref].mean(axis=0))
        sim = unit(profiles[~ref]) @ references.T
        winners = sim.argmax(axis=2)
        winners[(sim == sim.max(axis=2, keepdims=True)).sum(axis=2) != 1] = -1
        predictions[~ref] = winners
    correct = predictions == np.arange(len(DRUGS))
    return dict(plate_share=round(float(variance), 8), matches=int(correct.sum()),
                by_drug=correct.sum(axis=0).tolist(), predictions=predictions.tolist())


def run(path):
    data, plates, features = dataset(path)
    results = {}
    for name, values in [("observed", data), ("stress", perturb(data, plates, features))]:
        results[name] = {}
        for budget in BUDGETS:
            row = {m: score(values, plates, budget, m) for m in METHODS}
            results[name][budget] = row
            print(f"{name:8} {budget:2} DMSO", "   ".join(
                f"{m} {v['plate_share']:.1%} / {v['matches']}/154" for m, v in row.items()))
    return dict(drugs=DRUGS, plates=plates, scores=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "profiles.csv")
    parser.add_argument("--output", type=Path, help="Write all predictions as JSON")
    args = parser.parse_args()
    report = run(args.input)
    if args.output:
        args.output.write_text(json.dumps(report, separators=(",", ":")) + "\n")
