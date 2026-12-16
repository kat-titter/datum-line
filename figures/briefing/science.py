"""Build the control-drift white paper from the native Datum Line document.

Pass the previous docs/whitepaper.html to transform(). Keep the two existing
data figures and the theme. The new plot uses the public by_batch.csv values
rounded to a tenth of a percentage point. The transform does not need a network.
"""
import csv
import re
from pathlib import Path


def _rows(name):
    """Read the checked-in tables, whether built from the repo or a staging tree."""
    for parent in Path(__file__).resolve().parents:
        path = parent / 'analysis' / 'control-drift' / name
        if path.is_file():
            with path.open(encoding='utf-8', newline='') as data:
                return list(csv.DictReader(data))
    raise FileNotFoundError(f'Expected analysis/control-drift/{name}')


def _calibration_table():
    data = {r['method']: r for r in _rows('calibration.csv') if r['scope'] == 'all'}
    labels = [('own_first', 'Lab’s first run'),
              ('other_matched_first', 'Other labs, same number of plates'),
              ('other_first', 'All other labs’ first runs'),
              ('own_prior', 'All earlier runs in the same lab'),
              ('local_F', 'Local statistical model')]
    result = []
    for key, label in labels:
        row = data[key]
        mid, lo, hi = (float(row[col]) for col in ('median_pp', 'p05_pp', 'p95_pp'))
        result.append(f'<tr><td>{label}</td><td>{mid:.2f}</td><td>{lo:.2f}–{hi:.2f}</td></tr>')
    return chr(10).join(result)


def _lab_two():
    runs = sorted((row for row in _rows('by_batch.csv') if row['lab'] == '2'), key=lambda r: int(r['run']))
    if [int(row['run']) for row in runs] != list(range(2, 14)):
        raise ValueError('Expected twelve follow-up runs for lab 2')
    for row in runs:
        date, batch = row['batch'].split('_Batch_')
        yield int(batch), f'{date[:4]}-{date[4:6]}-{date[6:]}', *(100 * float(row[k]) for k in ('median', 'p10', 'p90'))


def _flag_plot():
    parts = ['<svg viewBox="0 0 660 255" width="100%" role="img" '
             'aria-label="Median share of unusual DMSO wells in the twelve follow-up runs of lab 2. '
             'Batch 7 had 8.3% flagged and Batch 11 had 60.0%, the highest share. '
             'Whiskers show the middle 80% of repeated splits." '
             'style="display:block;font-family:Archivo,sans-serif;font-size:15px">']
    for pct in range(0, 81, 20):
        y = 206 - 2.3 * pct
        parts.append(f'<path d="M56 {y}H650" stroke="currentColor" opacity=".18"/>'
                     f'<text x="47" y="{y+5}" fill="currentColor" text-anchor="end">{pct}%</text>')
    for i, (batch, date, mid, lo, hi) in enumerate(_lab_two()):
        x = 78 + 49 * i
        top, bottom = 206 - 2.3 * hi, 206 - 2.3 * lo
        selected = batch in (7, 11)
        colour = 'var(--acc)' if selected else 'var(--mute)'
        parts.append(f'<g transform="translate({x} 0)"><title>Batch {batch} ({date}) · {mid:.1f}% flagged · {lo:.1f}–{hi:.1f}%</title>'
                     f'<rect x="-14" y="{206-2.3*mid}" width="28" height="{2.3*mid}" rx="2" '
                     f'fill="{colour}" opacity="{1 if selected else .55}"/>'
                     f'<path d="M0 {top}V{bottom}M-5 {top}h10M-5 {bottom}h10" stroke="var(--ink)" stroke-width="1.6"/>'
                     f'<text x="0" y="227" text-anchor="middle" fill="{colour}" font-weight="{700 if selected else 500}">{batch}</text>')
        if selected:
            parts.append(f'<text x="0" y="{top-9}" font-weight="700" font-size="17" text-anchor="middle" fill="var(--acc)">{mid:.1f}%</text>')
        parts.append('</g>')
    parts.append('<text x="353" y="250" text-anchor="middle" fill="currentColor">JUMP batch ID in date order</text></svg>')
    return ''.join(parts)


def _original_plot(source, height):
    match = re.search(rf'<svg viewBox="0 0 680 {height}".*?</svg>', source, re.S)
    if not match:
        raise ValueError(f'Expected the original 680 × {height} plot in the white paper')
    return (match[0].replace('#be1e74', 'var(--acc)').replace('#0f8f6c', 'var(--grn)')
            .replace('Plate-centred', 'Plate-centered')
            .replace('Median distance between two plates of one lab against the time between their batches: it rises from 0.63 in the same batch to 4.7 over 13 weeks, and does not level off.',
                     'Median distance between plates in lab 2 rises from 0.63 within a batch to 4.7 more than 13 weeks apart.'))


CSS = """
/* White paper. Preserve the document theme and keep numerical columns aligned. */
.paper h2{line-height:1.18;text-wrap:balance}
.paper h1{text-wrap:balance}
.paper .eyebrow .tagline{text-transform:none;letter-spacing:normal;color:var(--ink)}
.paper .result td:not(:first-child),.paper .result th:not(:first-child){text-align:right;font-variant-numeric:tabular-nums}
.paper .result td:not(:first-child){white-space:nowrap}
.paper .result td:first-child{width:53%}
.paper .result table{margin-bottom:6px}
.paper .result .fighead{margin-bottom:5px}
.paper p,.paper li,.paper figcaption{orphans:3;widows:3}
.paper .refs li{margin-bottom:9px}
.paper .byline a,.paper figcaption a,.paper p a{text-underline-offset:2px}
.paper .result svg{margin-top:8px}
.paper .abstract .lab{font-size:13px;margin:0 0 8px}
.paper p{text-wrap:pretty}
@media (max-width:540px){
  .paper .eyebrow{gap:4px 12px}
  .paper .result th,.paper .result td{padding:7px 4px}
  .paper .result th{font-size:11px;letter-spacing:.02em}
  .paper .result td{font-size:14px}
  .paper figure:not(.result) svg{min-width:480px}
  .paper .result svg text{font-size:18px}
  .paper .plot{overflow-x:auto}
  .paper .result td:first-child{width:auto}
}
@media print{
  .paper{font-size:10.5pt;line-height:1.45}
  .paper h2{margin-top:24px;margin-bottom:10px;font-size:22px;break-after:avoid}
  .paper p{margin-bottom:10px}
  .paper .abstract p{margin:0}
  .paper .lead{font-size:17px}
  .paper .abstract{padding:12px 16px}
  .paper .result svg{max-width:89%;margin:0 auto}
  .paper .mast{margin-bottom:20px;padding-bottom:18px}
  .paper figure{margin:16px 0}
  .paper .tw,.paper .plot{overflow:visible}
  .paper .result table{margin-top:9px;font-size:14px}
  .paper td,.paper th{padding:6px 8px}
  .paper figcaption,.paper .note{font-size:12px;line-height:1.4}
  .paper .refs li,.paper .tw+p{break-inside:avoid}
  .paper .refs{font-size:14px}
}
"""


def transform(s: str) -> str:
    """Rewrite this white paper only. Preserve external wrapper and native styles."""
    if 'id="vehicle-review"' in s:
        return s
    before, sep, body = s.partition('<header class="mast">')
    if not sep or 'White paper' not in body or '</main>' not in body:
        raise ValueError("Expected the Datum Line white paper")
    after = body[body.rindex('</main>'):]
    before = re.sub(r'<title>.*?</title>', '<title>Datum Line · Can we pool this delivery?</title>', before, count=1)
    before = before.replace('</style>', CSS + '</style>', 1).replace('<main>', '<main class="paper">', 1)
    identity = _original_plot(s, 204)
    over_time = _original_plot(s, 260)
    return before + f"""<header class="mast">
<div class="eyebrow"><span>Datum Line · White paper</span><span class="tagline">Confidence with Controls</span></div>
<h1>Can we <span class="grn">pool</span> this delivery?</h1>
<p class="sub">What control wells reveal before two screens are combined</p>
<div class="byline"><a class="back" href="./">← all documents</a> · Katherine Titterton · San Francisco · <a href="patents.html">Patents</a></div>
</header>

<section class="abstract" id="vehicle-review">
<h2 class="lab">The decision</h2>
<p>A lab sends a batch of images with about as many nuclei per field as last month’s. Can the screening team pool the batches? In public data, two batches with nearly identical counts showed strikingly different control profiles. Across 11 labs, a rule based on those profiles tied the count rule when each lab could review just one batch. <b>Use the signal to guide a review. A decision to pool needs evidence that the drug responses still agree.</b></p>
</section>

<h2><span class="num">01</span>Two batches averaged about 165 nuclei per field</h2>
<p>The <a href="https://github.com/jump-cellpainting/datasets">JUMP Cell Painting Consortium</a> imaged the same human cell line, U2OS, in multiple labs. Its images capture structures such as nuclei, mitochondria and the actin cytoskeleton. Each well has a profile of measurements from those images. Wells containing the solvent dimethyl sulfoxide (DMSO) without a drug show what the assay looks like before a treatment effect is added <a class="ref" href="#r1">[1]</a> <a class="ref" href="#r2">[2]</a>.</p>
<p>Five weeks separated Batch 7 and Batch 11 in lab 2. The estimated count rose by just <b>0.57 nuclei per field (+0.34%)</b>. The share of DMSO wells flagged as unusual rose from <b>8.3% to 60.0%</b>.</p>

<figure class="result">
<div class="fighead"><span class="fn">Fig. 1</span> DMSO wells flagged in lab 2</div>
<div class="plot">{_flag_plot()}</div>
<figcaption>Bars show medians over 100 splits of the same wells and baseline plates. Whiskers show the 10th and 90th percentiles. We selected the two highlighted batches after reviewing the <a href="../analysis/control-drift/by_batch.csv">batch summaries</a>.</figcaption>
</figure>
<figure class="result">
<div class="tw"><table><thead><tr><th>JUMP lab 2</th><th>Batch 7</th><th>Batch 11</th></tr></thead><tbody>
<tr><td>Collection date</td><td>26 Jul 2021</td><td>30 Aug 2021</td></tr>
<tr><td>Estimated nuclei per field</td><td>164.45 ± 3.90</td><td>165.02 ± 6.09</td></tr>
<tr><td>Plates</td><td>18</td><td>5</td></tr>
<tr><td>DMSO wells available</td><td>928</td><td>512</td></tr>
<tr><td>DMSO wells scored per split</td><td>72</td><td>20</td></tr>
<tr><td>Drug agreement with baseline</td><td>0.860</td><td>0.628</td></tr>
</tbody></table></div>
<figcaption>Counts show the mean ± 1 SD across equally weighted <a href="../results/cell-count-1053600681.csv">plate means</a>. We calculated changes before rounding. In the <a href="../results/e9-replay.json">JUMP records</a>, 20210726_Batch_7 and 20210830_Batch_11 were the sixth and eleventh runs. Batch 2 (7 June 2021) was the baseline.</figcaption></figure>

<p><b>How similar were the counts?</b> We estimated the number of nuclei per field by doubling the mean nuclear object index in each DMSO well and subtracting one. The historical column name <i>cells_per_well</i> refers to this estimate. An exploratory two-sided Welch test on plate means gave <i>p</i> = 0.852. The 95% confidence interval for Batch 11 minus Batch 7 was −6.85 to +7.98 nuclei per field. The test assumes independent plates and ignores the retrospective choice of batches. It cannot establish equivalence.</p>

<p><b>How the flags work.</b> We used four DMSO wells on each plate to estimate its center and scored four others relative to that center. We trained a one-class support vector machine (SVM) on eight baseline plates to recognize typical wells. Eight separate baseline plates set the cutoff at the 95th percentile of the model’s anomaly scores. This model used no drug labels.</p>
<p>We represented each well with two summary measurements called principal components. They capture <a href="../results/e2-plate-position-1053600681.json">44.5% of the variation</a> in the published data. The projection used information from all runs and labs. The comparison is retrospective. The split ranges reflect repeated sampling of the same runs.</p>
<p><b>What happened to the drugs?</b> For each reference compound we compared its effect on the cell profile with its effect at baseline. We used cosine similarity to measure whether the changes pointed in the same direction. A value of 1 means the directions match exactly. Batch 11 had the lowest average agreement of lab 2’s twelve follow-up batches. Changes in staining, imaging or the cells themselves could all contribute.</p>

<h2><span class="num">02</span>Which batch would you review first?</h2>
<p class="lead">A persuasive example should earn its place against a simpler rule. Counting cells already predicts many bioactivity benchmarks surprisingly well <a class="ref" href="#r3">[3]</a>.</p>
<p>We replayed 118 follow-up runs across 11 labs. For each lab, we asked which single run a reviewer would inspect. We scored a correct choice when it picked the run whose drug responses agreed least with the lab’s first run. A difference can be real even when the assay worked as intended.</p>
<figure class="result">
<div class="fighead"><span class="fn">Table 1</span> One review per lab</div>
<div class="tw"><table><thead><tr><th>Rule for choosing a run</th><th>All runs</th><th>After exclusions</th></tr></thead><tbody>
<tr><td>Largest proportional change in nuclei per field</td><td>5 of 11</td><td>5 of 11</td></tr>
<tr><td>Largest shift in the full DMSO profile</td><td>5 of 11</td><td>6 of 11</td></tr>
</tbody></table></div>
<figcaption>Counts are labs where the rule picked the least consistent run. The last column excludes four runs with weak drug controls, a sensitivity check based on observed outcomes. We ranked runs by <a href="../analysis/control-drift/triage.csv">absolute log change in counts or distance between average profiles</a>. Both compare each run with the first.</figcaption>
</figure>
<p>The rules chose the same run in seven labs. Only the profile rule found the least consistent run in lab 2. Only the count rule did in lab 7. The full-profile rule measures a shift in the average across thousands of features. The SVM in Figure 1 measures how unusual individual wells look relative to each plate’s center.</p>
<p><b>When counts were similar, did the flags help?</b> Among <a href="../analysis/control-drift/pairs.csv">226 within-lab pairs</a> with counts within 5% of each other, the run with more SVM flags had lower drug agreement in 140 pairs (62%). Tightening the tolerance to 1% gave 30 of 53 (57%). We excluded ties. Lab 5 supplied 129 of the 226 pairs and individual runs appear repeatedly. These comparisons cannot establish how often a future alert will be right.</p>
<p>We evaluated seven compounds selected for cross-lab agreement, six in lab 9. The first run follows the recorded order, which may differ from chronological order at three sites. Both the flags and drug scores can depend on some of the same vehicle data.</p>

<h2><span class="num">03</span>Is a larger reference worth sharing?</h2>
<p>A team with a short history could borrow other labs’ DMSO wells to set its threshold. Does the variety of labs help, or does the larger collection simply give a more precise estimate?</p>
<p>We tested a separate score that accounts for the variation and correlation of the two coordinates within each batch. We kept the same 6,584 vehicle wells per split and changed only how we set the threshold. We wanted 5% of vehicle wells to cross it. If 8% did, the absolute error was three percentage points.</p>
<figure class="result">
<div class="fighead"><span class="fn">Table 2</span> Distance from the 5% target in percentage points</div>
<div class="tw"><table><thead><tr><th>Threshold source</th><th>Error</th><th>Middle 90% of splits</th></tr></thead><tbody>
{_calibration_table()}
</tbody></table></div>
<figcaption>Lower is better. Each number in the middle column is the median across 100 splits of the mean absolute error, giving each lab equal weight. The matched comparison averages errors over 100 outside samples per split. See the <a href="../analysis/control-drift/calibration.csv">scores</a> and <a href="../analysis/control-drift/calibration.py">calculation</a>.</figcaption>
</figure>
<p><b>The apparent advantage disappeared at equal plate count.</b> Using the entire outside collection reduced error compared with one local run. A lab’s own history performed about as well. The local model used an F distribution for squared Mahalanobis distance, assuming independent, normally distributed residuals. All five methods used the same projection across labs.</p>
<p>Reaching the target on vehicle wells tells us how often they raise an alert. A method could achieve that rate and erase meaningful differences between drugs. We need a second test for that risk.</p>

<h2><span class="num">04</span>What changes before normalization?</h2>
<p>Suppose a change in the cells or imaging shifts every well by the same amount. Subtracting the plate’s average vehicle profile removes that common shift. The drug response can still depend on the state of the cells when they received the drug.</p>
<div class="eq" aria-label="The measured effect is the treated profile minus the vehicle profile. The effect may depend on cell state."><span class="m">Δ(s) = x<sub>treated</sub>(s) − x<sub>vehicle</sub>(s)</span></div>
<p>Here <span class="m">s</span> denotes the state of the assay. Keep the original measurements so a reviewer can see what changed. Use a separate copy to test whether normalization makes the drug effects easier to compare <a class="ref" href="#r4">[4]</a>.</p>
<figure>
<div class="fighead"><span class="fn">Fig. 2</span> A model can identify a lab from its vehicle wells</div>
<div class="plot">{identity}</div>
<figcaption>We averaged the classification rate across 11 labs, holding out entire plates. The <a href="../results/e1.json">full analysis</a> used 93,228 wells and 3,773 features. The <a href="../results/e1-redteam.json">other tests</a> used 29,943 wells. Lab identity can reflect technical differences as well as biology.</figcaption>
</figure>
<p><b>What the classifier learns.</b> Its job is to name the lab that supplied each well. We test it on plates it has never seen. With eleven labs, guessing at random gives 9.1% accuracy on average. The model can do much better simply because the labs differ. That tells us nothing yet about which lab, if any, has a problem.</p>
<p><b>What an easier comparison can hide.</b> In a <a href="../results/e20-alignment-by-labs.json">separate test</a>, we aligned profiles using one group of DMSO wells and scored another. The linear classifier identified the lab with 11.8% balanced accuracy. Giving it the square of each measurement as well raised accuracy to 44.3%. Two labs can have similar average profiles yet differ in how widely their wells vary.</p>
<p>For a screening team the more immediate question is whether a lab still looks like <em>itself</em>. In lab 2, even plates collected under the same assay name looked progressively less alike as the interval between runs grew.</p>
<figure>
<div class="fighead"><span class="fn">Fig. 3</span> Plates from lab 2 differed more as time passed</div>
<div class="plot">{over_time}</div>
<figcaption>Each point shows the median distance between two plates’ average DMSO profiles, in units of variation within plates. The bars cover the middle half of pairwise distances. The <a href="../results/e1b-drift-source_2.json">219 plates</a> came from 13 runs between June and October 2021. The same plate can enter several pairs.</figcaption>
</figure>
<p>Within labs, greater drift from the first run accompanied lower agreement with its drug responses. The <a href="../results/e10-certificate-predicts-answer.json">rank correlation</a> was −0.71 across 118 follow-ups. Using separate DMSO wells to measure drift and drug effects gave −0.72. This association leaves open whether drift caused the change or whether a warning beats the count rule.</p>
<p>In another check, we flagged a batch when most plates looked closer to another lab’s center than to their own lab’s first run. This rule flagged <a href="../results/e9-replay.json">six of 129 runs</a>. It flagged only one of <a href="../results/e11-known-answer.json">four runs in lab 3</a> with unusually weak positive controls across 65 plates. Vehicle wells alone can miss a loss of drug response.</p>

<h2><span class="num">05</span>Can a model still recognize the drugs?</h2>
<p>We used DMSO profiles to align the centers and patterns of variation across labs, then applied the same transformation to treated wells. After excluding the four runs with weak positive controls, average agreement on the same drugs across labs rose from 0.761 with local scaling to 0.782 with alignment. Agreement improved in <a href="../results/e12-field-normalization.json">107 of 125 runs</a>. Within a lab, agreement with its first run barely changed.</p>
<p>A harder test removed AMG900, the strongest reference compound. We trained a model to identify the remaining compounds using labeled wells from one lab at a time and tested it in a different lab. With alignment, average <a href="../results/e21-auc-lift.json">ROC AUC</a> rose from <b>0.854 to 0.893</b> across 11 held-out labs. This measure asks how often a well from a given drug ranks above one from a different drug. Chance is 0.5.</p>
<p>Both approaches already used a common projection learned from ten labs’ DMSO wells. These results measure the effect of alignment within that projection. They leave open how much sharing the reference adds over a completely local analysis. The <a href="../results/e22-variance-by-factor.json">control compounds occupied fixed well positions</a>, so a model could also learn where a well sits. A stronger test would change positions across labs and reserve compounds never used to choose the method.</p>

<h2><span class="num">06</span>What would justify a hold?</h2>
<p class="lead">Before the next delivery, agree on the biological result that must survive pooling. Then record the decision before learning the outcome.</p>
<div class="tw"><table><thead><tr><th>Decision</th><th>Evidence to record</th></tr></thead><tbody>
<tr><td><b>Pool</b></td><td>The delivery meets the agreed quality checks and the relevant reference responses reproduce within tolerance.</td></tr>
<tr><td><b>Investigate</b></td><td>Control profiles changed. Identify the affected plates and features, check acquisition records and compare the drug controls.</td></tr>
<tr><td><b>Hold</b></td><td>A required response fails to reproduce, or the evidence needed to judge compatibility is missing. Keep the delivery separate pending review.</td></tr>
</tbody></table></div>
<p>These are proposed decisions for a prospective evaluation. Start with a partner’s usual checks, cell count and local history. Keep the treated wells fixed. Give the competing method only additional vehicle profiles from other labs, with a comparison matched for plate count. Learn every transformation without access to the future test runs.</p>
<p>At the same review budget, count additional problems confirmed per 100 deliveries, unnecessary repeats and reproducible hits retained. Audit a random sample of unflagged runs to count missed problems. An independent <a href="https://zenodo.org/records/17067683">hepatocyte dataset</a> offers a separate check that correction preserves subtle drug responses across doses <a class="ref" href="#r5">[5]</a>.</p>
<p>See the <a href="product-vision.html">proposed delivery report</a> and the <a href="../analysis/control-drift/README.md">reproduction guide</a> for the public analysis.</p>

<h2 class="refs-h">References</h2>
<ol class="refs">
<li id="r1">Bray MA, Singh S, Han H, et al. <a href="https://doi.org/10.1038/nprot.2016.105">Cell Painting, a high-content image-based assay for morphological profiling using multiplexed fluorescent dyes</a>. <i>Nature Protocols</i> (2016).</li>
<li id="r2">Chandrasekaran SN, et al. <a href="https://pubmed.ncbi.nlm.nih.gov/43060252/">JUMP Cell Painting chemical dataset</a>. <i>bioRxiv</i> (2026 revision). <a href="https://github.com/jump-cellpainting/datasets/tree/016e865fa0691244e0860943e41c7d6a88ed2580/metadata">Plate and well annotations</a>.</li>
<li id="r3">Seal S, Dee W, Shah A, et al. <a href="https://doi.org/10.1038/s41467-026-68725-5">Counting cells can accurately predict small-molecule bioactivity benchmarks</a>. <i>Nature Communications</i> (2026). See Figure 6 for dose-dependent responses.</li>
<li id="r4">Arevalo J, Su E, Ewald JD, et al. <a href="https://doi.org/10.1038/s41467-024-50613-5">Evaluating batch correction methods for image-based cell profiling</a>. <i>Nature Communications</i> (2024).</li>
<li id="r5">Ewald JD, Titterton KL, et al. <a href="https://doi.org/10.1016/j.cels.2026.101566">Cell Painting for cytotoxicity and mode-of-action analysis in primary human hepatocytes</a>. <i>Cell Systems</i> (2026).</li>
</ol>
""" + after
