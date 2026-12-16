"""Score vehicle controls against the same laboratory's first run."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

from controls import HERE, SEEDS, load_plates, outcomes, split_wells


def score_split(plates, data, seed):
    rng = np.random.default_rng(seed)
    _, residual = split_wells(data, rng)
    run = plates.run.to_numpy()
    for lab, idx in plates.groupby("lab").indices.items():
        # No plate contributes to both the model fit and the calibration set.
        first = idx[run[idx] == 1]
        fit, cal = np.array_split(rng.permutation(first), 2)
        test = idx[run[idx] > 1]
        if not len(fit) or not len(cal):
            raise ValueError(f"{lab} needs at least two baseline plates")
        base = residual[fit].reshape(-1, 2)
        scale = StandardScaler().fit(base)
        model = OneClassSVM(kernel="rbf", gamma="scale", nu=0.05).fit(scale.transform(base))

        def anomaly(rows):
            values = scale.transform(residual[rows].reshape(-1, 2))
            return -model.decision_function(values).reshape(len(rows), 4)

        cutoff = np.quantile(anomaly(cal), .95, method="higher")
        flags = anomaly(test) > cutoff
        for k in np.unique(run[test]):
            pick = run[test] == k
            info = plates.iloc[test[pick][0]]
            yield dict(seed=seed, lab=int(lab.removeprefix("source_")), run=k,
                       batch=info.batch, drift=info.drift, count=info["count"],
                       outside=info.outside, test_plates=pick.sum(),
                       test_wells=flags[pick].size, flags=flags[pick].sum(),
                       rate=flags[pick].mean())


def summarize(scores):
    """Pool wells within a split before summarizing the distribution across splits."""
    groups = [("all", scores), *scores.groupby("lab")]
    for lab, rows in groups:
        totals = rows.groupby(["seed", "outside"])[["test_wells", "flags"]].sum()
        for outside, group in totals.groupby("outside"):
            rates = group["flags"] / group.test_wells
            yield dict(lab=lab, outside=outside, wells=group.test_wells.iloc[0],
                       median=rates.median(), p10=rates.quantile(.1), p90=rates.quantile(.9))


def main():
    plates, data = load_plates()
    scores = pd.DataFrame(row for seed in SEEDS for row in score_split(plates, data, seed))
    if len(scores) != 118 * len(SEEDS):
        raise ValueError("Expected 118 follow-up runs in each split")
    scores = scores.sort_values(["lab", "run", "seed"])
    # Join the drug outcome only after the vehicle-only scores are complete.
    drug = pd.DataFrame(
        dict(lab=int(lab.removeprefix("source_")), run=row["run"], batch=row["batch"],
             agreement=row["agree_own_baseline"])
        for lab, rows in outcomes().items() for row in rows if row["run"] > 1
    )
    scores = scores.merge(drug, on=["lab", "run", "batch"], how="left", validate="many_to_one")
    if scores.agreement.isna().any():
        raise ValueError("Missing E10 follow-up outcome")
    keys = ["lab", "run", "batch", "test_plates", "test_wells", "outside", "count", "drift", "agreement"]
    batches = (scores.groupby(keys).rate.quantile([.1, .5, .9]).unstack()
               .rename(columns={.1: "p10", .5: "median", .9: "p90"}).reset_index())
    summary = pd.DataFrame(summarize(scores))
    batches.to_csv(HERE / "by_batch.csv", index=False)
    summary.to_csv(HERE / "summary.csv", index=False)
    print(batches[(batches.lab == 2) & batches.run.isin([6, 11])].to_string(index=False))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
