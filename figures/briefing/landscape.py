"""Update the competitive landscape. Preserve the published scenarios and citation numbers."""
from pathlib import Path
import re
import csv

BASE = Path(__file__).resolve().parent
SCREENER = "https://www.genedata.com/screener/assay-data-management"
EVOTEC = "https://www.genedata.com/resources/learn/details/case-study/real-time-monitoring-of-high-throughput-assay-performance-at-evotec"
MORPH = "https://arxiv.org/abs/2605.15383"
CODE = "https://github.com/microsoft/MorphoHELM"
TVN = "https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1012463"


def table(head, rows):
    h = ''.join(f'<th scope="col">{x}</th>' for x in head)
    r = ''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>\n' for row in rows)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>\n'


def calibration():
    """Read public, lab-weighted absolute errors for all eleven sites."""
    fields = [('First run at this lab','own_first'),
              ('Other labs’ first runs, matched for plate count','other_matched_first'),
              ('Other labs’ first runs, all plates','other_first'),
              ('Earlier runs at this lab','own_prior'),
              ('Local statistical model (F distribution)','local_F')]
    data = Path('analysis/control-drift/calibration.csv')
    src = next((folder/data for folder in (BASE.parent.parent, BASE, Path.cwd()) if (folder/data).exists()), None)
    if src is None:
        raise FileNotFoundError(data)
    with src.open(encoding='utf-8') as f:
        values={r['method']:r for r in csv.DictReader(f) if r['scope']=='all'}
    assert all(v['splits']=='100' and v['labs']=='11' for v in values.values())
    rows=[(name, format(float(values[key]['median_pp']),'.2f')) for name,key in fields]
    return table(('Where the threshold came from','Error (percentage points)'),rows)


def transform(s:str)->str:
    if 'id="transfer-comparison"' in s:
        return s
    old=s
    url={label:href for href,label in re.findall(r'<a [^>]*?href="([^"]+)"[^>]*>([^<]*)</a>',s)}
    def link(label):
        return f'<a href="{url[label]}">{label}</a>'
    # Preserve the original financial schedules verbatim apart from the description of adoption.
    schedule=lambda start: re.search(r'<div class="tw"><table>.*?</table></div>',s.split(start,1)[1],re.S).group()
    market=schedule('<h2>The market, bottom up</h2>').replace('Serviceable, per year, at full adoption','Annual total if all assumed buyers subscribe')
    plan=schedule('<h2>What the plan costs</h2>')
    # Keep [13] onward stable. Source 12 now documents historical assay monitoring.
    sources=s.split('<h2>Sources</h2>',1)[1].split('<ol>',1)[1].split('</ol>',1)[0]
    refs=re.findall(r'<li\b[^>]*>.*?</li>',sources,re.S)
    assert len(refs)==45
    refs[11]=f'<li>Genedata Screener. <a href="{SCREENER}">Assay Performance Monitoring</a>. Historical session, plate and sample metrics.</li>'
    refs.extend([
        f'<li>Hayir E, Crawford L and Lu AX. <a href="{MORPH}">MorphoHELM</a>. Benchmark for microscopy representations, 2026 preprint.</li>',
        f'<li>Microsoft Research. <a href="{CODE}">MorphoHELM evaluation code</a>. Normalization profiles, retrieval and enrichment tasks.</li>',
        f'<li>Genedata. <a href="{EVOTEC}">Real-time monitoring of high-throughput assay performance at Evotec</a>. Vendor case study.</li>',
        f'<li><a href="{TVN}">Building, benchmarking, and exploring perturbative maps of transcriptional and morphological data</a>. PLOS Computational Biology. See the RxRx3 normalization methods.</li>',
    ])
    intro=s[:s.index('<h1>')]+'''<h1>What would a sponsor <span class="grn">pay for?</span></h1>
<p class="sub">Which checks matter when a screen changes labs?</p>'''+s[s.index('<div class="byline">'):s.index('</header>')+9]
    out=[intro]
    out.append(f'''
<p class="lead" id="transfer-comparison">A partner lab sends another batch of cell images. The plates passed its checks. The scientist receiving them needs to decide whether to pool the batch with the last screen, review specific plates or hold the delivery.</p>
<p>The first comparison is with the sponsor’s existing quality control (QC). Genedata Screener already compares new results with historical plate and sample metrics [12]. Genedata reports that Evotec uses real-time monitoring and alerts [48]. A sponsor with enough local history may already have what it needs.</p>
<p>Datum Line would compare the partner’s solvent-only wells with prior deliveries and a matched group of outside labs. The buyer would receive a list of plates to review, the features that moved and the evidence for combining the screens. The test is whether those comparisons change the right decisions.</p>
<p>See the <a href="whitepaper.html">scientific evidence</a> and the <a href="product-vision.html">proposed handoff report</a>.</p>
<h2>What a team can use today</h2>
''')
    out.append(table(['Alternative','What it measures','Test at handoff'],[
        ('Cell count [16]','Change in estimated cells per well','Does the image profile flag a problem that counts miss?'),
        ('Genedata Screener [12, 48]','Assay trends against prior runs','Does an outside reference improve on the sponsor’s existing alerts?'),
        ('Local control normalization','Differences from vehicle wells on this plate or in this batch','Does the comparison still work on a new instrument?'),
        ('Typical variation normalization (TVN) [49]','Variation learned from controls across batches','Does sharing controls outperform the same method on local history?'),
        ('MorphoHELM [46, 47]','How well image features recover biology as technical variation changes','Which representation holds up when the partner lab changes?'),
        ('Datum Line, proposed','Drift relative to local history and comparable outside labs','Does an independent review catch more confirmed problems at the same review budget?')
    ]))
    out.append('''
<h2>Local history is a strong alternative</h2>
<p><b>One review per lab.</b> In a retrospective comparison of 118 follow-up runs from 11 JUMP labs, cell count and vehicle-profile drift each picked the run with the lowest agreement to the first run’s drug responses in <b>5 of 11 labs</b>. The two rules chose the same run in seven labs. Excluding four runs with failed positive controls changed the result to six labs for profile drift and five for count. Low agreement warrants review. It does not prove the assay failed.</p>
<p><b>A separate calibration test.</b> We asked how close each threshold came to flagging 5% of solvent-only wells. All methods scored the same 6,584 dimethyl sulfoxide (DMSO) wells per split. Only the source of the threshold varied. Lower error is better.</p>
''')
    out.append(calibration())
    out.append('''
<p class="note">Each split weights the 11 labs equally. We averaged absolute flag-rate errors across labs in each split and report the median across 100 splits. For matched samples we averaged absolute errors over 100 draws of outside plates per split. All methods shared two principal components fitted across labs. See the <a href="../analysis/control-drift/triage.csv">review results</a> and <a href="../analysis/control-drift/calibration.csv">calibration results</a>.</p>
<p>The full outside pool improved calibration relative to one local run. <b>The advantage disappeared at equal plate counts.</b> Local history and a statistical model performed about as well as the large pool. This test measures how often vehicle wells trigger alerts. It cannot tell us whether a real drug effect survived correction.</p>
<p>A useful next test would hold the number of plates and wells constant, vary the number of contributing labs and evaluate new sites with a frozen model. Score the same incoming batches with the sponsor’s existing rules, cell count, local history and the external reference. Keep the original drift measurement visible. Use blinded reference compounds and independent repeats to check whether the corrected data retain useful responses.</p>
<h2>Who pays for the next delivery?</h2>
<p>Ask the sponsor and its contract research organization (CRO) to record their usual decision before seeing a report. Give both approaches the same review budget. Have a reviewer who did not build the score adjudicate disputed runs and audit a random sample of unflagged deliveries.</p>
<p>Count additional confirmed problems caught per 100 deliveries, unnecessary repeats, analyst hours and confirmed hits retained per 100 follow-ups. Agree on the minimum benefit before the first comparison. If the local workflow performs as well, the sponsor has little reason to subscribe.</p>
<p>Recurring value would come from checking each new delivery against a documented reference, tracking changes in hardware and processing, and rerunning the same tests when a model changes. A paid second delivery tests whether the record is useful enough to keep.</p>
<h2>Six questions at transfer</h2>
''')
    out.append(table(['Question','Evidence to request'],[
        ('Is this the intended cell line?','Short tandem repeat (STR) profile and authentication record [1–4]'),
        ('Was contamination checked?','Test results, dates and the supplier’s lot certificate [1–3]'),
        ('Did the plate perform as expected?','Control separation, cell counts and the lab’s usual plate checks'),
        ('Did the baseline change?','DMSO profiles before correction, local history and an external comparison'),
        ('Did the biological response transfer?','Blinded, repeated drug responses across sites and plate layouts'),
        ('Can the data be pooled for this model?','A test on an unseen site with and without the delivery, using the same evaluation set')
    ]))
    out.append('''
<h2>Potential collaborators</h2>
<p>These are proposed roles. Listing an organization or using its public data does not imply a partnership.</p>
''')
    out.append(table(['Group','Contribution','Reason to participate'],[
        ('JUMP and the Broad Imaging Platform','Public U2OS control data from 11 labs [13, 22]','An independent test of cross-site transfer'),
        ('Academic labs and imaging cores','Control images, acquisition settings and plate maps','An initial comparison for a new cell line or instrument'),
        ('Sponsors and CROs','Repeated deliveries and independently reviewed outcomes','Fewer unnecessary repeats and faster resolution of disputed batches'),
        ('Cell banks and STR providers','Lot, passage and authentication records','Evidence on how cell behaviour changes after release'),
        ('Instrument makers','Acquisition metadata and reference images','Comparison across instrument models and settings'),
        ('Model developers','Frozen encoders and analysis methods','A repeatable test on sites excluded from training')
    ]))
    out.append(f'''
<h2>Identity and contamination testing</h2>
<p>ATCC compares a human cell line’s STR fingerprint with a reference and offers mycoplasma testing [1–3]. Two cultures can match the same fingerprint and respond differently after passaging. ATCC describes such a difference in LNCaP cells. A drift alert would complement those tests. It cannot authenticate a line or diagnose contamination.</p>
<p>{link('ATCC services')} · {link('STR method')} · {link('ATCC blog')}</p>
<h2>Live-cell and label-free instruments</h2>
<p>Sartorius offers a pretrained live/dead classifier and an option to train on a plate’s own control wells [5–7]. The relevant test is whether a change in instrument or acquisition settings alters a sponsor’s decision about the same sample. Existing brightfield images may support that check after independent validation.</p>
<p>{link('Sartorius Incucyte')} · {link('AI Cell Health')} · {link('Label-free classification')} · {link('v2024B')}</p>
<h2>Phenomics platforms and batch correction</h2>
<p>{link('Recursion')} released OpenPhenom-S/16 [8, 9]. A published RxRx3 comparison uses controls to estimate the axes, scale and covariance of batch variation [49]. This gives a team a practical baseline for testing the incremental value of an external reference. {link('Ardigen phenAID')} compares image profiles with annotated compounds to help interpret a response [10, 11].</p>
<p>{link('Recursion release')} · {link('OpenPhenom model card')} · {link('JUMP explorer')}</p>
<h2>Open data and independent benchmarks</h2>
<p>{link('JUMP')} enables comparisons of U2OS images from different sites [13]. In a ten-method <a href="{url['batch correction']}">batch correction study</a>, Harmony and Seurat RPCA consistently ranked among the top three across five scenarios [14]. {link('WILDS')} includes a test across microscopy experiments [15].</p>
<p><a href="{MORPH}">MorphoHELM</a> evaluates replicate retrieval and biological enrichment as batch effects change [46, 47]. Its main normalization uses all wells for the first plate-level scaling step. A service that sees only DMSO at a new lab should report a separate result for that restriction.</p>
<p>{link('Seal et al. (Nature Communications, 2026)')} showed why a count-only comparison matters. Changes in cell number predict many benchmark labels. Rich image profiles did better on a selected set of 24 protein-target assays [16]. The endpoint determines which features earn their cost.</p>
<h2>Consortia and pooled data</h2>
<p>These programs offer different ways to test transfer. The last column lists a question for a sponsor evaluating a new data source.</p>
''')
    out.append(table(['Effort','Public work','Question for the sponsor'],[
        ('OASIS [23, 24]','HESI and the Broad combine imaging, transcriptomics and proteomics for liver safety across about 1,500 shared compounds.','Which effects reproduce in an independent lab?'),
        ('VISTA [25]','The Broad and Toronto use pooled imaging to look for drugs that reverse rare-disease phenotypes.','Does a signal survive a change of imaging platform?'),
        ('EU-OPENSCREEN [26]','Four sites profiled 2,464 compounds in HepG2. One also profiled U2OS.','Does a reference from three sites improve the result at the fourth?'),
        ('Apheris [27–30]','Networks support collaborative modelling in structural biology, drug disposition and antibody development while keeping data local.','Which checks can run at each site before training?'),
        ('Lilly TuneLab [31]','Partners can apply models trained on Lilly data to their own drug discovery projects.','Does a new partner’s data improve predictions?'),
        ('OpenADMET [32]','Open data and blinded challenges test predictions of drug disposition and toxicity.','Can a similar blinded test measure the value of new images?'),
        ('Polaris [33]','Public curation checks support dataset and benchmark certification.','Which records document how the originating assay performed?'),
        ('LIGAND-AI [34]','A multi-partner project plans large-scale protein binding measurements.','Can those measurements independently verify an imaging result?')
    ]))
    out.append('<h2>Cell models, imaging and automated labs</h2>')
    out.append(table(['Effort','Public work','Relevant comparison'],[
        ('Virtual Biology Initiative [35]','Biohub and collaborators announced $1.8B in funding, data and computing for foundational biology data.','Shared identifiers and standards for comparing sites'),
        ('Arc Institute [36]','The Virtual Cell Challenge tests perturbation predictions in unseen cell contexts.','Transfer to a cell context absent from training'),
        ('CellVoyant, Stately Bio, Precigenetics [37–39]','These teams use live-cell measurements for differentiation, cell identification or chemical profiling.','Performance on a new instrument at another site'),
        ('Lila Sciences and Medra [40, 41]','Automated labs integrate experimental execution and analysis.','The number of unnecessary stops for each genuine issue detected'),
        ('GPT-Rosalind and Claude Science [42, 43]','Software supports scientific analysis and laboratory workflows.','Whether a model can trace a decision back to the underlying wells')
    ]))
    out.append(f'''
<h2>Standards and reference materials</h2>
<p>ATCC and NIST tested mouse STR profiling across ten labs [4]. A behavioural reference would need its own inter-lab validation. One open question is whether the same physical material must travel between labs to separate changes in cells from changes in measurement.</p>
<p>A 2015 study estimated US losses from irreproducible preclinical research at $28B per year [17]. That estimate spans many causes. It cannot establish a budget for imaging QC. The FDA’s 2026 terminology rule [44] and NIH’s organoid standardization work [45] provide context for comparing cell models. Neither establishes demand for this service.</p>
<p>{link('ATCC standards')} · {link('PLoS Biology')} · {link('Science News')}</p>
<h2>Who else could offer the comparison?</h2>
<p>Independent evaluation depends on who sets the threshold, who sees the outcomes and who benefits from a pass. A nonprofit could publish the scoring rules, freeze the reference for each comparison and charge the same fee regardless of the result. Other providers could adopt the same safeguards.</p>
''')
    out.append(table(['Potential provider','What it could offer','What a buyer should verify'],[
        ('Instrument vendor','Monitoring across installations','Coverage of other vendors’ instruments'),
        ('Recursion or another imaging platform','A reference from existing profiles','How closely those cell lines and conditions match the new lab'),
        ('ATCC or another cell bank','A phenotype record alongside identity','Follow-up after the cells leave the bank'),
        ('Broad, OASIS or VISTA','A public reference and test panel','Update frequency and coverage beyond the study'),
        ('Industry network or national initiative [35]','Shared benchmarks and independent review','Whether outside labs can participate and results can be audited')
    ]))
    out.append('''
<p>If an existing network can run the same test and support outside labs, contributing the method there may cost less than operating another service.</p>
<h2>Market scenarios</h2>
<p>The table models full adoption by assumed groups of buyers. Published estimates of the broader screening market range from $1.8B in 2025 to $3.4B in 2024 [L1, L2]. They include instruments. Neither those estimates nor the consortium and adoption studies [L3, L4] tell us how many sponsors would buy a handoff review.</p>
<p>The scenarios charge teams screening a few lines by cell line and quarter. Large panels use an annual site licence. Separate rows model purchased datasets and benchmark participation. Academic contributors pay no fee in this model.</p>
''')
    out.append(market)
    out.append('''
<p>At 10% adoption, the base scenario yields about $8.4M a year. The estimate assumes no double-counting across contracts. The illustrative $2.6M cost of repeating a screen assumes the whole screen must be rerun. Actual savings depend on how many plates the review changes. Test both the price and the number of eligible handoffs against actual purchasing decisions.</p>
<h2>What the plan costs</h2>
<p>The proposed 18-month plan budgets about $0.88M. Doubling that estimate for contingencies gives a funding request of about $1.77M. The plan assumes access to partner labs or a CRO. The benchmark is included in the budget.</p>
''')
    out.append(plan)
    out.append('''
<h2>Partner labs</h2>
<p>U2OS has an existing public reference. A lab starting with another cell line can track its own history first. External comparison needs another lab using comparable conditions and enough independent observations to estimate uncertainty.</p>
<h2>Risks and decisions</h2>
''')
    out.append(table(['Risk','How to test it'],[
        ('Too little history','Start with an assay already represented in public data. Report insufficient coverage where appropriate.'),
        ('Instrument changes look like biological drift','Compare matched samples across instruments. Test biological responses independently.'),
        ('Brightfield images lose important information','Compare paired brightfield and fluorescent images on the same held-out batches.'),
        ('An old reference becomes misleading','Test by acquisition date and report when the reference was last validated.'),
        ('Partners cannot share images','Run the comparison locally and exchange only approved control summaries.'),
        ('An existing provider offers the same service','Compare costs and outcomes on the same incoming batches. Use the existing service if it performs as well.'),
        ('The buyer does not renew','Record decisions, repeats avoided and time spent. A second purchase tests the value of continuing.')
    ]))
    out.append('<h2>Sources</h2>\n<p>Vendor pages describe advertised features. Case studies describe individual deployments. The comparisons and pricing scenarios above are proposals for evaluation.</p>\n<ol>\n')
    out.extend(r+'\n' for r in refs)
    out.append('</ol></main></body></html>\n')
    result=''.join(out)
    result=result.replace('</style>', '''
.d-land li{overflow-wrap:anywhere}
.d-land .tw{overscroll-behavior-inline:contain}
.d-land td,.d-land th{overflow-wrap:break-word}
.d-land .tw table{font-variant-numeric:tabular-nums}
@media screen and (max-width:520px){.d-land .tw table:has(th:nth-child(3)){min-width:530px}.d-land h2{line-height:1.2}}
@media print{.d-land li{break-inside:avoid}.d-land .tw{overflow:visible}.d-land th{letter-spacing:.025em}.d-land tr{break-inside:avoid}.d-land thead{display:table-header-group}.d-land thead + tbody tr:first-child{break-before:avoid}}
</style>''',1)
    originals=set(re.findall(r'href="([^"]*)"',old))
    updated=set(re.findall(r'href="([^"]*)"',result))
    assert originals-updated=={url['biopharmatrend']},originals-updated
    return result
