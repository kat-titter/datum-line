"""Compare within-lab run pairs with similar estimated cell counts."""
from itertools import combinations

import pandas as pd

from controls import HERE


def compare(batches):
    for lab, group in batches.groupby("lab"):
        for a, b in combinations(group.itertuples(index=False), 2):
            if b.median == a.median or b.agreement == a.agreement:
                continue
            yield dict(lab=lab, ratio=max(a.count, b.count) / min(a.count, b.count),
                       concordant=(b.median - a.median) * (b.agreement - a.agreement) < 0)


def main():
    # Round near-identical rates so floating-point noise cannot break a tie.
    batches = pd.read_csv(HERE / "by_batch.csv").round(10)
    pairs = pd.DataFrame(compare(batches))
    rows = []
    for limit in [1.01, 1.02, 1.05, 1.10, float("inf")]:
        p = pairs[pairs.ratio <= limit]
        by_lab = p.groupby("lab").concordant
        rows.append(dict(max_count_ratio=limit if limit < float("inf") else "all",
                         labs=p.lab.nunique(), pairs=len(p), concordant=p.concordant.sum(),
                         pooled_fraction=p.concordant.mean(), mean_lab_fraction=by_lab.mean().mean(),
                         largest_lab=by_lab.size().idxmax(), largest_lab_pairs=by_lab.size().max()))
    table = pd.DataFrame(rows)
    table.to_csv(HERE / "pairs.csv", index=False, float_format="%.8g")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
