# When counts match, do the controls still look the same?

The [JUMP metadata](https://github.com/jump-cellpainting/datasets/blob/main/metadata/README.md) distinguish the source (lab), batch, plate and well. In [E9](../../results/e9-replay.json), the column `run` gives the position in date order. Lab 2’s sixth recorded run is **Batch 7**. The deck uses the batch labels from JUMP.

| Lab 2 batch ID | Nuclei per field, mean ± SD | Plates | DMSO wells | Scored per split | Median flagged | 10th–90th percentile | Drug agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `20210726_Batch_7` | 164.45 ± 3.90 | 18 | 928 | 72 | 8.3% | 2.8–18.1% | 0.860 |
| `20210830_Batch_11` | 165.02 ± 6.09 | 5 | 512 | 20 | 60.0% | 45.0–75.5% | 0.628 |

We selected this pair after examining the data. Its contrast is unusually large. Across the 11 labs, **multivariate drift and cell-count change each identified the least consistent run in 5 of 11 labs** when allowed one review per lab. The data support investigating a discrepancy between these signals. They do not establish a better rule for deciding which runs to repeat.

## Plate counts

The [published script](../plate_cell_count.py) uses `2 × Nuclei_Number_Object_Number − 1` as an estimate of nuclei per image field. The [CSV](../../results/cell-count-1053600681.csv) retains its original column name, `cells_per_well`. This proxy derives from the average within-image nucleus index in a well profile. It cannot recover the total cells in an entire well.

Each batch includes one plate with 384 vehicle wells. Each other plate has 32. We average wells within plates and give every plate the same weight. Whiskers show one sample standard deviation across plate means. The count comparison uses all 928 and 512 available wells. The detection model separately scores four wells per plate per split.

Batch 11 minus Batch 7 was **+0.566 nuclei per field (+0.344% relative to Batch 7)**. A two-sided Welch test on the 18 and five plate means gave *t* = 0.197, 4.95 degrees of freedom, *p* = 0.852, and a 95% confidence interval for the difference of −6.85 to +7.98 nuclei per field. This exploratory comparison assumes independent plates within the two selected batches. Shared preparation can weaken that assumption. We cannot infer equivalence or the variation between independently repeated batches.

## Matched control images

Appendix [A1](https://kat-titter.github.io/datum-line/#A1), [A8](https://kat-titter.github.io/datum-line/#A8) and [A9](https://kat-titter.github.io/datum-line/#A9) show full fields from the [JUMP Cell Painting dataset](https://github.com/jump-cellpainting/datasets), hosted by the [Cell Painting Gallery](https://registry.opendata.aws/cellpainting-gallery/) under CC0. We matched the unique all-DMSO plate in each batch, well C04 and site 1. The [JUMP metadata](https://github.com/jump-cellpainting/datasets/tree/016e865fa0691244e0860943e41c7d6a88ed2580/metadata) assign both wells to vehicle control `JCP2022_033924`.

| Batch | Date | Plate manifest | Raw nuclei | Raw cell body | Display |
| --- | --- | --- | --- | --- | --- |
| 7 | 2021-07-26 | [1086293386](https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2/workspace/load_data_csv/20210726_Batch_7/1086293386/load_data.csv) | [DNA](https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2/images/20210726_Batch_7/images/1086293386/1086293386_C04_T0001F001L01A01Z01C01.tif) | [AGP](https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2/images/20210726_Batch_7/images/1086293386/1086293386_C04_T0001F001L01A04Z01C04.tif) | [Composite](../../figures/assets/lab2/batch-7.jpg) |
| 11 | 2021-08-30 | [1086290477](https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2/workspace/load_data_csv/20210830_Batch_11/1086290477/load_data.csv) | [DNA](https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2/images/20210830_Batch_11/images/1086290477/1086290477_C04_T0001F001L01A01Z01C01.tif) | [AGP](https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_2/images/20210830_Batch_11/images/1086290477/1086290477_C04_T0001F001L01A04Z01C04.tif) | [Composite](../../figures/assets/lab2/batch-11.jpg) |

The examples show the same physical area, 996 × 996 pixels at 0.65 µm per pixel. Both use the same intensity mapping for each channel. The upper bound is the larger of the two 99.8th percentiles for each channel. A shared inverse hyperbolic sine transform keeps the dimmer field visible. The [source record](../../figures/assets/lab2/fields.json) includes bounds, channel colors, raw URLs and SHA-256 checksums. The gallery on slide 7 centers every field at 626.8 µm wide. Other labs use individual display settings, so only the Lab 2 pair shares the intensity scale.

These fields illustrate the comparison. The batch counts summarize all available DMSO wells and the flags use separate subsamples. A field cannot tell us whether a fluorescence change came from cell state, staining or microscope settings.

To regenerate the figures from the repository root, install Node.js 18 or later, curl and ImageMagick. Use the same pinned JUMP metadata as the analysis, with `plate.csv.gz`, `well.csv.gz`, `microscope_config.csv` and `COMMIT` in `metadata/`. Then run [the renderer](../../figures/lab2_fields.mjs) with `node figures/lab2_fields.mjs`. The web and PDF builds use the checked-in composites.

## Raw intensity

**How much brighter was Batch 11?** We measured every pixel in each 16-bit source field, including background, before applying the display transform. The two C04 images on A8 and A9 show one field per batch. At a second DMSO position, A02, we checked site 1 on every plate in both batches. Each plate contributes one field to that comparison.

| Well and channel | Batch 7 mean | Batch 11 mean | Ratio of means |
| --- | ---: | ---: | ---: |
| C04, DNA | 75.7 | 670.2 | 8.9× |
| C04, AGP (cell body) | 636.8 | 5,790.1 | 9.1× |
| A02, DNA | 67.2 | 779.5 | 11.6× |
| A02, AGP (cell body) | 736.7 | 7,768.1 | 10.5× |

In both channels at A02, all five Batch 11 fields had higher mean pixel values than all 18 Batch 7 fields. This check samples one well position per plate. It cannot separate the effects of acquisition settings, staining, background and cell state. The model on slide 6 scores multivariate profiles. This comparison does not establish which features caused the flags.

[Measurements, checksums and TIFF links](lab2_intensity.csv) · [Reproduction script](brightness.py)

Run `python analysis/control-drift/brightness.py` from the repository root with NumPy, Pillow, curl and the pinned JUMP metadata. The script checks DMSO identity, downloads the plate manifests and 50 TIFFs, and verifies the four C04 files against the image manifest.

## Counts and texture

Did labs with similar counts cluster on the control map? We compared the 55 pairwise distances between lab centers on the [two-dimensional map](../../results/e2-embedding.csv) with absolute gaps in each lab’s median batch count. We excluded the deliberately oversampled example plate. A two-sided test shuffling lab labels 99,999 times gave Spearman ρ = 0.011 and *p* = 0.934. The map offers little evidence of clustering by count. This analysis uses lab summaries, so it cannot determine the density of a particular displayed field.

[Feature decomposition](../../results/e6-what-moved-source_2-first-flag.json) attributed **89.3%** of Batch 11’s squared displacement from the June 7 baseline to texture. [E6](../e6_what_moved.py) sums squared changes over correlated features. The result depends on how many texture features were measured. It describes the full profile shift, separate from the two-component classifier. Imaging and staining conditions could contribute.

## Agreement across labs

[Slide 08](https://kat-titter.github.io/datum-line/#08) compares drug responses before and after a transformation fitted to DMSO controls. The baseline subtracts each plate’s DMSO mean. We compared a lab’s drug profile with the average of other labs’ profiles for that drug by cosine similarity. We paired scores by lab, batch and compound, then averaged over the available drugs in each batch. The seven selected drugs had shown prior agreement. Lab 9 had six. Four batches failed positive controls and were excluded.

| Comparison | Mean before | Mean after | Batches improved | Labs with higher means |
| --- | ---: | ---: | ---: | ---: |
| Plate centering to alignment | 0.746 | 0.782 | 121/125 | 11/11 |
| Local scaling to alignment | 0.761 | 0.782 | 107/125 | 10/11 |

Each batch counts equally in the overall mean. The gain versus plate centering was **+0.036**, with lab means rising by +0.009 to +0.068. The gain versus local scaling was +0.022 before rounding the displayed means. Lab 10 did better with local scaling. Including all eight reference drugs preserved the 11/11 and 10/11 results, with 121 and 90 batches improving, respectively.

**How certain is the increase?** Two-sided sign tests on the 11 paired lab means give nominal *p* = 0.00098 and *p* = 0.0117, respectively. These tests assume independent lab signs. The labs share overlapping reference sets, and the drug panel was selected retrospectively. The 125 batches also share labs. Treat the direction and size of the gains as exploratory. A stronger test would freeze the reference and evaluate independent new labs on a prespecified panel. Improved agreement alone cannot establish that pooling removes confounding or reveals a previously undetectable drug effect.

[Paired records](../../results/e12-points.csv) · [Alignment method](../e12_field_normalization.py) · [Reproduce the comparisons](comparisons.py)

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
python comparisons.py
```

Run `check.py` before `pairs.py`. The other two analyses read the source files directly. The scripts regenerate the five small CSV tables here.
