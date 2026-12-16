"""Test five ways to set a cutoff on identical batch-adjusted vehicle scores."""
import numpy as np
import pandas as pd
from scipy.stats import f

from controls import HERE, SEEDS, load_plates, split_wells

TARGET = 0.05
DRAWS = 100


def distances(plates, controls, test):
    """Fit a covariance on four controls per plate, pooling scatter within each run."""
    scores = np.empty(test.shape[:2])
    f_cut = np.empty(len(plates))
    p = test.shape[-1]
    for idx in plates.groupby(["lab", "run"]).indices.values():
        residuals = controls[idx].reshape(-1, p)
        df = 3 * len(idx)  # four teaching wells per plate minus one plate mean
        cov = residuals.T @ residuals / df
        # Variance of an independent well minus the mean of four controls is 1.25 times its variance.
        scores[idx] = ((test[idx] @ np.linalg.inv(cov)) * test[idx]).sum(axis=-1) / 1.25
        f_cut[idx] = df * p / (df + 1 - p) * f.ppf(1 - TARGET, p, df + 1 - p)
    return scores, f_cut


def evaluate(plates, data, seed):
    rng = np.random.default_rng(seed)
    scores, f_cut = distances(plates, *split_wells(data, rng))
    labs = plates.lab.to_numpy()
    run = plates.run.to_numpy()
    for lab, idx in plates.groupby("lab").indices.items():
        mine = (labs == lab) & (run == 1)
        other = (labs != lab) & (run == 1)
        test = (labs == lab) & (run > 1)
        own_cut = np.quantile(scores[mine], 1 - TARGET, method="higher")
        pooled_cut = np.quantile(scores[other], 1 - TARGET, method="higher")

        # Match calibration plate count. Keep all four scored wells from a selected plate.
        if mine.sum() > other.sum():
            raise ValueError("Insufficient external calibration plates")
        draws = np.argsort(rng.random((DRAWS, other.sum())), axis=1)[:, :mine.sum()]
        matched = scores[other][draws].reshape(DRAWS, -1)
        cutoffs = np.quantile(matched, 1 - TARGET, method="higher", axis=1)
        matched_rates = np.mean(scores[test][None, :, :] > cutoffs[:, None, None], axis=(1, 2))

        prior_cut = np.zeros(len(plates))
        for k in range(2, run[idx].max() + 1):
            previous = scores[idx[run[idx] < k]]
            prior_cut[idx[run[idx] == k]] = np.quantile(previous, 1 - TARGET, method="higher")

        # Take the absolute error within each draw before averaging the matched comparison.
        yield dict(seed=seed, lab=lab,
                   own_first=abs(np.mean(scores[test] > own_cut) - TARGET),
                   other_matched_first=np.abs(matched_rates - TARGET).mean(),
                   other_first=abs(np.mean(scores[test] > pooled_cut) - TARGET),
                   own_prior=abs(np.mean(scores[test] > prior_cut[test, None]) - TARGET),
                   local_F=abs(np.mean(scores[test] > f_cut[test, None]) - TARGET))


def main():
    plates, data = load_plates()
    rows = pd.DataFrame(r for seed in SEEDS for r in evaluate(plates, data, seed))
    results = []
    for scope, group in (("all", rows), ("without_lab_5", rows[rows.lab != "source_5"])):
        # Equal weight per lab. Report quantiles across random splits, in percentage points.
        split_mae = 100 * group.groupby("seed").mean(numeric_only=True)
        for method, errors in split_mae.items():
            results.append(dict(scope=scope, method=method, labs=group.lab.nunique(),
                                splits=len(errors), median_pp=errors.median(),
                                p05_pp=errors.quantile(.05), p95_pp=errors.quantile(.95)))
    table = pd.DataFrame(results)
    table.to_csv(HERE / "calibration.csv", index=False, float_format="%.8g")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
