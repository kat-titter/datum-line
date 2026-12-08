# Analysis: how every number in the deck is produced

Every number on the deck's evidence slides is read from a file in [`results/`](../results/),
and every file in `results/` is written by a script in this folder, run on public data.
[`results/SUMMARY.md`](../results/SUMMARY.md) is the full table, generated from the JSON files.

Data: JUMP Cell Painting, `cpg0016-jump`, CC0, from the Cell Painting Gallery. No credentials.
"DMSO" means DMSO wells. "Lab" means a JUMP source. The JUMP metadata is pinned to the
commit in [`metadata/COMMIT`](../metadata/COMMIT).

## Reproduce

Python 3.9, about 20 GB of disk, about three hours of download the first time.

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
git clone https://github.com/jump-cellpainting/datasets jump && git -C jump checkout 016e865 && cp jump/metadata/*.csv* metadata/
```

```bash
PATH=.venv/bin:$PATH sh analysis/run_all.sh
```

[`run_all.sh`](run_all.sh) runs the tests, the two downloads and every analysis in order.
The downloads cache one file per plate and resume if interrupted. To run one script, put
`analysis/` on the Python path: `PYTHONPATH=analysis python analysis/e9_replay.py`.

Then write the slides, the documents and the PDF from the results:

```bash
PYTHONPATH=figures python figures/build_evidence.py && python figures/build_docs.py
```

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
| `lift_figures.py` | the two figures of e20 and e21, drawn from their results files | `e20-alignment-by-labs.svg`, `e21-auc-lift.svg` |
| `summarise_results.py` | one table of every headline number | `SUMMARY.md` |
| `tests/test_field.py` | batch order, the loader, scaling, the replay and the failure rule, on synthetic data | |
| `tests/test_variance_by_factor.py` | e22's shares on a toy field with a planted lab, row and drug; shuffles that keep counts; well positions on both plate formats; the figure draws and parses | |
| `tests/test_alignment.py` | e12's frame for single wells, e20 and e21 on a small synthetic field; scores on cases with a known answer; both figures draw and parse | |
| `e5`, `e7`, `pull_game_tiles.py` | written, not yet run on the full data | |

The builders in [`figures/`](../figures/) write whole slides from these files and can be run
again at any time: `build_evidence.py` (slides 05 to 07, 09 and 10, boards A8, A9, A11 to A14 and A17, and the appendix index),
`build_docs.py` (five documents, from the originals kept as text in `figures/assets/docs-original/`) and `build_deck_pdf.py`.
The speaker script and the judge Q&A are private notes and are not in this repository.
`figures/history/` holds the one-off builders that first carried the verified numbers into
slide 04 and boards A2, A3, A6 and A10.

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
| drift predicts the answer | drift and effect share the same control wells | drift from one half of the DMSO wells, effect against the other | holds |
| | one lab carries it | each lab with a flagged batch removed, then all of them | holds |
| | batches whose positive controls failed carry it | those batches removed | holds |
| the field's frame makes labs comparable | normalising to a batch's own controls would do as well | each feature standardised on the batch's own DMSO wells | the frame is higher in 107 of 125 batches; the gain over own controls is 0.02 |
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
- **The replay is hindsight.** Each batch is judged with only its own lab's past, but against
  the field as published in 2023. It shows what a lab uploading that batch today would be told.
- **The flagged batches are small.** Lab 2's hold 5, 6 and 14 plates. Every one of those 25
  plates is outside, and 2 of the other 194 are.
- **Flag and calendar are confounded inside lab 2.** Its flagged batches are its last three.
  The test of whether drift predicts the answer uses every lab, and holds without lab 2.
- **What moved is where to look, not why.** Stain intensity rose in two channels. Profiles
  cannot tell a stain lot or an exposure setting from biology.
- **The failed positive controls are unexplained.** In four batches of one lab the wells the
  public plate map labels as positive controls show no effect, and no other well on the probed
  plates does. The data cannot say whether compounds were left out or the map is wrong.
- **The field's frame helps between labs, modestly.** Agreement with other labs on the same
  compounds is 0.75 as measured, 0.76 normalised to the batch's own controls and 0.78 in the
  field's frame; the frame is above own controls in 107 of 125 batches. A lab's agreement with its own first
  batch does not change, and effect sizes vary more from batch to batch after the move.
- **Density is measured on eleven labs.** Two references built from disjoint labs can hold at
  most five each, so the curve on the slide stops at five; the rest is a one over root n guide.
- **Distances are measured in the full feature space.** The scatter on the slides is a PCA of
  a subsample, for the eye only.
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
- **The leaderboard ranks practice, not results.** Its four measures use DMSO wells only,
  and the judged lab is scored in a space scaled on the other labs. A lab with many small,
  alike batches scores well; a lab with few large batches is scored on fewer points.
- **Fluorescence first.** Everything except e15 and e17 is Cell Painting. Brightfield is tested only for naming the lab (e15, e17), not for placing a well on the map or for drug answers.
