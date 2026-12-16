"""Compare four rules for selecting a single follow-up run per lab for review."""
import math
from statistics import mean, median

import pandas as pd

from controls import HERE, outcomes, replay

RULES = ("drift", "count", "excess", "ratio")


def candidates(site, answers, exclude_failures):
    first, *later = sorted(site["batches"], key=lambda row: row["run"])
    if first["run"] != 1 or not first["is_baseline"]:
        raise ValueError("E9 run order has changed")
    lookup = {row["batch"]: row for row in answers}
    for b in later:
        a = lookup[b["batch"]]
        if a["run"] != b["run"] or a["drift"] != b["from_baseline"]:
            raise ValueError("E9 and E10 runs do not match")
        if exclude_failures and a["positive_controls_failed"]:
            continue
        yield dict(drift=b["from_baseline"],
                   count=abs(math.log(b["cells_per_well"] / first["cells_per_well"])),
                   excess=round(b["from_baseline"] - b["to_nearest_other"], 2),
                   ratio=b["from_baseline"] / b["to_nearest_other"],
                   agreement=a["agree_own_baseline"])


def select(rows, rule):
    """Average predictor ties and use midranks for outcome ties."""
    n = len(rows)
    if n < 2:
        raise ValueError("Need at least two eligible runs for ranking")
    values = [r["agreement"] for r in rows]
    worst = min(values)
    peak = max(r[rule] for r in rows)
    picks = [r["agreement"] for r in rows if r[rule] == peak]
    ranks = [1 + sum(v < a for v in values) + (values.count(a) - 1) / 2 for a in picks]
    rank = mean(ranks)
    return dict(hit=mean(v == worst for v in picks), rank=rank, severity=100*(n-rank)/(n-1),
                chance=values.count(worst)/n, gap=mean(picks) - worst)


def main():
    sites, answers = replay(), outcomes()
    rows = []
    for exclude in (False, True):
        runs = [list(candidates(site, answers[lab], exclude)) for lab, site in sites.items()]
        for rule in RULES:
            picks = [select(group, rule) for group in runs]
            rows.append(dict(exclude_failed=exclude, rule=rule, eligible_runs=sum(map(len, runs)),
                             labs=len(picks), hits=sum(p["hit"] for p in picks),
                             expected_random_hits=sum(p["chance"] for p in picks),
                             median_rank=median(p["rank"] for p in picks),
                             mean_severity_percentile=mean(p["severity"] for p in picks),
                             mean_agreement_gap=mean(p["gap"] for p in picks)))
    table = pd.DataFrame(rows)
    table.to_csv(HERE / "triage.csv", index=False, float_format="%.8g")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
