# Datum Line analysis

The public JUMP Cell Painting study lets us ask three related questions. Do solvent-only wells look different across labs? Does a shift within a lab accompany a change in drug response? Would reviewing those shifts improve a decision about which batches to combine?

The first two questions have retrospective evidence. The third requires an independent test of the [proposed pilot](../docs/roadmap.html). All analyses use public data. A lab is a JUMP data-generating center. DMSO is dimethyl sulfoxide, the solvent in these negative-control wells.

## Reproduce the control drift analysis

Start with the [control drift guide](control-drift/README.md). Its Python 3.12 scripts use three files already in this repository and require no microscopy download. The [input checksums](control-drift/SHA256SUMS) pin the public measurements.

| Input | What it supplies |
| --- | --- |
| [E2](../results/e2-embedding.csv) | Two principal components summarizing the morphology of individual DMSO wells |
| [E9](../results/e9-replay.json) | Plate-to-run assignments, estimated cell counts and drift from the first run |
| [E10](../results/e10-certificate-predicts-answer.json) | Agreement of known drug responses with the same lab’s first run |

Use a separate environment from the original analyses. From the repository root, run

```sh
python3.12 -m venv .venv-control
. .venv-control/bin/activate
cd analysis/control-drift
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS
python check.py
python pairs.py
python triage.py
python calibration.py
python comparisons.py
```

On macOS, `shasum -a 256 -c SHA256SUMS` also checks the inputs. Run `check.py` before `pairs.py`.

| Analysis | Result and interpretation |
| --- | --- |
| [Vehicle flags](control-drift/check.py) · [by batch](control-drift/by_batch.csv) · [summary](control-drift/summary.csv) | Appendix A9 uses a one-class support vector machine (SVM) fitted to a lab’s first run. In lab 2 it flagged 8.3% of scored DMSO wells in Batch 7 and 60.0% in Batch 11. Counts were nearly equal. This pair was selected after inspection. |
| [Pairs](control-drift/pairs.py) · [table](control-drift/pairs.csv) | Within labs, the higher flag rate accompanied lower drug agreement in 140 of 226 pairs whose counts differed by at most 5% of the smaller count. Runs recur in multiple pairs, and one lab supplies 129 pairs. |
| [Review priority](control-drift/triage.py) · [table](control-drift/triage.csv) | One review per lab across 118 follow-ups. The largest E9 drift and largest absolute log change in cell count each picked the least consistent drug responses in 5 of 11 labs. This test uses full profiles, separately from the SVM. |
| [Threshold calibration](control-drift/calibration.py) · [table](control-drift/calibration.csv) | Appendix A7 uses a batch-adjusted Mahalanobis distance. A large external reference reduced error against a 5% target vehicle flag rate. Matching the local plate count removed that advantage. |

The SVM and calibration tests share an existing projection fitted across the wider dataset. Their 100 splits measure sensitivity to the sampled wells. They do not supply 100 independent runs. In the calibration test, every method scores the same 6,584 follow-up wells per split. Median absolute error was 3.28 percentage points for the lab’s first run, 3.33 for a plate-matched external sample and 1.25 for the full external reference. Previous local runs gave 1.24 and a local statistical model gave 1.15.

A threshold that flags the intended fraction of vehicle wells can still miss a loss of drug response. Freeze the preprocessing and thresholds before testing future deliveries. Verify the decision with blinded reference responses, independent repeats and an audit of unflagged runs at the same review budget. The [white paper](../docs/whitepaper.html) explains the evidence behind this design.

## Reproduce the original analyses

Start from the repository root in a fresh shell. The original pipeline targets Python 3.9. Its first download was estimated at about three hours and 20 GB of disk. The data come from the Cell Painting Gallery’s public `cpg0016-jump` collection under CC0. The metadata revision is recorded in [metadata/COMMIT](../metadata/COMMIT).

```sh
python3.9 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
git clone https://github.com/jump-cellpainting/datasets jump
git -C jump checkout 016e865
cp jump/metadata/*.csv* metadata/
PATH=.venv/bin:$PATH sh analysis/run_all.sh
```

[run_all.sh](run_all.sh) runs the original tests, downloads and analyses. Downloads cache one file per plate and can resume after interruption. A single script can also run once its inputs are ready.

```sh
PYTHONPATH=analysis .venv/bin/python analysis/e9_replay.py
```

The original outputs are in [results/](../results/), with an experiment-by-experiment [summary](../results/SUMMARY.md). The new control drift tables live separately in [control-drift/](control-drift/). Regenerate those tables before rebuilding the presentation if the underlying data change.

```sh
PYTHONPATH=figures python figures/build_evidence.py
python figures/build_docs.py
python figures/build_deck_pdf.py index.html /tmp/datum-line-print.html
```

The last command writes the print layout. Use Chromium to print that HTML to PDF with backgrounds on and browser headers and footers off. The first ten pages are the talk, followed by the appendix index and nine supporting views. The [matching Lab 2 fields](control-drift/README.md#matched-control-images) are embedded in the deck. The earlier market scenario remains on archive board A22.

## What each script does

| script | question | writes |
|---|---|---|
| `e1_pull_wells.py` | fetch the DMSO wells of every compound plate | `cache/wells/` |
| `e8_pull_wells.py` | fetch DMSO and positive-control wells of every compound plate | `cache/poscon/` |
| `field.py` | shared loading and geometry; the judged lab never sets its own scale. The positive-control wells fill one array, kept after the first load | `cache/poscon-matrix/` |
| `e1_lab_classifier.py` | can a classifier name the lab from DMSO wells, on plates it never saw? | `e1.json`, `e1-predictions.csv` |
| `e1_vote.py` | how does that classifier vote on one plate? | `e1-vote-PLATE.json` |
| `e1_redteam.py` | does e1 survive held-out batches, one microscope model, one feature family, plate centring? | `e1-redteam.json` |
| `e2_plate_position.py` | where does one plate sit relative to every lab? | `e2-plate-position-PLATE.json`, `e2-embedding.csv` |
| `e1b_drift.py` | how far apart are two plates of one lab, by time between them? | `e1b-drift-LAB.json` |
| `plate_cell_count.py` | is a plate's cell count normal for its lab? | `cell-count-PLATE.json` |
| `e9_replay.py` | what would each batch of each lab have been told, judged with only its own past? | `e9-replay.json`, `e9-replay-redteam.json` |
| `e6_what_moved.py` | which features moved, by channel and measurement? | `e6-what-moved-LAB.json` |
| `e10_certificate_predicts_answer.py` | does the certificate's drift predict how far a drug's answer has moved? | `e10-certificate-predicts-answer.json` |
| `e11_known_answer.py` | did the positive controls come out, batch by batch, and if not, where did the effect go? | `e11-known-answer.json` |
| `e12_field_normalization.py` | moved onto the field's DMSO wells, do a lab's drug answers agree better with other labs'? | `e12-field-normalization*.json`, `e12-points*.csv` |
| `e13_baseline_density.py` | does a baseline tighten with more plates, and the field's reference with more labs? | `e13-baseline-density.json` |
| `e14_leaderboard.py` | every batch ranked on its DMSO wells alone: typical, tight, steady, cell count | `e14-leaderboard.json` |
| `e15_pull_images.py` | one DMSO well of every plate, every channel, as 8-bit PNG | `cache/images/` |
| `e15_image_model.py` | can a frozen vision model place a raw control image: name the lab, agree with the map, see the drift? | `e15-image-model.json`, `e15-embeddings-*.parquet` |
| `e8_same_drug_different_answer.py`, `e8_redteam.py` | do labs agree on what a fixed compound does? | `e8-*.json` |
| `e16_same_perturbation.py` | does a reference perturbation (RSL3, erastin) look the same in every lab that runs it? | `e16-same-perturbation.json`, `figures/assets/e16-*.png`, `cache/e16/` |
| `e17_same_labs_every_input.py` | which input names the lab best, profile or image, on the same labs, plates and wells, so every row has the same chance? | `e17-same-labs-every-input.json` |
| `e18_median_cell.py` | does one strong positive control (AMG900) change cells the same way in every lab, against each lab's own DMSO? median cell per lab, nuclei and cell body | `e18-median-cell.json`, `figures/assets/median-cell/*.png`, `cache/e18/` |
| `e19_rank_order.py` | do labs rank the same drugs in the same order by nuclear area, and does a shared frame change that? seven positive controls, every plate, each lab's own released profile; lab against lab, a lab against itself, shuffled labels; one list with each drug from a different lab, as raw pixels, ratio to own DMSO and a shared-frame rescale; the slide's wells, images against profile | `e19-rank-order.json` |
| `e20_alignment_by_labs.py` | after a move learned on DMSO wells only, can the lab still be named? and does the gain on positive controls grow with the number of labs in the reference, 1 to 10? controls: wrong controls, labs dissolved, shuffled labels | `e20-alignment-by-labs.json`, `e20-points.csv`, `cache/e20/` |
| `e21_auc_lift.py` | does the field's frame lift a model's score on a lab it never saw? name the compound from one well, and same or different compound for two wells; whole labs held out; delta AUC with a bootstrap over labs; 1 to 10 training labs; again without the strongest control | `e21-auc-lift.json`, `e21-points.csv`, `cache/e21/` |
| `e22_variance_by_factor.py` | how much of a well's place comes from its lab, batch, plate, drug and well position, as measured and in the field's frame, each beside its shuffled share? nested lab > batch > plate > well on DMSO wells, position inside plates, drug among the eight controls; the e15 image embeddings as measured; dose and field of view recorded as not testable from the cache | `e22-variance-by-factor.json`, `e22-points.csv`, `e22-variance-by-factor.svg` |
| `e23_same_count_different_cells.py` | two batches of one lab with the same nuclei count: is the count the same at the plate level (Welch interval, exact permutation), and which feature families moved, each beside its shuffled size and the shift between two neighbouring batches? | `e23-same-count-different-cells.json`, `e23-feature-shifts.csv` |
| `lift_figures.py` | the two figures of e20 and e21, drawn from their results files | `e20-alignment-by-labs.svg`, `e21-auc-lift.svg` |
| `summarise_results.py` | one table of every headline number | `SUMMARY.md` |
| `tests/test_field.py` | batch order, the loaders (whole table, positive controls, one lab read by plate), scaling, the replay and the failure rule, on synthetic data | |
| `tests/test_same_count.py` | e23 on toy plates: every labeling listed once, a planted family moves and the rest does not, shuffled labels move about 1 in 20, the count interval holds zero only when nothing moved | |
| `tests/test_variance_by_factor.py` | e22's shares on a toy field with a planted lab, row and drug; shuffles that keep counts; well positions on both plate formats; the figure draws and parses | |
| `tests/test_alignment.py` | e12's frame for single wells, e20 and e21 on a small synthetic field; scores on cases with a known answer; both figures draw and parse | |
| `e5`, `e7`, `pull_game_tiles.py` | written, not yet run on the full data | |

The [figure builders](../figures/) assemble the presentation, documents and print layout. The [briefing modules](../figures/briefing/) update the evidence and decision pages. The [grant records](../figures/patents.py) supply the four issued U.S. patents on the [patents page](../docs/patents.html). The speaker script and Q&A are private. The original one-off builders for slide 04 and boards A2, A3, A6 and A10 are retained in `figures/history/`.

## What did not reproduce

Earlier versions of the deck carried numbers whose code and results were never on disk.
On 28 and 29 September 2026 the analysis was rebuilt to the written specification and run
on the complete data. Three claims changed.

| earlier claim | what the data says |
|---|---|
| 96.2% balanced accuracy on 12,046 wells, 7 labs | 99.9% on 93,228 wells, 11 labs. The earlier well set is unknown. |
| All 384 wells of plate 1053600681 classify as another lab | All 384 are named as its own lab. The plate is typical of lab 2. |
| Drift between runs rises to about three times the same-day distance, then plateaus | It keeps rising in lab 2: about five times at 6 to 13 weeks and seven times beyond. No plateau. |

What replaced the plate story is the replay in `e9-replay.json`: lab 2's last three batches,
from 30 August 2021, sit further from the lab's own June baseline than from another lab,
while their cell counts are inside the lab's own range.

## Red team

Each test changes one thing. Numbers are in `e1-redteam.json`, `e9-replay-redteam.json`,
`e10-certificate-predicts-answer.json`, `e8-redteam.json` and `e12-field-normalization*.json`.

| claim | objection | test | outcome |
|---|---|---|---|
| labs are recognisable | the model memorised the labels | training labels shuffled | falls to chance |
| | plates from one run leak across the split | whole batches held out | holds |
| | it recognises the microscope model | labs on one model only | holds |
| | one kind of feature carries it | one feature family at a time | every family names the lab |
| | a trivial feature carries it | best single features alone | image area in pixels names about half the wells: part of the signature is camera format |
| | plate normalisation would remove it | each plate centred on its own controls | falls to about a quarter, above chance |
| lab 2 moved | the baseline was chosen to make it so | first two, or first three, batches as baseline | holds; with three, which takes in the June batch whose cell count fell, three more batches flag |
| | a few extreme features carry it | no clipping; cell-level only; image-level only | holds |
| | all-vehicle plates were handled differently | all-vehicle plates removed | holds |
| | it depends on which lab happens to be nearest | the nearest labs removed from the field | holds |
| | the flag fires all the time | every lab replayed | 6 of 129 batches, in 3 of 11 labs |
| drift accompanies lower drug agreement | drift and effect share the same control wells | drift from one half of the DMSO wells, effect against the other | holds |
| | one lab carries it | each lab with a flagged batch removed, then all of them | holds |
| | batches whose positive controls failed carry it | those batches removed | holds |
| alignment improves cross-lab agreement | normalising to a batch's own controls would do as well | each feature standardised on the batch's own DMSO wells | the frame is higher in 107 of 125 batches; the gain over own controls is 0.02 |
| | the move makes every compound look alike | margin: agreement with the right compound minus the wrong ones | rises in every batch |
| | the lab shaped the frame it is moved into | the frame is built without the judged lab | holds |
| | it depends on the number of components or the shrinkage | 100, 200, 400 components; shrinkage 0.05, 0.2, 0.5 | see `SUMMARY.md` |
| same drug, different answer | a plate is compared with a field that includes its own lab | field is every other lab | holds |
| | the link is between labs, not inside them | lab means removed, plates shuffled inside labs | holds inside labs; between eleven labs, same sign, not established |

## How to read the results, and their limits

- **The classifier recognises a lab, not only its cells.** Every feature family names the lab
  on its own, including image-quality features that describe acquisition, not biology. The
  signature is the whole pipeline: instrument, staining, handling and cells together.
- **It is not the microscope model alone.** Labs on the same model are separated as well as
  all eleven.
- **The replay is retrospective.** E9 uses the lab’s first recorded batch as a baseline and the wider published dataset as the external reference. Three labs lack dates, so their order follows batch numbers.
- **The flagged batches are small.** Lab 2's hold 5, 6 and 14 plates. Every one of those 25
  plates is outside, and 2 of the other 194 are.
- **Flag and calendar are confounded inside lab 2.** Its flagged batches are its last three.
  The association between drift and drug agreement persists when lab 2 is excluded.
- **What moved is where to look, not why.** Stain intensity rose in two channels. Profiles
  cannot tell a stain lot or an exposure setting from biology.
- **The weak positive controls are unexplained.** In four batches of one lab the wells the
  public plate map labels as positive controls show no effect, and no other well on the probed
  plates does. The data cannot say whether compounds were left out or the map is wrong.
- **The field's frame helps between labs, modestly.** Agreement with other labs on the same
  compounds is 0.75 as measured, 0.76 normalised to the batch's own controls and 0.78 in the
  field's frame; the frame is above own controls in 107 of 125 batches. A lab's agreement with its own first
  batch does not change, and effect sizes vary more from batch to batch after the move.
- **Density is measured on eleven labs.** Two references built from disjoint labs can hold at
  most five each, so the curve on the slide stops at five; the rest is a one over root n guide.
- **E9 distances use full profiles.** The two-dimensional projection illustrates the original E9 result. The newer SVM and calibration analyses use those two coordinates as inputs. The [projection summary](../results/e2-plate-position-1053600681.json) reports 44.5% of variance retained.
- **One plate is left out.** A lab 11 profile names its plate `EC000157real`, which the
  metadata does not know, so it cannot be placed in run order.
- **A frozen vision model names the lab from one raw image, and that is all it does so far.** On the
  same 8 labs, the same 1,338 plates and the same held-out batches (e17), one brightfield field names the
  lab at 99.3%, one DNA field at 96.3%, and the six-dye profile of the same wells at 96.0%. The profile
  leaves out 8 columns that never change inside a lab: they record the camera's frame size, not cells,
  and the images do not see the pixel count, though they still see scale and magnification (with them, 99.0%). One split can mislead, so the batches are
  dealt into folds 20 ways: the medians are 99.5% for brightfield, 98.8% for the profile and 96.3% for DNA,
  and brightfield is as good as the profile or better on 19 of the 20. Chance is 12.5% for every row, and
  shuffled labels land there. Same wells is not same data: the well is mostly A02, an edge well; the
  profile summarises every site of it from 16-bit images, each image input is one 8-bit field.
  Brightfield follows lab 2's drift (Spearman 0.60 with the profile once the first batch, 0 by
  construction, is left out), but its nearest lab matches the profile's in 45 of 102 batches, close to the
  41 that luck gives (p = 0.07). Identity from an image is shown; placement on the map from an image is not.
- **The archived leaderboard describes DMSO profiles.** Its four measures use vehicle wells alone,
  and the judged lab is scored in a space scaled on the other labs. A lab with many small,
  alike batches scores well; a lab with few large batches is scored on fewer points.
- **Fluorescence first.** Everything except e15 and e17 is Cell Painting. Brightfield is tested only for naming the lab (e15, e17), not for placing a well on the map or for drug answers.


## What a model comparison can establish

[E21](../results/e21-auc-lift.json) tests compound identification on a held-out lab. With AMG 900 excluded and labels from one training lab at a time, the mean ROC AUC rose from 0.8537 with local scaling to 0.8931 with alignment. Both methods use a projection trained on the other ten labs’ DMSO wells. The held-out lab contributes vehicle wells for its own adjustment. Labeled drug wells train and test the classifier. The result measures the effect of changing the correction within a shared representation.

[E22](../results/e22-variance-by-factor.json) shows that, within a lab, well position identifies every reference compound in this panel. A test with independently rearranged layouts is needed to separate position from drug identity. Four runs with weak positive controls were excluded from the transfer analysis. The [data fit guide](../docs/data-fit.html) explains how to compare model and dataset versions on independent samples.
