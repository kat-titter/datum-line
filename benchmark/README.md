# Datum Line normalization playground v0.1

[Try the playground](https://kat-titter.github.io/datum-line/benchmark/) · [Download data + Python scorer](https://kat-titter.github.io/datum-line/benchmark/datum-line-v0.1.zip) · [Five-year proposal](https://kat-titter.github.io/datum-line/benchmark/#proposal)

Can you remove plate differences while keeping the same drug recognizable in a new lab? Use only designated solvent wells to calibrate each plate. Keep the drug labels for evaluation.

This release is a public practice set. The proposed benchmark would add paired plates with documented faults, genuine biological changes, blinded repeats and independent sites. A team would have to decide when to pool, review or hold a batch. The current exercise has no verified failure labels, blind leaderboard or prospective validation.

## Run it

Unzip the starter files and run these commands in their directory with Python 3.10 or later. The scoring code needs only NumPy. We used NumPy 2.3.5.

```sh
python -m pip install numpy
python score.py --output my-scores.json
python sensitivity.py --output my-splits.json
```

The first script runs all four methods at three control budgets on observed and perturbed data. It prints the plate effect and number of correct matches. The second script reruns two methods on 1,000 alternate control splits. Compare with [scores.json](scores.json) and [sensitivity.json](sensitivity.json). Scoring runs locally.

**Try your own correction.** Add a name to `METHODS` and a branch to `fit(controls, method)` in [score.py](score.py). Return a function that applies the fitted transform to each well independently, preserving order and feature dimensions. Use only the supplied calibration controls. Do not estimate statistics over the array passed to the returned function or exploit row order, plate identifiers, well position or treatment labels. This open exercise depends on participants following those rules.

## Dataset

[profiles.csv](profiles.csv) contains 2,016 measured U2OS Cell Painting profiles, one row per well. Of these, 1,088 received dimethyl sulfoxide (DMSO) alone and 928 received one of eight reference drugs. The CSV preserves unequal sampling, missing values and native units. It does not contain the simulated shift. No partner data are included.

[plates.csv](plates.csv) pins 22 unnormalized JUMP profile files with source URLs and SHA-256 hashes. Each of 11 labs contributes two different batches, one compound plate per batch. We used the first and last eligible batch in the [E9 run order](https://github.com/kat-titter/datum-line/blob/main/results/e9-replay.json), choosing the lexicographically first eligible plate ID. Lab 2 uses the previously selected batches 7 and 11 from the talk. Their compound plates differ from the all-vehicle plates in the slide photographs. A plate and a batch cannot be separated statistically in this sample.

Eligible plates have 32 DMSO wells and four replicates of each drug, with two exceptions. Lab 1 has 128 DMSO wells and eight replicates per drug. Lab 9 has 128 DMSO wells and 16 replicates per available drug, with LY2109761 absent. The seven remaining drugs are common to all 22 plates. This panel differs from the retrospectively selected panel in the full deck analysis. The small exercise uses different features, endpoints and splits.

| Columns | Meaning |
| --- | --- |
| source, batch, plate, well | Original JUMP identifiers. Read plate IDs as strings. Together these identify one well. |
| pair | A or B within a lab, in E9 run order. Only B receives the optional simulated shift. |
| jcp, treatment | JUMP identifier and readable treatment name. Used to assign evaluation groups. |
| rank | One-based order within plate and treatment, sorted by SHA-256 of the UTF-8 string `v0.1/{source}/{plate}/{well}`. |
| role | Fixed assignment described below. |
| Remaining 24 columns | Eight shape, eight intensity and eight texture features with their original CellProfiler names. Values retain ten significant digits. Missing entries are empty. |

**Fixed split.** Each plate has 16 DMSO wells marked `fit` (ranks 1–16), 16 marked `check` (17–32) and 28 drug wells marked `test` (ranks 1–4 per shared drug). The 696 `extra` rows are available for exploration. The baseline excludes them and the incomplete feature `Cells_AreaShape_FormFactor` (116 gaps). Every method uses the same 23 complete features. For a four- or eight-well budget, use just the first four or eight fit wells. The 16 check wells remain fixed.

**Stress test.** The optional `perturb()` transformation multiplies the eight intensity columns of each B plate by four before calibration and evaluation. All other values stay fixed. This deliberate change tests scale sensitivity in feature space. It cannot reproduce real optical saturation, noise or segmentation errors. Per-plate Z and robust Z are invariant to this positive multiplier by construction.

## Scoring

1. Fit the plate transform on the allowed DMSO wells. Compare no plate correction, mean subtraction, Z-scoring with sample standard deviation and robust Z-scoring with median and 1.4826 times the median absolute deviation.
2. **Plate effect, lower is better.** For each feature, divide the population variance of the 22 plate means by total population variance across the 352 held-out DMSO wells. Average the 23 ratios. This is the unadjusted fraction of variation explained by plate identity. It includes lab and batch differences and finite-sample noise. Small values can also result from adding noise, so examine the drug score alongside this number.
3. **Drug matches, higher is better.** Hold out both plates from one lab. Put all features in common units using the transformed fit DMSO wells from the other ten labs, with population standard deviations. This step also applies to the uncorrected baseline. Average four replicates per plate and drug. For each drug, average the 20 reference plate profiles. Assign each held-out profile to its largest cosine similarity among the seven references. Count ties as misses. Repeat for each lab. There are 154 queries, with a 1/7 random baseline. A constant feature or a zero profile makes the relevant score undefined and raises an error.

Treated labels group replicates and build reference profiles, never the correction. An unseen lab still supplies its own calibration DMSO. The score measures recognition of known drugs. Shared well positions, protocol and other confounding can affect it. It cannot establish mechanism or prove a batch is safe to pool.

## Split sensitivity

With 16 controls in the fixed split, centering gave an 8.3% plate effect and 92/154 correct matches. Z-scoring gave 10.0% and 103/154. Across 1,000 reshuffles, the mean plate effects were 13.1% and 10.5%, respectively. Centering yielded the smaller effect in only 267 splits. Z-scoring matched more drug profiles in 999 splits at 16 wells and in 754 at four wells.

[sensitivity.py](sensitivity.py) uses NumPy seed 20261215, permutes each plate’s same 32 eligible DMSO wells and assigns the first 4, 8 or 16 to fit and the last 16 to check. The observed profiles, drug queries and lab assignments stay fixed. These are repeated splits of the same data. They measure sensitivity to well choice and do not provide independent replications or a significance test.

## Rebuild from source

The starter CSV needs no network. To re-extract it from [the pinned JUMP metadata](https://github.com/jump-cellpainting/datasets/tree/016e865fa0691244e0860943e41c7d6a88ed2580/metadata) and the original public plate profiles, install NumPy and PyArrow (tested with 18.1.0), then run `python build.py`. The script uses the local metadata if present, downloads missing files (about 400 MB), checks plate hashes and rewrites profiles.csv. The [selection code](build.py) lists all 24 features and eight compound identifiers. [SHA256SUMS](SHA256SUMS) covers the distributed files.

Data are from [JUMP Cell Painting, Chandrasekaran et al. (2023)](https://doi.org/10.1101/2023.03.23.534023), dataset cpg0016-jump in the [Cell Painting Gallery, Weisbart et al. (2024)](https://doi.org/10.1038/s41592-024-02399-z), available via [AWS Open Data under CC0](https://registry.opendata.aws/cellpainting-gallery/).
