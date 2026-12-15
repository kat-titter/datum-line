# Why AMG 900 enlarges nuclei

The [mechanism page](https://kat-titter.github.io/datum-line/explainers/amg900/) accompanies the AMG 900 comparison in the [Datum Line deck](../../index.html).

## Editing and printing

Edit `index.html` directly. The document includes the SVG drawings, structure, measured plots, references and print styles. Figure 6 links to the existing PNGs under [median-cell](../../figures/assets/median-cell/). The only external presentation dependency is the optional Geist font stylesheet. No build or JavaScript is needed. Earlier versions were assembled outside the repository. Running the old external builder over this file would overwrite the current article.

Open the file within a checkout or serve the repository root with `python3 -m http.server` and visit `/explainers/amg900/`. Check both colour schemes, narrow screens and print preview. For a PDF, choose A4 at 100% and turn off the browser’s own headers and footers. The print stylesheet supplies page numbers and keeps each figure with its caption.

## Figure provenance

- Figures 1–3 are original SVG schematics. Reusable shapes are in the opening SVG definitions. The protein pocket illustrates ATP competition without specifying a binding pose. The microscopy endpoints cannot identify the responsible kinase or reconstruct the history of an individual cell.
- Figures 4–5 retain the distribution curves and point coordinates from the pilot analysis on JUMP plate BR00116991 (source_4, 2020_11_04_CPJUMP1). The two DMSO wells G09 and N07 contributed 850 nuclei. N09 at 10 µM AMG 900 contributed 242. Three fields per well are subsamples. The analyses are descriptive, with no treatment-level significance test. Figure 4 uses the control fluorescence mode as its unit. Figure 5 uses the control median for each ratio.
- Figure 6 reuses the six 90 µm single-cell crops from the deck, produced by [e18](../../analysis/e18_median_cell.py) from CC0 JUMP images. See [crop metadata](../../results/e18-median-cell.json). The white scale bar spans 20/90 of the crop. Sources 7, 8 and 15 correspond to the lowest, middle and highest median ratios in the separate [e19 analysis](../../results/e19-rank-order.json) of 1,829 plates at 5 µM. The ratios describe the full set of plates, not the six individual images.
- Figure 7 retains the RDKit structure derived from PubChem CID 24856041. The three biochemical IC₅₀ values come from Payton et al. (2010), Figure 1A.

Earlier icon sources and licence information remain in `assets/icons/SOURCE.txt` for the historical artwork.
