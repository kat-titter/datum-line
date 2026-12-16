"""Update two existing Datum Line documents, retaining their native typography and worked examples."""
import re

STYLE = """<style id="dl-product-evidence">
.d-vision h1,.d-fit h1,.d-vision h2,.d-fit h2,.d-vision .sub,.d-fit .sub{text-wrap:balance}
.d-vision h1 span,.d-fit h1 span,.d-vision .sub span,.d-fit .sub span{white-space:normal}
.d-vision h2,.d-fit h2{line-height:1.16}
.d-vision p,.d-fit p{text-wrap:pretty}
.d-vision .doors3 .ph,.d-fit .fit3 .ph{gap:9px}
.d-vision .doors3 .ln,.d-fit .fit3 .ln{font-size:15px;line-height:1.4}
.d-vision .measure,.d-fit .measure{font-variant-numeric:tabular-nums}
.measure td:not(:first-child),.measure th:not(:first-child){text-align:right}
.d-vision .measure tbody th,.d-fit .measure tbody th{color:var(--ink);text-transform:none;letter-spacing:normal;font:500 15px/1.35 Archivo,sans-serif;border-bottom:1px solid var(--rule);vertical-align:top}
.d-vision .measure td,.d-fit .measure td{white-space:nowrap}
.d-vision .fighead,.d-fit .fighead{line-height:1.35}
.d-vision .tw table,.d-fit .tw table{margin:8px 0 10px}
.d-vision .tw,.d-fit .tw{margin-bottom:12px}
.d-vision li,.d-fit li{margin-bottom:9px}
.d-vision .refs,.d-fit .refs{overflow-wrap:anywhere}
.d-vision strong,.d-fit strong{color:var(--ink);font-weight:600}
.d-fit .eq{font-variant-numeric:tabular-nums}
.d-vision figcaption,.d-fit figcaption{overflow-wrap:anywhere}
.d-fit .tw table td,.d-fit .tw table th,.d-vision .tw table th{overflow-wrap:normal}
@media screen and (max-width:560px){
.d-fit .eq{font-size:17px;justify-content:start}
.d-fit .eq .gap{display:none}
.d-fit .eq>span{flex-basis:100%}
.d-fit .tw th,.d-vision .tw th{font-size:11px;letter-spacing:.02em;padding:8px 6px}
.d-fit .tw td,.d-vision .tw td{padding:9px 6px;font-size:14px}
.d-fit .tw table,.d-vision .tw table{min-width:300px}
}
@media print{.d-vision .tw,.d-fit .tw{overflow:visible}
.d-vision .doors3,.d-fit .fit3,.d-vision .abstract,.d-fit .abstract{break-inside:avoid}
.d-vision p,.d-fit p{widows:2;orphans:2}
.d-vision .fighead,.d-fit .fighead{break-after:avoid}
.d-vision .tw,.d-fit .tw{break-before:auto}
.d-vision .tw td,.d-fit .tw td,.d-vision .measure tbody th,.d-fit .measure tbody th{font-size:10.5pt}
.d-vision h2,.d-fit h2{margin-top:28px}
}
</style>"""

def _table(head, rows, numeric=False):
    tag='th' if numeric else 'td'
    attr=' scope="row"' if numeric else ''
    css=' class="measure"' if numeric else ''
    return ('<div class="tw"><table'+css+'><thead><tr>'+
            ''.join(f'<th scope="col">{c}</th>' for c in head)+'</tr></thead><tbody>\n'+
            '\n'.join(f'<tr><{tag}{attr}>{r[0]}</{tag}>'+''.join(f'<td>{v}</td>' for v in r[1:])+'</tr>' for r in rows)+
            '\n</tbody></table></div>')

def _figure(n, title, body, note):
    return f'<figure><div class="fighead"><span class="fn">Fig. {n}</span> {title}</div>\n{body}\n<figcaption>{note}</figcaption></figure>'

def _heading(n,label,anchor):
    return f'<h2 id="{anchor}"><span class="num">{n:02d}</span>{label}</h2>'

def _cards(rows,cls='doors3'):
    return '<div class="'+cls+'">'+''.join('<div class="ph"><b>'+k+'</b><span class="ln">'+v+'</span></div>' for k,v in rows)+'</div>'

def _page(s,title,subtitle,body):
    head=s[:s.index('<h1>')].replace('</head>',STYLE+'</head>')
    byline=s[s.index('<div class="byline"'):s.index('</header>')]
    return f'{head}<h1>{title}</h1><p class="sub">{subtitle}</p>{byline}</header>\n{body.strip()}\n</main></body></html>\n'

def _vision(s):
    actions=_cards([
        ('Pool','The batch meets the agreed checks for this use. Record which plates can join the earlier screen.'),
        ('Investigate','The controls shifted. Review the affected plates and compare their images with matched earlier plates.'),
        ('Hold','The reference is too small or the drug check failed. Keep the batch separate until the partner can resolve it.')])
    runs=_figure(1,'How the two batches compare',_table(
        ['JUMP lab 2','Batch 7','Batch 11'],
        [('Collection date','26 Jul 2021','30 Aug 2021'),
         ('Estimated nuclei per field','164.45 ± 3.90','165.02 ± 6.09'),
         ('DMSO wells flagged','8.3%','60.0%'),
         ('Drug agreement','0.860','0.628')],True),
        'Counts show the mean ± 1 SD across plates (18 in Batch 7 and 5 in Batch 11). Flags show the median fraction of scored DMSO wells across 100 splits. Drug agreement is the mean cosine similarity of reference drug responses to the lab’s first batch. A value of 1 means the directions match.')
    calib=_figure(2,'How close did each method get to a 5% flag rate?',_table(
        ['Source of the cutoff','Error in percentage points','Middle 90% of splits'],
        [('First run at this lab','3.28','1.99–5.18'),
         ('Other labs, same number of plates','3.33','2.67–4.07'),
         ('All other labs’ first runs','1.25','0.77–2.09'),
         ('Previous runs at this lab','1.24','0.78–1.94'),
         ('Local statistical model','1.15','0.69–1.63')],True),
        'Each split scored the same 6,584 vehicle wells. We measured the absolute gap from 5% in each lab, weighted all 11 labs equally and report the median over 100 splits. For equal plate counts, we averaged errors over 100 outside samples per split. The ranges describe sensitivity to sampling.')
    srcs=re.findall(r'<li value="(?:7|13)">.*?</li>',s)
    assert len(srcs)==2
    cites='\n'.join(x.replace('<li value="7">','<li id="r7" value="7">').replace('<li value="13">','<li id="r13" value="13">') for x in srcs)
    body=f"""
<section class="abstract"><h2 class="lab">The decision</h2><p>A partner lab sends the next set of microscopy plates. The number of nuclei per field looks familiar. Can the screening team combine this delivery with its last one? Datum Line would show the scientist signing off which plates changed, what moved and what to check before pooling them.</p></section>
{_heading(1,'What the scientist gets back','delivery')}
<p>Start with the partner’s plate map, acquisition settings and images or profiles from negative controls. These wells contain only the solvent, usually dimethyl sulfoxide (DMSO). The partner can run the comparison locally and keep treated images and compound identities on site.</p>
<p>The proposed report places each plate beside comparable runs from the same cell line and assay. It shows the original control measurements, a list of wells to inspect and the result of a separate check on known drugs. The scientist chooses an action for the intended use.</p>
{actions}
<p>An unusual control can reflect a real biological difference, a change in imaging or a processing error. The report should show the evidence for review and leave the cause open until the lab checks it.</p>
{_heading(2,'What a count can miss','evidence')}
<p>In public JUMP Cell Painting data <a class="ref" href="#r7">[7]</a>, two batches from one lab averaged about 165 nuclei per field. The estimated count rose just 0.34% in five weeks. Batch 11 had more unusual controls and the lowest drug agreement with baseline in that lab.</p>
{runs}
<p>We selected this example after reviewing the data. A model learned the distribution of vehicle profiles in the first run. On each later plate, four DMSO wells set the center and four others were scored. The projection used data from across the study. The drift score and drug comparison can share control information.</p>
<p><b>Would the signal change which batch gets reviewed?</b> Across 118 follow-up runs, we allowed one review per lab. The largest shift in control profiles and the largest proportional change in nuclei per field each picked the run with the lowest drug agreement in <strong>5 of 11 labs</strong>. This comparison used full profiles, a separate measure from the flag rate in Figure 1. The two rules picked different runs in four labs. Even the lowest agreement can reflect valid biology.</p>
<p>See the <a href="whitepaper.html">scientific background</a> and <a href="../analysis/control-drift/README.md">reproducible control analysis</a> for the tests and limitations.</p>
{_heading(3,'When a new lab has little history','new-site')}
<p>A lab starting a new assay has few plates from which to estimate an alert threshold. Could another lab lend it a baseline? We held the scoring method fixed and changed where the cutoff came from. The target was to flag 5% of vehicle wells. Smaller errors indicate better calibration.</p>
{calib}
<p><strong>The largest external pool helped compared with one local run.</strong> The advantage disappeared when we matched the number of plates. Local history and a statistical threshold based on the current batch performed about as well as the full outside pool.</p>
<p>All methods shared a two-dimensional projection fitted across labs. The statistical threshold assumes independent Gaussian residuals. The test measures how often a control triggers an alert. It leaves open whether alerts catch bad screens or preserve weak drug effects.</p>
<p>Offer a new partner a provisional reference alongside a local estimate. Once local history accumulates, compare both at the same review budget. If the local rule works as well, use it. An external reference still gives two teams a common comparison when transferring an assay.</p>
{_heading(4,'What would justify a second delivery?','pilot')}
<p>Start with one sponsor and one partner that sends repeated batches. Replay a disputed delivery to agree on the decision and its cost. Then freeze the rule and score future runs before anyone sees the outcomes.</p>
{_table(['Stage','Evidence to keep'],[
    ('Before scoring','Record the team’s usual quality checks and decision. Agree on the review budget and the smallest gain worth paying for.'),
    ('At review','Compare current practice, cell count, local history and a plate-matched external reference. Save the original score alongside any corrected result.'),
    ('After review','Check a blinded panel of reference drugs and independently repeat disputed results. Audit a random sample of unflagged batches to find misses.'),
    ('At renewal','Per 100 deliveries, count additional confirmed failures caught and unnecessary repeats. Per 100 follow-ups, count confirmed hits retained.')])}
<p>The buyer can weigh avoided repeats and missed failures against review time, delays and fees. A paid second delivery would test demand. The <a href="roadmap.html">roadmap</a> treats pricing as a planning scenario until a buyer agrees to pay.</p>
{_heading(5,'Which version belongs in a model?','model')}
<p>A batch that supports one prediction can still hurt another. For a model team, the deliverable would include the accepted plate IDs, the reference and processing versions, any exclusions and the results on an independent test set. An updated image encoder or normalization method triggers a fresh comparison with the last accepted version.</p>
<p>The <a href="data-fit.html">data evaluation</a> compares the extra predictive value of the next delivery with the cost of acquiring and using it. Whole labs stay out of training for a transfer test. Drug responses reserved for verification stay out of both calibration and threshold selection.</p>
{_heading(6,'What the reference should hold','trust')}
<p>Commercial teams can keep the raw data local. A partner could contribute control summaries with permission and a record of how they were produced. Each decision should remain traceable to the original measurements, the rule used that day, the person who reviewed the warning and the outcome of any repeat.</p>
<p>The <a href="fro.html">proposed nonprofit</a> would maintain open evaluation rules and independent tests. A sponsor would pay for the recurring comparison and review, with the same acceptance criteria regardless of who paid. A growing record of independently checked decisions would let a team judge each new method against the best local alternative.</p>
<p>Site effects have also been reported in a four-site Cell Painting study <a class="ref" href="#r13">[13]</a>. The <a href="landscape.html">landscape</a> compares existing tools and potential partners.</p>
<h2>References</h2>
<ol class="refs">{cites}</ol>"""
    return _page(s,'Can we <span class="acc">pool this batch?</span>','A proposed check for every delivery from a partner lab',body)

def _fit(s):
    figures=re.findall(r'<figure>.*?</figure>',s,re.S)
    eq=re.findall(r'<div class="eq">.*?</div>',s,re.S)
    refs=s[s.index('<h2>References</h2>'):s.index('</main>')]
    assert len(figures)==3 and len(eq)==2
    captions=[
        'Illustrative values for a model starting at 0.70 AUC with $10,000 spent on each assay.',
        'Simulated curves with budget b in thousands of dollars. The solid curve follows A(b) = 0.70 + 0.12 (1 − e<sup>−b/12</sup>). The dashed curve follows B(b) = 0.70 + 0.18 (1 − e<sup>−b/38</sup>). Pink marks $20k.',
        'Illustration with two equal gains of 0.005, standard errors of 0.002 and a paired correlation of 0.5. Dots show means and bars show 95% intervals. The interval for B minus A spans −0.0039 to +0.0039.']
    f=[re.sub(r'<figcaption>.*?</figcaption>',f'<figcaption>{caption}</figcaption>',fig,flags=re.S) for fig,caption in zip(figures,captions)]
    f[1]=f[1].replace('the next dollar','at this budget')
    cards=_cards([
        ('Same start','Use the same training set, model and task. Change only the data or processing step under review.'),
        ('Same spend','Give each candidate the same budget. Include acquisition, failed runs, quality checks, processing and training.'),
        ('Same test','Score both versions on the same unseen examples with the same inputs available at prediction time.')],'fit3')
    transfer=_table(['Labs supplying labels','Local scaling','Alignment','Gain in AUC points (95% interval)'],
                    [('One','0.8537','0.8931','+3.94 (2.44–5.55)'),('Ten','0.9527','0.9675','+1.48 (0.28–2.83)')],True)
    body=f"""
<section class="abstract"><p><b>A lab has approved a batch for screening. Should it enter the next training set?</b> Compare the current model with a version trained on the additional data, then test both on the same independent samples. A new imaging site, a revised label set or a change in normalization can each change the answer.</p></section>
{_heading(1,'What changes between versions?','comparison')}
<p>Start with the last accepted dataset and a specific prediction. For example, can a model trained on one lab identify known compounds in another? Record the plate IDs, labels, image encoder, normalization, model settings and reference version before comparing the alternatives.</p>
{cards}
<p>For a new partner, hold out whole labs. For the next delivery from an existing partner, hold out later batches. Reserve a separate final test for the selected version so repeated model choices cannot tune the result to the same examples.</p>
<p>Use solvent-only controls to check the incoming batch first. Keep the original measurements alongside any correction. Reserve known drug responses for a blinded check that the adjustment preserves biological differences. The <a href="product-vision.html">batch decision</a> and the <a href="whitepaper.html">methods</a> explain what the controls can establish.</p>
{_heading(2,'What improved on public data?','transfer')}
<p>In JUMP Cell Painting data, a model used well profiles to identify known drugs in a lab excluded from training. The comparison below leaves out AMG900, the strongest control. Both methods used the same representation learned from DMSO wells in the other ten labs. The comparison changes how each batch is normalized.</p>
<p><b>Local scaling</b> divides each feature by its variation in the batch’s own DMSO wells. <b>Alignment</b> also uses relationships among features to bring the batch closer to the shared reference. Only DMSO wells fit the adjustment. Labeled drug wells train and test the classifier.</p>
<figure><div class="fighead">Compound identification in a held-out lab, excluding AMG900</div>
{transfer}
<figcaption>Each of 11 labs served as the test lab in turn. Scores average one-versus-rest ROC AUC across available compounds, then across labs. Intervals resample held-out labs. One AUC point is 0.01. <a href="../results/e21-auc-lift.json">E21 results</a></figcaption></figure>
<p>With labels from one training lab at a time, alignment improved the mean score in all 11 held-out labs. With ten training labs it improved nine. The two rows differ in how much labeled training data the model saw. Within a row, the same wells were available to both methods.</p>
<p>Both methods already had access to the shared representation. A separate <a href="product-vision.html#new-site">threshold comparison</a> found no advantage from other labs’ controls once the number of plates was matched. A future test should fit every step locally in one arm and add only the external controls in the other.</p>
<p>These reference drugs occupied fixed positions within labs, so a model could exploit plate layout. Four batches with failed positive controls were excluded. Confirm the result on independently rearranged plates before applying it to unknown compounds. The comparison provides no price for the data or evidence that one assay is worth more than another. <a href="../results/e22-variance-by-factor.json">Plate layout audit</a></p>
{_heading(3,'What does the next $1,000 buy?','value')}
<p>ROC AUC measures how well a model ranks positive examples above negative ones. Chance ranking gives 0.5 and perfect ranking gives 1.0. For a purchase, divide the change in held-out AUC by the additional cost in thousands of dollars.</p>
{eq[0]}
{f[0]}
<p>A rise from 0.70 to 0.78 for $10,000 yields 0.008 AUC per $1,000. For a free software change, report the gain and operating cost separately. Dividing by zero would make the comparison meaningless.</p>
{_heading(4,'The next purchase can change the ranking','curves')}
<p>At a fixed budget, one assay may have delivered more value so far. A second assay may add more at the margin. The slope of each curve estimates the gain from a small increase in spending.</p>
{f[1]}
{eq[1]}
<p>At $20k, A has delivered more total improvement. B has the steeper slope. To evaluate a mix, measure what B adds to the data already acquired from A. Two assays can capture much of the same information.</p>
{_heading(5,'When to keep the current version','decision')}
<p>Agree on the smallest gain worth the cost before running the test. Compare the candidates on paired predictions <a class="ref" href="#r1">[1]</a>. When wells share a plate or site, resample independent batches or labs together to account for that dependence <a class="ref" href="#r3">[3]</a>.</p>
{f[2]}
{_table(['Evidence','Decision'],[
    ('One candidate clears the minimum gain and the paired difference favors it.','Advance that version to the independent final test.'),
    ('Both clear the minimum, but their difference is uncertain.','Report the uncertainty. Use operating cost or ease of adoption to choose between them.'),
    ('The data still allow both a meaningful gain and a loss.','Keep the current version and test more independent batches if the decision warrants it.'),
    ('Neither candidate can plausibly clear the minimum.','Buy neither.')])}
<p>For a screening team, count confirmed hits among the same number of follow-ups. For predicted probabilities, report log loss and calibration alongside AUC <a class="ref" href="#r2">[2]</a>. A better ranking alone leaves open whether fewer follow-ups are wasted.</p>
<p>Save the comparison with both dataset versions, the withheld groups, the uncertainty interval, the decision and the cost assumptions. Rerun it when the partner, encoder or normalization changes. The <a href="roadmap.html">roadmap</a> describes how a partner could test this prospectively.</p>
{refs}"""
    return _page(s,'Which data improve <span class="acc">this model?</span>','Measure the value of the next batch, dataset or processing change',body)


def transform(s:str,stem:str)->str:
    if 'id="dl-product-evidence"' in s:return s
    if stem=='product-vision':return _vision(s)
    if stem=='data-fit':return _fit(s)
    return s
