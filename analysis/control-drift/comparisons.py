"""Selected JUMP batch comparison, field map check, and paired alignment summaries.

Run with Python comparisons.py. The working directory does not matter. This
script reads the published results, fits no new model, and writes no data.
"""
import json

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform
from scipy.stats import binomtest, rankdata, ttest_ind, zscore

from controls import RESULTS, replay


def counts():
    batches = {b["batch"]: b for b in replay()["source_2"]["batches"]}
    plates = pd.read_csv(RESULTS / "cell-count-1053600681.csv", dtype={"plate": str})
    data = []
    for key in ["20210726_Batch_7", "20210830_Batch_11"]:
        group = plates.loc[plates.batch == key]
        assert sorted(group.plate) == sorted(batches[key]["plates"])
        values = group.cells_per_well.to_numpy()
        print(key, len(values), "plates,", group.n_wells.sum(), "wells,",
              values.mean(), "±", values.std(ddof=1), "estimated nuclei per field")
        data.append(values)
    earlier, later = data
    change = later.mean() - earlier.mean()
    test = ttest_ind(later, earlier, equal_var=False, alternative="two-sided")
    print("Change", change, "relative %", 100 * change / earlier.mean())
    print("Welch", test, test.confidence_interval())
    shift = json.loads((RESULTS / "e6-what-moved-source_2-first-flag.json").read_text())
    assert shift["batch"] == "20210830_Batch_11"
    print("Texture share of squared displacement from the first batch",
          shift["share_of_displacement"]["by_measurement"]["Texture"])


def density(permutations=99999):
    """Permute 11 lab names, never the 55 pairwise distances independently."""
    wells = pd.read_csv(RESULTS / "e2-embedding.csv")
    # The target plate was oversampled by design. Omit it for this diagnostic.
    centers = wells.loc[~wells.target].groupby("lab")[["pc1", "pc2"]].mean()
    labs = replay()
    typical = np.array([np.median([b["cells_per_well"] for b in labs[lab]["batches"]])
                        for lab in centers.index])
    assert len(centers) == 11
    a = zscore(rankdata(pdist(centers)))
    b = zscore(rankdata(pdist(typical[:, None])))
    observed = np.mean(a * b)
    n = len(centers)
    pairs = np.triu_indices(n, 1)
    rng = np.random.default_rng(42)
    perm = np.argsort(rng.random((permutations, n)), axis=1)
    scrambled = squareform(b)[perm[:, pairs[0]], perm[:, pairs[1]]]
    rho = scrambled @ a / len(a)
    p = (1 + (np.abs(rho) >= abs(observed) - 1e-12).sum()) / (permutations + 1)
    print("Count gap vs. map distance, Spearman", observed, "two-sided permutation p", p)


def alignment():
    points = pd.read_csv(RESULTS / "e12-points.csv")
    panel = json.loads((RESULTS / "e12-field-normalization.json").read_text())["compounds"]
    for drugs in (panel, points.compound.unique()):
        wide = points[points.compound.isin(drugs)].pivot(
            index=["lab", "batch", "compound"], columns="method", values="agree_field")
        assert wide[["field", "raw", "own"]].notna().all().all()
        batches = wide.groupby(level=["lab", "batch"]).mean()
        labs = batches.groupby(level="lab").mean()
        assert len(batches) == 125 and len(labs) == 11
        print(len(drugs), "reference drugs")
        for method in ["raw", "own"]:
            change = batches.field - batches[method]
            differences = labs.field - labs[method]
            wins = int((differences > 0).sum())
            assert not (differences == 0).any()
            # Conditional descriptive check. Overlapping references couple labs.
            nominal = binomtest(wins, len(labs), alternative="two-sided").pvalue
            print(method, "→ field", batches[method].mean(), batches.field.mean(),
                  "delta", change.mean(), "batches improved", int((change > 0).sum()),
                  "labs improved", wins, "lab range", differences.min(), differences.max(),
                  "nominal two-sided sign p", nominal)


if __name__ == "__main__":
    counts()
    density()
    alignment()
