# Datum Line

**Confidence with Controls**

A partner lab delivers a new batch of microscopy images. Cell counts look familiar. Can the screening team combine the new plates with its last screen?

Datum Line is a proposed check for that decision. It compares the shape, size and staining of cells in solvent-only wells with previous runs. A scientist can then inspect the plates that changed and check whether known drugs still produce the expected responses.

[Open the deck](https://kat-titter.github.io/datum-line/) &nbsp; [Deck PDF](datum-line-deck.pdf) &nbsp; [Documents](https://kat-titter.github.io/datum-line/docs/) &nbsp; [Normalization playground](https://kat-titter.github.io/datum-line/benchmark/) &nbsp; [Reproduce the control analysis](analysis/control-drift/README.md)

## 1. The idea

A lab can run the comparison locally using its plate map, acquisition settings and negative controls. In these data, the vehicle is dimethyl sulfoxide (DMSO), the solvent used to deliver a compound. DMSO wells contain no test drug. A lab can keep compound identities and treated images on site.

For each delivery, preserve the original measurements, flag changes and show which wells contributed. Check the response to known drugs separately. A shift can have a biological or technical cause, and a batch with familiar controls can still fail to reproduce a drug response.

| Decision | What the reviewer needs |
| --- | --- |
| **Pool** | The agreed checks pass and reference drugs reproduce within tolerance for the intended use. |
| **Investigate** | The controls shifted. Review the affected plates against comparable earlier runs and the acquisition record. |
| **Hold** | The evidence is too sparse or a reference response failed. Keep the delivery separate until the discrepancy is resolved. |

These are proposed decisions. The public analysis is retrospective. The [product vision](docs/product-vision.html) explains how to test them prospectively.

The name comes from surveying. A datum line is a reference for measurements, such as mean sea level. Here the datum is one lab’s controls, and the line is both the reference and the cell line.

## 2. How to read the deck

The **five-minute talk** has fourteen views, including all reveals. The suggested pace leaves the final 15 seconds for the invitation to partners.

| View | What to cover | Time | Finish by |
| --- | --- | ---: | ---: |
| 01 | Introduce Datum Line | 10 s | 0:10 |
| 02 | Introduce the founder and her experience in high-content imaging | 20 s | 0:30 |
| 03 | Do my cells look “normal”? | 10 s | 0:40 |
| 04 | Show how labs look for comparisons and what it can cost to guess or wait | 20 s | 1:00 |
| 05 | The problem: control cells vary inside a lab and between labs. Batch 11 sits far from Batch 7 at a similar cell count | 25 s | 1:25 |
| 06 | The solution: align every batch on its vehicle control (DMSO). A linear classifier then names the lab 11.8% of the time, close to the 9.1% expected by chance | 30 s | 1:55 |
| 07 | Case study: [AMG 900](explainers/amg900/index.html) enlarges nuclei in all 11 labs, with the mechanism in three steps | 30 s | 2:25 |
| 08 | What aligning on control wells gives: drug profiles closer to other labs, and a model that names compounds better in a lab it never saw | 30 s | 2:55 |
| 09 | A control record that travels with a published result, so a reader can check it | 20 s | 3:15 |
| 10 | The open [benchmark](benchmark/README.md): control wells that vary on purpose, and the methods compared on today's practice set | 20 s | 3:35 |
| 11 | The proposed sharing layer: control summaries, and what would leave the lab at each level | 20 s | 3:55 |
| 12 | Compare the proposed review with existing checks | 20 s | 4:15 |
| 13 | Explain the 18-month pilot and the follow-on request for five years of FRO funding to expand the [benchmark](benchmark/README.md) | 30 s | 4:45 |
| 14 | Invite a sponsor and partner lab to test the next delivery | 15 s | 5:00 |

On appendix view A10, select a field to enlarge it and select it again to close. Elsewhere, click to advance, or use **Space**, **Right Arrow** or **Page Down**. Use **Left Arrow** or **Page Up** to go back. Press **D** to toggle short methods. Select **Appendix** or press **A** to open the supporting views. Press **Escape** to return to the talk. **Home** and **End** move to the first and last views of whichever deck is open.

The [PDF](datum-line-deck.pdf) has **25 pages**. Pages 1–14 follow the talk. Pages 15–25 cover the [appendix](https://kat-titter.github.io/datum-line/#A0), starting with its index.

| Appendix | Supporting material |
| --- | --- |
| [A0](https://kat-titter.github.io/datum-line/#A0) | Index |
| [A1](https://kat-titter.github.io/datum-line/#A1) | Matched Lab 2 control images, five weeks apart |
| [A2](https://kat-titter.github.io/datum-line/#A2) | Drug agreement in Batch 11 relative to baseline |
| [A3](https://kat-titter.github.io/datum-line/#A3) | Plate map and a DMSO image from well A02 |
| [A4](https://kat-titter.github.io/datum-line/#A4) | How accurately a classifier identifies the lab |
| [A5](https://kat-titter.github.io/datum-line/#A5) | Control drift and drug responses over time |
| [A6](https://kat-titter.github.io/datum-line/#A6) | How reference size affects agreement |
| [A7](https://kat-titter.github.io/datum-line/#A7) | Threshold calibration at equal plate counts |
| [A8](https://kat-titter.github.io/datum-line/#A8) | Two batches with similar cell counts and different cells |
| [A9](https://kat-titter.github.io/datum-line/#A9) | The control check on Batch 11, beside cell count |
| [A10](https://kat-titter.github.io/datum-line/#A10) | Twelve fields of DMSO wells from 11 labs, two of them from Lab 2 |

The separate [archive](https://kat-titter.github.io/datum-line/archive.html) retains earlier views and 25 supporting boards, including the [market scenario on archive board A22](https://kat-titter.github.io/datum-line/archive.html#A22). Its board numbers are independent of the appendix above.

## 3. The evidence

The data come from the public [JUMP Cell Painting study](https://github.com/jump-cellpainting/datasets) (cpg0016, CC0). Each lab is one JUMP data-generating center.

### When counts look similar

JUMP calls the data-generating center a **source**. The deck calls it a lab. Each batch contains plates, each plate contains wells, and a microscope captures fields within a well. The lab’s sixth batch in date order is labeled **Batch 7** in the [source records](results/e9-replay.json). Slides and documents use those original batch IDs.

| Lab 2 | Nuclei per field, mean ± SD | Plates | DMSO wells | Tested per split | Flagged | Drug agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Batch 7, 2021-07-26 | 164.45 ± 3.90 | 18 | 928 | 72 | 8.3% | 0.860 |
| Batch 11, 2021-08-30 | 165.02 ± 6.09 | 5 | 512 | 20 | 60.0% | 0.628 |

[Compare the original fields in the deck](https://kat-titter.github.io/datum-line/#A1). Both are DMSO controls from well C04, site 1 of the all-vehicle plate in each batch. Pink marks Lab 2 in the plots and the lab label. In the micrographs themselves, pink shows DNA and green shows the cell body. Both fields share one display scale per channel. In these fields, Batch 11 had [8.9× the mean raw DNA intensity and 9.1× the AGP intensity](analysis/control-drift/README.md#raw-intensity) of Batch 7. The cause is unknown. [Image sources and processing](analysis/control-drift/README.md#matched-control-images) include the original TIFF links.

The estimated count increased by **0.57 nuclei per field (+0.34%)**. The [plate-level comparison](analysis/control-drift/README.md#plate-counts) was inconclusive. The model scored four wells per plate in each split. Its flag rates are medians over 100 splits. We picked the pair retrospectively. The proposed review of Batch 11 uses this example to illustrate a decision. A 60% flag rate has no established status as a cutoff.

The [texture analysis](analysis/control-drift/README.md#counts-and-texture) compares Batch 11 with Lab 2’s first batch. Texture features contributed 89.3% of the squared shift in the full profile. This separate analysis cannot identify what caused the shift or explain individual model flags.

### What is the drug signal?

AMG 900 is a visible positive control. The [median nuclear area ratio](results/e19-rank-order.json) was 1.3–2.1 times the local DMSO baseline across labs. The 11 pairs of [representative images](results/e18-median-cell.json) illustrate the effect. The bars summarize measurements across plates.

For the [seven-drug panel](analysis/control-drift/README.md#agreement-across-labs), aligning on DMSO controls increased mean similarity from 0.746 to 0.782. Every lab improved relative to the plate-centered baseline. Ten labs improved relative to local scaling. This tests whether labs agree on known responses. Discovering new effects in an independent screen remains a separate test.

**Which batch should a lab review?** In a separate test of 118 follow-up runs, each lab had one review. The largest shift in full control profiles and the largest change in cell count each picked the run with the lowest drug agreement in **5 of 11 labs**. The least consistent run may still be valid. This [comparison](analysis/control-drift/triage.csv) gives no clear winner.

**Can a new lab borrow a cutoff?** For a target vehicle flag rate of 5%, the median calibration error was 3.28 percentage points using a lab’s first run and 1.25 using all other labs’ first runs. At equal plate counts, the external error was 3.33. The lab’s own prior runs gave 1.24 and a local statistical threshold gave 1.15. All methods used the same two-dimensional projection. The [calibration test](analysis/control-drift/calibration.csv) suggests a benefit from having more samples. A distinct advantage from adding other labs remains unproven.

### What the controls can tell us

- **Lab identity.** A classifier identified the lab with 99.9% balanced accuracy on held-out plates, against 9.1% chance. [E1](results/e1.json) used 93,228 DMSO wells from 1,872 plates in 11 labs. Instrument, staining and handling differences can all contribute.
- **Drift.** [E9](results/e9-replay.json) flagged 6 of 129 runs where most plates were closer to another lab’s center than to their own first run. Lab 2’s last three runs met this rule while cell counts stayed in range. Greater drift accompanied lower agreement with baseline drug responses within labs (Spearman −0.71 over 118 follow-ups in [E10](results/e10-certificate-predicts-answer.json)). Only one of [four runs with weak positive controls](results/e11-known-answer.json) met the E9 rule.
- **Strong and weak responses.** Across 1,829 plates, AMG 900 ranked first for nuclear enlargement among seven reference drugs at 5 µM in every lab. Nuclear area was 1.3–2.1 times the local DMSO value. Median rank agreement across 55 lab pairs fell from 0.71 to 0.54 when AMG 900 was removed. [E19](results/e19-rank-order.json) also compares pixel measurements and normalized ratios. In [E16](results/e16-same-perturbation.json), seven RSL3 wells at 10 µM gave profile agreement of 0.90 within labs and 0.49 between labs. The sample is small.
- **Alignment.** After aligning profiles on DMSO wells, a linear classifier identified the lab with 11.8% balanced accuracy. Adding squared features raised accuracy to 44.3% ([E20](results/e20-alignment-by-labs.json)). For the same drugs across labs, agreement rose from 0.761 with local scaling to 0.782 after alignment, improving in [107 of 125 runs](results/e12-field-normalization.json).
- **Transfer to another lab.** With labeled wells from one training lab at a time and AMG 900 excluded, compound identification rose from 0.8537 to 0.8931 mean ROC AUC across 11 held-out labs ([E21](results/e21-auc-lift.json)). Both methods used a shared representation learned on DMSO. The comparison measures alignment within that representation. [Fixed control positions](results/e22-variance-by-factor.json) could help identify the drug. Independent layouts are needed to test generalization.
- **Brightfield.** On matched wells from eight labs, a frozen image model identified the lab with median accuracy of 99.5% using a brightfield image, compared with 98.8% for a six-dye profile across 20 splits. [E17](results/e17-same-labs-every-input.json) leaves open whether brightfield can support the same batch decision.

The [analysis guide](analysis/README.md) describes the scripts, sensitivity checks and earlier findings that changed. The [results summary](results/SUMMARY.md) covers the original experiments. The [control drift analysis](analysis/control-drift/README.md) adds the vehicle flags, matched comparisons, review test and calibration results.

## 4. The proposed pilot

A sponsor and a partner lab would first replay a disputed delivery. For later batches, the sponsor records its usual decision before seeing the new report. Compare usual quality checks, cell count, local history and a plate-matched external reference at the same review budget. Keep a blinded drug panel for verification and audit a random sample of unflagged batches.

Measure additional problems independently confirmed per 100 deliveries, unnecessary repeats and confirmed hits retained per 100 follow-ups. For a model team, rerun the [dataset comparison](docs/data-fit.html) whenever a source, encoder or normalization method changes. Track the cost and incremental predictive value of each version.

The [proposed nonprofit](docs/fro.html) would maintain open evaluation rules. A paid second delivery would test demand. The [roadmap](docs/roadmap.html#fees) and archived pricing estimates are scenarios. They do not establish revenue or willingness to pay.

## 5. References for the deck and archive

1. Ewald JD, Titterton KL, et al. [Cell Painting for cytotoxicity and mode-of-action analysis in primary human hepatocytes](https://doi.org/10.1016/j.cels.2026.101566). *Cell Systems*, 2026.
2. Seal S, Dee W, … Titterton K, … Carpenter AE. [Counting cells can accurately predict small-molecule bioactivity benchmarks](https://doi.org/10.1038/s41467-026-68725-5). *Nature Communications*, 2026.
3. Wu JW, Titterton K, et al. A neuronal tau aggregation assay for tau-related drug discovery. *J Biol Chem*, 2025.
4. Kang J, … Titterton K, … Boyden ES. Multiplexed expansion revealing for imaging multiprotein nanostructures in healthy and diseased brain. *Nature Communications*, 2024.
5. Wu B, Jayakar SS, … Titterton K, … Bruzik KS. Inhibitable photolabeling by a neurosteroid diazirine analog in the β3 subunit of GABA-A receptors. *Eur J Med Chem*, 2019.
6. Freedman LP, Cockburn IM, Simcoe TS. The economics of reproducibility in preclinical research. *PLoS Biology* 13(6):e1002165, 2015.
7. Chandrasekaran SN, et al. JUMP Cell Painting dataset. *bioRxiv*, 2023.
8. Bray MA, et al. Cell Painting. *Nature Protocols* 11:1757, 2016.
9. U.S. Food and Drug Administration. FDA announces plan to phase out animal testing requirement for monoclonal antibodies and other drugs. Press release, 10 April 2025. fda.gov/news-events/press-announcements/fda-announces-plan-phase-out-animal-testing-requirement-monoclonal-antibodies-and-other-drugs
10. TechCrunch. Mercor quintuples valuation to $10B with $350M Series C. 27 October 2025.
11. Recursion. Recursion reports third quarter 2025 financial results and provides business update. Press release, 5 November 2025; SEC Form 8-K, exhibit 99.1 (sec.gov/Archives/edgar/data/1601830/000160183025000164/exhibit991-q0325.htm): a second $30 million milestone from Roche and Genentech for a whole-genome phenomap of microglial cells, achieved October 2025. Checked 26 October 2026.
12. Jungco K. Google, Meta join $1.8B push to build AI “virtual cells”: here’s what we know. eWeek, 9 October 2026.
13. Wolff C, …, Schmied C. Morphological profiling data resource enables prediction of chemical compound properties. *iScience* 28(5):112445, 2025.
14. ATCC. Cell line authentication test recommendations. Technical document (identity by STR analysis for human lines; mycoplasma detection). atcc.org/resources/technical-documents/cell-line-authentication-test-recommendations, re-checked 17 November 2026.
15. Springer Nature. Image integrity and standards. Nature Portfolio editorial policies (unprocessed gel and blot images required; raw microscopy files encouraged, not required). nature.com/nature-portfolio/editorial-policies/image-integrity, accessed 15 October 2026.
16. NCBI PubMed. Record count for the search "RSL3" (all fields): about 1,200 (1,211 on 15 October 2026; the count grows daily). pubmed.ncbi.nlm.nih.gov/?term=RSL3
17. Weisbart E, Kumar A, Arevalo J, Carpenter AE, Cimini BA, Singh S. Cell Painting Gallery: an open resource for image-based profiling. *Nature Methods* 21(10):1775–1777, 2024 (preprint abstract, arXiv 2402.02203: 656 TB of image and numerical data as of January 2024; CC0 and free to read per its AWS Registry of Open Data entry); and the Gallery's dataset table (github.com/broadinstitute/cellpainting-gallery, 14 October 2026): U2OS in 11 of 28 datasets, A549 in 4.
18. Arevalo J, Su E, Ewald JD, van Dijk R, Carpenter AE, Singh S. [Evaluating batch correction methods for image-based cell profiling](https://doi.org/10.1038/s41467-024-50613-5). *Nature Communications* 15:6516, 2024.
19. Yang WS, SriRamaratnam R, Welsch ME, et al. Regulation of ferroptotic cancer cell death by GPX4. *Cell* 156(1–2):317–331, 2014. (GPX4 as RSL3's target; only the (1S,3R) isomer is active; the chloroacetamide is essential.)
20. Dixon SJ, Lemberg KM, Lamprecht MR, et al. Ferroptosis: an iron-dependent form of nonapoptotic cell death. *Cell* 149(5):1060–1072, 2012.
21. Eaton JK, Furst L, Ruberto RA, et al. Selective covalent targeting of GPX4 using masked nitrile-oxide electrophiles. *Nature Chemical Biology* 16:497–506, 2020. (RSL3 binds GPX4 covalently.)
22. Cheff DM, Huang C, Scholzen KC, et al. The ferroptosis inducing compounds RSL3 and ML162 are not direct inhibitors of GPX4 but of TXNRD1. *Redox Biology* 62:102703, 2023.
23. PubChem. (1S,3R)-RSL3, CID 1750826. JUMP records RSL3 as JCP2022_087365 (InChIKey TXJZRSRTYPUYRW-UHFFFAOYSA-N, no stereochemistry); board A2 draws that record (`results/rsl3-structure.json`, `figures/structure.py`).
24. JUMP-Target compound annotations, targets of the eight positive controls from the Drug Repurposing Hub (clue.io/repurposing). github.com/jump-cellpainting/JUMP-Target
25. Broad Institute. JUMP Hub, Dataset overview: cell counts in cpg0016 (1,810,840,525 in all: 1,533,879,336 compound, 91,186,488 ORF, 185,774,701 CRISPR; counts include source_7 and exclude source_15 and the pilot datasets; the page's status heading reads 2024/12, and the 2023 preprint [7] planned about 1.6 billion cells once complete). broadinstitute.github.io/jump_hub/explanations/data_description.html, accessed 25 October 2026, re-checked 26 October 2026, unchanged.
26. Pontén J, Saksela E. Two established in vitro cell lines from human mesenchymal tumours. *International Journal of Cancer* 2(5):434–447, 1967. doi:10.1002/ijc.2910020505. (U-2 OS, first called 2T: an osteosarcoma (bone cancer) line from the tibia of a 15-year-old girl, a cancer cell line, per Cellosaurus CVCL_0042 with ATCC HTB-96 and DSMZ ACC-785, checked 25 October 2026.)
27. Cimini BA, Chandrasekaran SN, Kost-Alimova M, et al. Optimizing the Cell Painting assay for image-based profiling. *Nature Protocols* 18(7):1981–2013, 2023. doi:10.1038/s41596-023-00840-9. (U2OS and A549 performed about equally; JUMP chose U2OS for its full dataset by a slim margin, because more public U2OS data existed. Checked against Crossref and the full text, PMC10536784.)
28. Screening costs and delays in the illustrative decision are estimates. The proposed pilot would measure each partner’s actual review, delay and repeat costs.

29. Certificates of analysis that travel with a cell line: ATCC, certified reference materials (cultures "accompanied by a certificate of analysis" stating each assessed property, expiry and proper use; purity and authenticity procedures performed), atcc.org/cell-products/human-cells/certified-reference-materials; and ECACC (UK Health Security Agency Culture Collections), cell cultures (mycoplasma by culture isolation, Hoechst DNA staining and PCR; bacteria, yeast and fungi; identity by DNA profiling, STR-PCR for human lines; the per-lot certificate reports viable cell count, identity and absence of bacteria, fungi and mycoplasma), culturecollections.org.uk/products/cell-cultures. Both checked 26 October 2026. ATCC's Human Cell STR Profiling Service (17 STR markers and amelogenin, matched against the ATCC Human Cell STR Database), atcc.org/services/cell-authentication/human-cell-str-testing, checked the same day, backs reference 14 on slide 08. ECACC and both ATCC pages re-checked 17 November 2026 for slide 08's identity, mycoplasma and certificate rows.
30. Zhang JH, Chung TDY, Oldenburg KR. A simple statistical parameter for use in evaluation and validation of high throughput screening assays. *Journal of Biomolecular Screening* 4(2):67–73, 1999. (The Z′-factor: a plate's positive and negative controls, separated by three standard deviations each.)
31. Sartorius. Incucyte AI Cell Health Analysis Software Module (BA-04871): label-free live/dead classification from phase images with two deep neural networks; an Advanced Label-Free Classification add-on trains on the plate's own wells. Vendor product pages, checked 26 October 2026.
32. CellProfiler, open-source image analysis software from the Broad Institute (cellprofiler.org; GPL; pipelines that correct illumination, find objects and measure each), checked 26 October 2026 through the ImageJ wiki's entry and the Broad's posters.
33. Revvity. Harmony high-content imaging and analysis software (acquisition to results on Opera Phenix and Operetta CLS; ready-made and custom image analysis; Cell Painting among its applications), resources.revvity.com/pdfs/fly-harmony-software.pdf, checked 26 October 2026.
34. Pycytominer, data processing for image-based profiling (normalize each plate's features against its own DMSO wells), pycytominer.readthedocs.io and github.com/cytomining/pycytominer, checked 26 October 2026.
35. Genedata. Analyzing phenotypic screening data with Genedata Screener (single access to images, features and results for every plate of a screen; automated quality control; normalisation), genedata.com/knowledge, checked 26 October 2026.
36. Amazon Web Services. Amazon S3 Glacier storage classes: S3 Glacier Deep Archive at "$0.00099 per GB-month (or $1 per TB-month)", data retrieval within twelve hours. aws.amazon.com/glacier, accessed 26 Oct 2026.
37. Stoïk. Cyber best practices, backups: "at least one weekly backup" offline or on immutable storage, kept at least two weeks; guidance, not contractually binding. docs.stoik.io/cyber-best-practices, accessed 26 Oct 2026.
38. Payton M, Bush TL, Chung G, et al. Preclinical evaluation of AMG 900, a novel potent and highly selective pan-aurora kinase inhibitor with activity in taxane-resistant tumor cell lines. *Cancer Research* 70(23):9846–9854, 2010. doi:10.1158/0008-5472.CAN-10-3001. (AMG 900 inhibits aurora-A and -B; "the predominant cellular response of tumor cells to AMG 900 treatment was aborted cell division without a prolonged mitotic arrest". Abstract read on Europe PMC, PMID 20935223, 17 November 2026.)
39. Payton M, Cheung HK, Ninniri MSS, et al. Dual targeting of Aurora kinases with AMG 900 exhibits potent preclinical activity against acute myeloid leukemia with distinct post-mitotic outcomes. *Molecular Cancer Therapeutics* 17(12):2575–2585, 2018. doi:10.1158/1535-7163.MCT-18-0186. ("AMG 900 inhibited AML cell growth by inducing polyploidization and/or apoptosis": leukaemia lines, not U2OS; the larger nuclei in U2OS are this repository's own measurement, `results/e18` and `results/e19`. Abstract read on Europe PMC, PMID 30266802, 17 November 2026.)

### Additional publications

These four entries give Kat Titterton’s author position in brackets.

- Ollitrault G, … Titterton K, Ewald JD. Cell Painting and machine learning for mechanistic profiling of hepatotoxic botanicals and their constituents. *bioRxiv*, 12 October 2026. doi:10.64898/2026.10.05.756246 [6th of 7]
- Yanamandra K, … Titterton K, …. Conformation-specific anti-pathological tau antibody raised against AD brain-derived seed-competent tau reduces tau pathology in transgenic mice. *Molecular Neurodegeneration Advances* 2:43, 2026. doi:10.1186/s44477-026-00049-6 [15th of 20]
- Sebastian RM, … Titterton K, …. SynCAR platform for capturing neuronal synaptic proteopathic seeds. *iScience* 29(7):116362, 2026. PMID 42325569 [13th of 18]
- Manos JD, … Titterton K, …. Uncovering specificity of endogenous TAU aggregation in a human iPSC-neuron TAU seeding model. *iScience* 25(1):103658, 2022. PMID 35072001 [11th of 13]

### Scientific lead

Katherine Titterton’s record on slide 02 includes eight peer-reviewed papers, two in *Nature Communications*, and more than 100,000 compounds imaged across two Cell Painting datasets. The peer-reviewed count includes references 1–5 and the papers by Yanamandra, Sebastian and Manos.

The [patent record](docs/patents.html) lists **four issued U.S. patents under two titles**. Each names Katherine Lynn Titterton as a co-inventor and AxiomBio, Inc. as assignee. The count refers to grants. It does not establish how many independent inventions they cover.

**Optimizing molecule toxicity by replacing target fragments with bioisosteres**

| U.S. grant | Issued | Subject of the first claim |
| --- | --- | --- |
| [12,367,951 B1](https://patents.justia.com/patent/12367951) | 22 July 2025 | Finding replacement fragments |
| [12,755,815 B2](https://patents.justia.com/patent/12755815) | 6 October 2026 | Comparing alternatives across doses |
| [12,776,391 B2](https://patents.justia.com/patent/12776391) | 27 October 2026 | Building a liver toxicity training dataset |

**Identifying drivers of molecule toxicity using toxicity analysis trees**

| U.S. grant | Issued | Subject of the first claim |
| --- | --- | --- |
| [12,437,846 B2](https://patents.justia.com/patent/12437846) | 7 October 2025 | Tracing predicted toxicity to molecular fragments |

The published application [US 2025/0284864 A1](https://patents.google.com/patent/US20250284864A1/en), *Predicting toxicity of molecules*, is separate from this count.

## 6. Documents

| Document | Topic |
| --- | --- |
| [White paper](docs/whitepaper.html) &nbsp; [PDF](docs/whitepaper.pdf) | Control drift, drug responses and limits of the evidence |
| [Product vision](docs/product-vision.html) &nbsp; [PDF](docs/product-vision.pdf) | Recurring decisions about partner deliveries |
| [Data fit](docs/data-fit.html) | The value of a new dataset or processing version |
| [Roadmap](docs/roadmap.html) &nbsp; [PDF](docs/roadmap.pdf) | The proposed pilot, budget and renewal test |
| [Landscape](docs/landscape.html) &nbsp; [PDF](docs/landscape.pdf) | Available methods, competitors and partners |
| [Focused research organization](docs/fro.html) &nbsp; [PDF](docs/fro.pdf) | The proposed nonprofit |
| [Convergent Research draft](docs/convergent-research-fro.html) | FRO idea submission |
| [Funder brief](docs/funders.html) | Funding options as of the date shown |
| [Patent record](docs/patents.html) | Four issued grants and links to the claims |
| [Brand guide](docs/brand.html) &nbsp; [PDF](docs/brand.pdf) | Typography, color, figures and voice |

## 7. Files

| Path | Contents |
| --- | --- |
| [index.html](index.html) | Five-minute talk and optional appendix, with embedded images and fonts from Google Fonts |
| [datum-line-deck.pdf](datum-line-deck.pdf) | 25 pages covering 14 talk views, the appendix index and 10 supporting views |
| [archive.html](archive.html) | Earlier views and 25 separately numbered archive boards |
| [preview.png](preview.png) | Title slide for link previews |
| [docs/](docs/) | Supporting documents and index |
| [analysis/](analysis/) | Public analysis scripts and reproduction guide |
| [analysis/control-drift/](analysis/control-drift/) | Reproducible follow-up using the published E2, E9 and E10 files |
| [results/](results/) | JSON, CSV, figures and the original results summary |
| [figures/](figures/) | Deck and document builders |

## 8. Colophon

The typefaces are Archivo, IBM Plex Mono and Source Serif 4. For lab comparisons, pink `#be1e74` identifies Lab 2 in every batch. Green `#0f8f6c` identifies the reference labs. The [brand guide](docs/brand.html) explains the design.

Kat Titterton, San Francisco

## License

Code in this repository (`analysis/`, `figures/` builders and scripts) is MIT licensed; see [`LICENSE`](LICENSE). The deck, documents, text and figure designs are © 2026 Katherine Titterton, all rights reserved. Data shown comes from the public JUMP Cell Painting dataset (cpg0016), CC0.

## History

Commit messages were reworded on 2026-12-06 to describe the changes only; the files at every commit are unchanged.
