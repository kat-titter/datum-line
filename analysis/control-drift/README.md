# When cell counts match, do the controls still look the same?

In lab 2, two runs had almost identical estimated cell counts. A model trained on that lab’s first run flagged **8.3%** of solvent-only wells in run 6 and **60.0%** in run 11. The positive-control drugs also looked less like their baseline responses in run 11.

| Lab 2 | Estimated cells per well | Plates | Scored wells per split | Median flagged | 10th–90th percentile | Drug agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Run 6, July 26, 2021 | 164.5 | 18 | 72 | 8.3% | 2.8–18.1% | 0.860 |
| Run 11, August 30, 2021 | 165.0 | 5 | 20 | 60.0% | 45.0–75.5% | 0.628 |

We selected this pair after examining the data. Its contrast is unusually large. Across the 11 labs, **multivariate drift and cell-count change each identified the least consistent run in 5 of 11 labs** when allowed one review per lab. The data support investigating a discrepancy between these signals. They do not establish a better rule for deciding which runs to repeat.

## What the model flags

[Sourced from JUMP Cell Painting](https://github.com/jump-cellpainting/datasets), the wells contain dimethyl sulfoxide (DMSO), the solvent used to deliver compounds. A flag means that a vehicle well’s morphology falls outside the model’s baseline range. A high flag rate can indicate a change in the cells, imaging or analysis. These scores cannot establish a drug effect, assay sensitivity or the frequency of false drug hits.

[check.py](check.py) uses two principal components from [E2](../../results/e2-embedding.csv). [controls.py](controls.py) joins plates to [E9](../../results/e9-replay.json), excluding the oversampled example plate and one plate absent from E9. That leaves 1,870 plates with eight sampled DMSO wells each. Of these, 224 plates belong to the labs’ first runs and 1,646 to 118 follow-up runs. E9 orders runs by date where possible and by batch number in three labs without dates.

1. Randomly split each plate’s eight wells into two sets of four. Subtract the first set’s mean from each well in the second set.
2. Within each lab, divide the first run’s plates into disjoint training and calibration sets. Fit a standard scaler and one-class support vector machine on the training residuals. The model uses a radial basis kernel, `gamma="scale"` and `nu=0.05`.
3. Flag a follow-up well if its **negative decision score** exceeds the 95th percentile on calibration plates. We use NumPy’s `higher` quantile rule. This targets a 5% baseline tail. Small calibration samples and later changes in the cells can shift the observed fraction.
4. Repeat with seeds 0–99. [by_batch.csv](by_batch.csv) reports the distribution of flag rates across splits. The percentiles describe variation with the split. The same wells appear repeatedly, so these are **not confidence intervals**.

The tested wells do not train the classifier or center their own plates. The earlier global projection can still reflect those wells and later runs. The [E2 projection summary](../../results/e2-plate-position-1053600681.json) reports that the two components explain 44.5% of variance. Treat this as a retrospective check.

[summary.csv](summary.csv) pools wells within each split before taking quantiles. E9 marks a batch as outside when most of its plates lie closer to another lab’s center than to their own first run. The median flag rate was 16.4% for outside batches and 13.2% for the rest. Only three labs contributed outside batches, and the direction reversed in lab 11.

## What happens to the drug responses?

[E10](../../results/e10-certificate-predicts-answer.json) subtracts each plate’s vehicle profile from its drug profiles and averages the differences across plates. Agreement is the mean cosine similarity of those drug responses to the same lab’s first run, across available positive controls from a panel of seven. Higher values indicate more similar response directions. E10 selected the panel by observed cross-lab agreement. Shared vehicle data and the retrospective selection limit the independence of this check.

- [pairs.py](pairs.py) compares follow-up runs in the same lab. Among 226 pairs with a larger-to-smaller cell-count ratio of at most 1.05, the higher flag rate accompanied lower agreement in 140 pairs (61.9%). Ties are excluded. Runs recur in multiple pairs, and lab 5 contributes 129 pairs. [pairs.csv](pairs.csv) also gives each contributing lab equal weight and varies the count tolerance.
- [triage.py](triage.py) asks a separate question. With one review per lab, does the run with the largest E9 drift from baseline also have the lowest E10 agreement? The comparator takes the largest absolute log ratio of estimated cell counts to baseline. The comparison uses the original E9 multivariate drift score, independently of the two-component classifier. Both rules found 5 of 11. Excluding four runs with failed positive controls changed this to 6 versus 5. This exclusion uses the measured outcomes, so it is a sensitivity analysis only.

[triage.csv](triage.csv) also compares the difference and ratio of drift to the nearest other lab’s distance. Rank 1 and severity percentile 100 identify the least consistent run. The agreement gap measures how far a selected run’s agreement exceeds the minimum. A less consistent response may represent real biology.

## Does a shared cutoff improve calibration?

[calibration.py](calibration.py) uses a separate **Mahalanobis distance** score. In every arm, four DMSO wells per plate estimate the plate center and the current run’s pooled within-plate covariance. The remaining four are scored. Squared distances are divided by 1.25 to account for subtracting a four-well mean under independence. Only the source of the cutoff changes.

| Cutoff source | Median absolute calibration error across splits, percentage points |
| --- | ---: |
| Own first run | 3.28 |
| Other labs’ first runs, matched to the same number of plates | 3.33 |
| Other labs’ first runs, all available plates | 1.25 |
| All earlier runs in the same lab | 1.24 |
| Local F-distribution approximation | 1.15 |

For each lab and split, compute the absolute difference between the observed follow-up flag rate and 5%. For the matched comparison, sample plates without replacement 100 times per lab and split and average the absolute errors. Weight labs equally, then take the median across 100 splits. The F approximation assumes independent Gaussian wells with common covariance within a run. [calibration.csv](calibration.csv) includes split percentiles and a sensitivity analysis omitting lab 5 from the error average.

**The apparent advantage of pooling disappeared at equal plate counts.** A large external reference may help a lab with little history set its first threshold. The observed advantage is consistent with access to more calibration samples. A stronger test would fit the projection on training data only and measure both vehicle flag rates and recovery of blinded drug effects on new plate layouts.

## Reproduce

From the repository root, use Python 3.12 and the [tested dependencies](requirements.txt) in a fresh environment. The three source files are already in [results](../../results/). The [analysis guide](../README.md) describes their provenance.

```sh
cd analysis/control-drift
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS
python check.py
python pairs.py
python triage.py
python calibration.py
```

Run `check.py` before `pairs.py`. The other two analyses read the source files directly. The scripts regenerate the five small CSV tables here.
