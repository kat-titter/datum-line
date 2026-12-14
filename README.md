# Datum Line

**Do my cells look normal? Confidence with controls.** Datum Line is a shared repository of raw cell images from every lab, on one map, which makes cell data from any lab comparable with any other lab's. Labs join free by sharing their controls and keep a share; screening teams and AI teams pay for membership. Proposed as a nonprofit focused research organization (FRO): the holder of a reference must not profit from the answer ([one page](docs/fro.html)).

**View it:** https://kat-titter.github.io/datum-line/&emsp;**PDF:** [`datum-line-deck.pdf`](datum-line-deck.pdf)&emsp;**Documents:** [`docs/`](https://kat-titter.github.io/datum-line/docs/)

---

## 1. The idea

Every result in biology is a difference from a control, and nobody checks the control against anyone else's. A plate can pass every local QC rule while its DMSO wells look like a different lab's. Normal is a comparison no lab can make alone.

Datum Line places a lab's control wells on a map of every lab running the same line, from images it already takes, and says where its cells sit, how far they have moved and which features moved. It starts as a map; the product is a membership to the repository: screening teams first, for a check on every batch, then AI teams by API, for raw images any lab, agent or company can trust. Three questions open onto that one map: a scientist's (*do my cells look normal?*), a model team's (*did it learn the cells, or the lab?*) and a dataset's (*does this data convert?*).

**The name.** A datum line is the line a surveyor measures from: mean sea level on a map. *Datum* is Latin for "a thing given", and the singular of data. Here the datum is one lab's controls, and the line is the field's shared "normal" they are measured from. The line is also the cell line.

## 2. How to read the deck

- **Scroll**, or use **↑ ↓ / Space / Page Up / Page Down**. **Home / End** jump to either end.
- Slides **02** to **06** step through states: **click** (or press **→**). Three on 02 and 06, two on 03, 04 and 05.
- Animations play as each slide scrolls into view.
- Slides 01–10 are the talk: the title; who is asking, the question asked at every bench, and how a lab onboarding a new cell line answers it today, alone (search, ask, guess); one scientist's answer from the controls she already images, her cells beside every lab's normal, and the data behind it (AMG900 enlarges nuclei in all eleven labs); then the field: one lab or eleven, and why now (more public cell data meets AI's thirst for pooled data, and a model trained on the pool learns the lab first); eleven labs, eleven normals, on a nested scale from cell to lab, and a lab's own normal moving over months with its drug answers; aligned on controls, labs fall into harmony, what is left is each drug's real effect, and it compounds as labs join; the market and its path; who else, and why not them; what the money buys; and where it goes, with the ask. The archive keeps the slots in their build order (its 03 to 05 are the talk's 04, 05 and 03). Each talk slide's foot line says where its key numbers come from (a results file, a board or a numbered reference); press **D** for the full figure legends. The **appendix** is one index page: a row for each question a judge is likely to ask, linking to the board, document or results file that answers it. All 25 boards are in the [archive](https://kat-titter.github.io/datum-line/archive.html) under their codes, each at its own address (`archive.html#A7`), and a talk slide that points to a board says so ("archive A6"). The archive also keeps two views the talk no longer shows: slide 02's eleven cells and slide 04's check on one new batch (`archive.html#04b`).

## 3. The evidence

All data shown is public: the **JUMP Cell Painting** consortium dataset (cpg0016), CC0.

- **Labs are recognisable.** On 93,228 DMSO control wells from 1,872 plates in eleven labs, a classifier names the lab from control wells alone at 99.9% balanced accuracy against 9.1% chance, on plates it never saw.
- **A lab can move without seeing it.** Replayed batch by batch, one lab's last three batches sit further from its own June baseline than from another lab, while their cell counts stay inside the lab's own range. Across the field 6 of 129 batches do this.
- **The move predicts the answer.** Inside labs, the further a batch has drifted, the less its measured effect of the same positive controls agrees with the lab's own first batch: Spearman -0.71 over 118 batches.
- **Same drug, same dose, different picture.** RSL3 at 10 µM in the three labs that ran it at that dose leaves 14–22% of cells in each, yet its wells agree 0.90 inside a lab and 0.49 across labs; the eight positive controls on the same plates split the same way (`results/e16`, seven wells: an example, not proof). JUMP ran a fourth lab at 0.625 µM; it is left out.
- **Every lab ranks the same drug first; below it the order moves.** Seven positive controls at 5 µM on 1,829 plates: AMG900 enlarges nuclei in all eleven labs (×1.3 to 2.1 by each lab's own released profile, median ×1.9) and is first in every lab's order. The whole order agrees between labs at Spearman 0.71 (55 lab pairs; a lab against itself 1.00; chance 0.00), 0.54 without AMG900: the six drugs that move nuclear area by under 15% change places from lab to lab. One list with each drug measured in a different lab keeps the order at 0.46 on raw pixels and 0.86 as a ratio to each lab's own DMSO; rescaling each lab by its answer to the other shared drugs did not improve it (0.79). On the wells slide 03 shows (05 in the archive), one lab's own profile gives ×1.36 where one analysis of its images gives ×1.95 (`results/e19`).
- **Aligned on controls alone, labs look alike, and every lab reads its known drugs more clearly.** Each lab's DMSO wells are moved onto the other labs' (mean and covariance), and its drug wells make the same move. A classifier then names the lab from held-out DMSO wells 11.8% of the time, against 99.9% as measured and 9.1% chance (44.3% given squared features: the centre aligns, the spread does not; `results/e20`). A model trained on ten labs names the compound in the eleventh 1.5 AUC points better (0.4 to 2.8, 95%), higher in 11 of 11 labs; six labs were already near the ceiling (`results/e21`). Agreement on the same drugs rises over the first few labs in the reference and is flat after.
- **A known answer can fail silently.** In four consecutive batches of one lab, 65 plates, the wells the public plate map labels as positive controls show no effect.

Every number is produced by a script in [`analysis/`](analysis/) and stored in [`results/`](results/). [`results/SUMMARY.md`](results/SUMMARY.md) is the full table, and [`analysis/README.md`](analysis/README.md) says how to reproduce it, what did not reproduce from earlier versions of this deck, how each claim was red-teamed, and its limits.

The evidence shown is fluorescence (Cell Painting). The product bets on label-free brightfield: a frozen vision model already names the lab from one brightfield image at 99.5% across 8 labs (median of 20 splits), at least as well as the six-dye profile of the same wells (98.8%, its frame-size columns removed) on 19 of 20 splits, with the same labs, wells and held-out batches for both (`results/e17`); placing a raw image on the map is next (boards A3 and A7).

**Open, owned, verifiable.** The code is MIT; the data is JUMP's, CC0; every number above comes from a script here. In the product, labs keep their data and a share of every membership that uses it, records are signed and timestamped so anyone can check them (proposed), and there is no crypto token (board A24).

## 4. Business model

Proposed, not yet validated. The product is a membership to the shared repository of raw control images. Labs and cores join free by uploading; they are the map, and each keeps its data and a share of every membership that uses it. Groups that screen continuously pay first, per line per quarter (~$5–15k); companies that buy cell data pay per dataset; AI teams pay the most, by API. The check on every batch comes with membership. Why now: data sells, and cell data does not convert between sites [10]–[13]. Details on boards A5 and A9 to A11 (archive A23 prices cell data).

## 5. References cited in the deck

1. Ewald JD, Titterton KL, et al. Cell Painting for cytotoxicity and mode-of-action analysis in primary human hepatocytes. *Cell Systems*, 2026.
2. Seal S, Dee W, … Titterton K, … Carpenter AE. Counting cells can accurately predict small-molecule bioactivity benchmarks. *Nature Communications*, 2026.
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
18. Arevalo J, Su E, Ewald JD, van Dijk R, Carpenter AE, Singh S. Evaluating batch correction methods for image-based cell profiling. *Nature Communications* 15:6516, 2024.
19. Yang WS, SriRamaratnam R, Welsch ME, et al. Regulation of ferroptotic cancer cell death by GPX4. *Cell* 156(1–2):317–331, 2014. (GPX4 as RSL3's target; only the (1S,3R) isomer is active; the chloroacetamide is essential.)
20. Dixon SJ, Lemberg KM, Lamprecht MR, et al. Ferroptosis: an iron-dependent form of nonapoptotic cell death. *Cell* 149(5):1060–1072, 2012.
21. Eaton JK, Furst L, Ruberto RA, et al. Selective covalent targeting of GPX4 using masked nitrile-oxide electrophiles. *Nature Chemical Biology* 16:497–506, 2020. (RSL3 binds GPX4 covalently.)
22. Cheff DM, Huang C, Scholzen KC, et al. The ferroptosis inducing compounds RSL3 and ML162 are not direct inhibitors of GPX4 but of TXNRD1. *Redox Biology* 62:102703, 2023.
23. PubChem. (1S,3R)-RSL3, CID 1750826. JUMP records RSL3 as JCP2022_087365 (InChIKey TXJZRSRTYPUYRW-UHFFFAOYSA-N, no stereochemistry); board A2 draws that record (`results/rsl3-structure.json`, `figures/structure.py`).
24. JUMP-Target compound annotations, targets of the eight positive controls from the Drug Repurposing Hub (clue.io/repurposing). github.com/jump-cellpainting/JUMP-Target
25. Broad Institute. JUMP Hub, Dataset overview: cell counts in cpg0016 (1,810,840,525 in all: 1,533,879,336 compound, 91,186,488 ORF, 185,774,701 CRISPR; counts include source_7 and exclude source_15 and the pilot datasets; the page's status heading reads 2024/12, and the 2023 preprint [7] planned about 1.6 billion cells once complete). broadinstitute.github.io/jump_hub/explanations/data_description.html, accessed 25 October 2026, re-checked 26 October 2026, unchanged.
26. Pontén J, Saksela E. Two established in vitro cell lines from human mesenchymal tumours. *International Journal of Cancer* 2(5):434–447, 1967. doi:10.1002/ijc.2910020505. (U-2 OS, first called 2T: an osteosarcoma (bone cancer) line from the tibia of a 15-year-old girl, a cancer cell line, per Cellosaurus CVCL_0042 with ATCC HTB-96 and DSMZ ACC-785, checked 25 October 2026.)
27. Cimini BA, Chandrasekaran SN, Kost-Alimova M, et al. Optimizing the Cell Painting assay for image-based profiling. *Nature Protocols* 18(7):1981–2013, 2023. doi:10.1038/s41596-023-00840-9. (U2OS and A549 performed about equally; JUMP chose U2OS for its full dataset by a slim margin, because more public U2OS data existed. Checked against Crossref and the full text, PMC10536784.)
28. The author's experience in industry cell-imaging screens: a screening run cost about $50k and ran three times a week; one cell line checked late ran 17 weeks, about $2.6M (docs/whitepaper.html, Who pays). Months to wait for an answer by asking or re-running is the author's estimate, not a measurement.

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

The papers on slide 02, with the four that are not cited above (Kat Titterton's author position in brackets):

- Ollitrault G, … Titterton K, Ewald JD. Cell Painting and machine learning for mechanistic profiling of hepatotoxic botanicals and their constituents. *bioRxiv*, 12 October 2026. doi:10.64898/2026.10.05.756246 [6th of 7]
- Yanamandra K, … Titterton K, …. Conformation-specific anti-pathological tau antibody raised against AD brain-derived seed-competent tau reduces tau pathology in transgenic mice. *Molecular Neurodegeneration Advances* 2:43, 2026. doi:10.1186/s44477-026-00049-6 [15th of 20]
- Sebastian RM, … Titterton K, …. SynCAR platform for capturing neuronal synaptic proteopathic seeds. *iScience* 29(7):116362, 2026. PMID 42325569 [13th of 18]
- Manos JD, … Titterton K, …. Uncovering specificity of endogenous TAU aggregation in a human iPSC-neuron TAU seeding model. *iScience* 25(1):103658, 2022. PMID 35072001 [11th of 13]

Slide 02's record tiles: 8 peer-reviewed papers (references 1–5 and the Yanamandra, Sebastian and Manos papers above; two in *Nature Communications*, [2] and [4]); 3 granted US patents on toxicity prediction, built on *in vitro* cell-imaging assays, with AxiomBio, Inc. as assignee and the author as a co-inventor: [US 12,367,951 B1](https://patents.google.com/patent/US12367951B1/en) (2025) and [US 12,755,815 B2](https://patents.google.com/patent/US12755815B2/en) (2026), *Optimizing molecule toxicity by replacing target fragments with bioisosteres* (the second's claim 1 is the toxicity-analysis-tree method), and [US 12,437,846 B2](https://patents.google.com/patent/US12437846B2/en) (2025), *Identifying drivers of molecule toxicity using toxicity analysis trees*; the family also holds the published application [US 2025/0284864 A1](https://patents.google.com/patent/US20250284864A1/en), *Predicting toxicity of molecules*, and continuations still pending (front pages read on the USPTO full text, 6 December 2026; the list is `GRANTED_PATENTS` in `figures/coherence.py`); 100,000+ compounds imaged in two Cell Painting datasets whose assay development, QC and data generation the author oversaw at Axiom Bio (CV, macrofluidic.me/resume).

## 6. Documents

Designed companions to the deck, same type and colour, each a web page with a PDF beside it.

| document | web | PDF |
|---|---|---|
| Scientific background and industry position | [`docs/whitepaper.html`](docs/whitepaper.html) | [`docs/whitepaper.pdf`](docs/whitepaper.pdf) |
| Product vision | [`docs/product-vision.html`](docs/product-vision.html) | [`docs/product-vision.pdf`](docs/product-vision.pdf) |
| Roadmap | [`docs/roadmap.html`](docs/roadmap.html) | [`docs/roadmap.pdf`](docs/roadmap.pdf) |
| Competitive and collaborative landscape | [`docs/landscape.html`](docs/landscape.html) | [`docs/landscape.pdf`](docs/landscape.pdf) |
| Brand and design style | [`docs/brand.html`](docs/brand.html) | [`docs/brand.pdf`](docs/brand.pdf) |
| Funder brief | [`docs/funders.html`](docs/funders.html) | not printed |
| Which data should a model team buy? | [`docs/data-fit.html`](docs/data-fit.html) | not printed |

## 7. Files

| file | what |
|---|---|
| `index.html` | the deck: one self-contained page, every slide written by the builders in `figures/` from `results/`, images inlined, fonts from Google Fonts |
| `datum-line-deck.pdf` | static vector PDF, 18 pages, printed from `index.html` by `figures/build_deck_pdf.py`; the click states of 02, 03, 04, 05 and 06 become separate pages |
| `preview.png` | link-preview image: the title slide |
| `docs/` | the documents above, with an index page |
| `analysis/` | the scripts behind every number, with a reproduction guide |
| `results/` | what those scripts wrote: JSON, CSV and a generated summary |
| `figures/` | builders that write the slides and documents from `results/` |

## 8. Colophon

Archivo, IBM Plex Mono, Source Serif 4. Pink `#be1e74` marks one lab, one batch, one point or an outlier; green `#0f8f6c` is the field; decoration is grey (`figures/refine.py` `colour_meaning`). A "lab" is one JUMP data source, which JUMP calls a data-generating centre [7] (a green–magenta pair, chosen to survive red–green colour blindness). Every figure is generated from data, never hand-drawn; every number traces to a results file or a numbered reference. This repository is the source of truth: the builders in `figures/` write the deck and the documents from `results/`.

Kat Titterton, San Francisco

## License

Code in this repository (`analysis/`, `figures/` builders and scripts) is MIT licensed; see [`LICENSE`](LICENSE). The deck, documents, text and figure designs are © 2026 Katherine Titterton, all rights reserved. Data shown comes from the public JUMP Cell Painting dataset (cpg0016), CC0.

## History

Commit messages were reworded on 2026-12-06 to describe the changes only; the files at every commit are unchanged.
