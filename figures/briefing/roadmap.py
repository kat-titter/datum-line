"""Roadmap for partner delivery pilots, preserving budget and staffing schedules."""
import re

def _section(page, start, end, replacement):
    a=page.index(start)
    b=page.index(end,a+len(start))
    return page[:a]+replacement.strip()+'\n'+page[b:]

def _change(page, old, new):
    if page.count(old)!=1:
        raise ValueError(f'Expected one instance of {old!r}')
    return page.replace(old,new,1)

def _header(page,title,sub):
    return _section(page,'<h1>','</p>',f'<h1>{title}</h1><p class="sub">{sub}')

def _table(headers,rows):
    header=''.join(f'<th scope="col">{label}</th>' for label in headers)
    body='\n'.join('<tr>'+''.join(f'<td>{item}</td>' for item in row)+'</tr>' for row in rows)
    return f'<div class="tw"><table><thead><tr>{header}</tr></thead><tbody>\n{body}\n</tbody></table></div>'

def _phase_figure():
    rows=[('Replay','0–3','Public JUMP data','Compare simple rules'),
          ('Pilot','3–9','Three labs, one cell line','First paid delivery'),
          ('Blind test','9–18','Known faults, second line','Check independent repeats'),
          ('Transfer','18+','New sites and assays','Measure benefit at each site')]
    blocks='\n'.join(f'<div class="ph{" hot" if i==1 else ""}"><b>{i} · {name}</b><span class="mo">months {when}</span><span class="ln">{what}</span><span class="gt">{test}</span></div>' for i,(name,when,what,test) in enumerate(rows))
    return f'''<figure><div class="fighead"><span class="fn">Fig. 1</span> From a retrospective check to a blinded trial</div>
<div class="rm">{blocks}
<div class="fd f0">Bridge funding</div><div class="fd f1">First 18 months · ~$1.8M</div><div class="fd f2">Five-year FRO</div>
</div><figcaption>Proposed schedule. Test the value of an external reference at each new site before expanding.</figcaption></figure>'''

def _roadmap(s):
    s=_header(s,'The first <span class="acc">18 months</span>',
              'Can a screening team tell which partner batches to <span class="grn">pool, investigate or hold?</span>')
    front='''<h2>The first customer</h2>
<p class="lead">A screening team receives another microscopy batch from a partner lab. Before combining it with the last screen, the scientist signing off needs to know what changed and which plates deserve a second look.</p>
<p>Start with one sponsor, one partner and a disputed delivery they can replay. The partner runs the check locally using vehicle controls, the plate map and acquisition metadata. The sponsor receives a list of plates to review, the features that changed and a record of the decision. Compound identities and treated images can stay at the partner site.</p>
<p>We seek <strong>about $1.8M for 18 months</strong> to start a nonprofit focused research organization (FRO). Its public contribution would be an independent, blinded test of batch acceptance. A second paid delivery would test whether customers return.</p>
<p><strong>Where the pilot starts.</strong> In 118 follow-up runs at 11 JUMP labs, we asked which run each lab should review first. Control profile drift and cell count each picked the run with the least reproducible drug responses in 5 of 11 labs. They disagreed in four labs. A low match alone cannot establish that a batch failed.</p>
<p>A new site has little local history. A large pool of other labs’ controls helped set a threshold in a retrospective test, but the advantage disappeared when we matched the number of plates. A simple local model did just as well. The <a href="whitepaper.html">white paper</a> describes these comparisons and their limits.</p>
<h2><span class="num">01</span>What each phase must show</h2>'''+_phase_figure()+_table(['Phase','What we test','What would change the plan'],[
    ('0 · Replay','Compare cell count, prior runs and external controls on the same public batches. Hold the number of reviews fixed.','If a simple local rule works as well, use it as the default.'),
    ('1 · Pilot','Recruit three labs running U2OS. Record each buyer’s usual decision before showing the report. Test incoming batches before repeat results are available.','If partners cannot share profiles, score locally. If reports change no decisions, revisit the buyer’s need.'),
    ('2 · Blind test','Test the alerts against independent repeats and deliberately introduced faults. Check a second cell line and compare two assays on the same cells.','If adjustment masks a known response, retain the original result and hold the correction.'),
    ('3 · Transfer','Repeat at new sites. Compare local history with an external reference at equal plate counts, then add a larger pool.','If only sample size helps, concentrate on sites with limited history.'),
])+'''
<p><strong>How we score a decision.</strong> Before the first delivery, agree on the number of batches the team can investigate and the minimum gain worth paying for. Count additional confirmed failures caught per 100 deliveries, unnecessary repeats and confirmed hits retained per 100 follow-ups. Audit a random sample of unflagged batches. Keep each original alert beside any adjusted score.</p>
<h2><span class="num">02</span>The raise</h2>
<p>Seek the first grant once the public comparison and the pilot criteria are ready. Aim for a paid screening pilot by month 9. The proposed award would cover the team, three partner labs and the blinded benchmark. The amounts below are planning estimates.</p>
'''+_table(['Option','Amount','When','Trade-off'],[
    ('Ask now','~$1.8M','Now','More time to recruit partners, less evidence for the pilot.'),
    ('Ask after the replay','~$1.8M','Months 2–3','A stronger proposal requires two to three months of bridge support.'),
])+'''
<p>In months 15–18, decide whether the evidence warrants a <a href="fro.html">five-year FRO</a>. In years 4–5, a member organization could take on paid operations if renewals cover costs. The benchmark and its scoring rules would remain independently governed.</p>
<h2><span class="num">03</span>Use of funds</h2>
<p>People account for 71% of the $884k base plan. An equal contingency brings the total to $1.768M. The shares below describe the base plan before contingency.</p>'''
    s=_section(s,'<h2>Summary</h2>','<div class="tw"><table>\n<thead>\n<tr>\n<th>Line</th>',front)
    changes=[('scientific lead (me)','scientific lead'),('benchmark playground','blinded benchmark'),
             ('~60 plates &#183; planted faults','~60 plates with planted faults'),('images &#183; models &#183; hosting &#183; API','control profiles, models, hosting and reporting'),
             ('3 labs &#183; controls they already image &#183; reagent top-ups &#183; shipping','three labs, existing control images, reagents and shipping'),
             ('2 benchmark partners &#183; 3 labs','two benchmark partners and three labs'),
             ('most things take two to three times the time and money planned; we plan for 2&#215;','reserve equal to the base budget')]
    for a,b in changes:s=_change(s,a,b)
    tail='''<p>Use partner labs and imaging cores for bench work. Size the blinded test around the discrepancies observed in phase 1. Keep the people adjudicating repeat results unaware of the proposed flags.</p>
<h2><span class="num">04</span>Team and hiring</h2>
<p>An executive director would run the organization. Katherine Titterton would lead the science. Her work includes Cell Painting and co-invention on <a href="patents.html">four U.S. patents</a>. The initial budget covers both leads and a machine learning engineer starting in month 7.</p>
'''+_table(['Role','Start','Work to deliver'],[
    ('Founding ML engineer','Month 7','Build a reproducible scoring pipeline and test transfer with labs and batches held out.'),
    ('Assay and imaging scientist','Five-year FRO','Manage independent repeats and cross-site assays in brightfield and Cell Painting.'),
    ('Data platform engineer','Five-year FRO','Keep data separate by site, version the decision records and track the cost of each delivery.'),
    ('Partnerships lead','Five-year FRO, initially part time','Recruit screening sponsors and track paid renewals.'),
])+'''
<p>Recruit advisors from bioimage informatics, pharmaceutical screening, cell banking and quality standards. Ask each to review the scoring rules before enrollment.</p>
<h2 id="fees"><span class="num">05</span>What a buyer might pay for</h2>
<p>Identity testing offers a useful contrast. An STR identity check costs $217 at ATCC [1] or $255 with a database search at Johns Hopkins [2], according to the September price check. The pilot asks whether the next batch supports the intended analysis.</p>
'''+_table(['Buyer or partner','Proposed price','Decision supported'],[
    ('Academic labs and cores','Free for contributors, ~$500–1,000 per line per quarter for private reviews','Investigate a drift alert before pooling runs.'),
    ('Pharma and contract screening teams','~$5–15k per line per quarter, or a site license','Accept a delivery, request a repeat or hold it for review.'),
    ('Model teams','API pricing open','Rerun the same acceptance test after an encoder or normalization change.'),
    ('Cell data buyers','~$10–50k per dataset','Check which batches meet the agreed acceptance criteria.'),
    ('Cell banks and vendors','Terms open','Explore lot comparisons only where independent sites have overlapping lots.'),
])+'''
<p><strong>A scenario to test.</strong> One site with ten lines at $5k per line per quarter would pay $200k a year. Twenty such sites would generate $4M annually before service costs. No buyer has committed to these prices.</p>
<p>The broader <a href="../archive.html#A22">market scenario</a> assumes 400 screening labs ($64M), 150 data buyers ($15M), 25 panel sites ($3.75M) and ten benchmark partners ($1M). These assumptions total <strong>$83.75M per year</strong>, rounded to $84M. The $8.4M year-five target assumes 10% uptake. Both demand and operating costs at that scale remain unverified. Estimates of irreproducible research costs [3] do not establish willingness to pay.</p>
<p>Charge for private checks, integration and support. Keep the scoring rules public. A member’s fee cannot determine its grade.</p>
<h2><span class="num">06</span>Evidence for five-year funding</h2>
<p>By month 15, the team should be ready to report against these targets, including any missed milestones.</p>
'''+_table(['Evidence','Proposed target'],[
    ('Public analysis','Report where external controls add value and where local checks tie or win.'),
    ('Recurring deliveries','At least three institutions submit quarterly reports on one shared cell line.'),
    ('Independent checks','Report findings at every site, including false alarms and missed failures.'),
    ('Paying members','At least two, including a pharma sponsor or contract research organization. Track whether a buyer pays for a second delivery.'),
    ('Transfer','Start testing a second cell line beyond U2OS.'),
    ('Blinded benchmark','Start the test set and lock the rules before revealing outcomes.'),
])+'''
<h2><span class="num">07</span>Operating choices</h2>
'''+_table(['Decision','Proposed approach','Trade-off'],[
    ('Lab participation','Offer free reviews for approved contributions.','Early academic revenue is lower.'),
    ('Pricing','Test a quarterly fee per line.','Fees may lag usage.'),
    ('Public benchmark','Publish the protocol and retired test cases. Keep fresh outcomes blinded.','Ongoing review costs.'),
    ('Vendor involvement','Invite benchmark participation under the same rules.','No self-grading.'),
    ('Bench work','Use partner labs and cores through phase 2.','Less scheduling control.'),
])+'''
<p>Related documents include the <a href="funders.html">funder brief</a> and <a href="convergent-research-fro.html">Convergent Research proposal</a>.</p>'''
    s=_section(s,'<p>The order matters more','<h2>References</h2>',tail)
    s=s.replace('Checked for this doc on 28 September 2026. All are primary. Salaries, prices and budgets not cited here are proposals.', 'External price checks date to 28 September 2026.').replace('service standards:','service standards at')
    return s.replace('</style>', '''.d-road .sub span{white-space:normal}.d-road .fd{white-space:normal}.d-road td{hyphens:auto}
@media print{.d-road .tw{overflow:visible}.d-road td,.d-road th{font-size:10pt;padding:6px 8px}.d-road .ph{padding:10px}.d-road h2{margin:20px 0 10px}.d-road ol{font-size:9pt;line-height:1.32}.d-road #fees{break-before:page}.d-road ol li{margin-bottom:3px}.d-road p{orphans:3;widows:3}.d-road .ph .ln{font-size:10pt}}
</style>''',1)
