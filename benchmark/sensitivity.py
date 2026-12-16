"""Check split sensitivity. Randomize only the 32 eligible DMSO wells, keeping drug queries fixed."""
import argparse
import json
from pathlib import Path
import numpy as np
from score import dataset, score, HERE

def compare(n=1000):
    data, plates, _ = dataset(HERE / "profiles.csv")
    rng = np.random.default_rng(20261215)
    comparisons = {k: [] for k in (4, 8, 16)}
    sample = data.copy()
    for _ in range(n):
        order = rng.random((22, 32)).argsort(axis=1)
        sample[:, :32] = np.take_along_axis(data[:, :32], order[:, :, None], axis=1)
        for budget in comparisons:
            c = score(sample, plates, budget, "center")
            z = score(sample, plates, budget, "zscore")
            comparisons[budget].append([c["matches"], z["matches"], c["plate_share"], z["plate_share"]])
    results = {}
    for k, scores in comparisons.items():
        c, z, pc, pz = np.asarray(scores).T
        results[k] = dict(splits=n, center_matches=float(c.mean()), z_matches=float(z.mean()),
                          z_wins=int((z > c).sum()), ties=int((z == c).sum()), center_wins=int((z < c).sum()),
                          center_share=round(float(pc.mean()), 7), z_share=round(float(pz.mean()), 7),
                          center_lower_share=int((pc < pz).sum()))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    text = json.dumps(compare(), indent=2)
    print(text)
    if args.output:
        args.output.write_text(text + "\n")
