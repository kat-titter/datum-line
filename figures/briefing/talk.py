"""Install the short talk after the full archive has been assembled and reordered."""
from pathlib import Path
import re
from . import anomaly, founder, micro, map as maps, controls, business, other, alignment, decision
from patents import GRANTS
root=Path(__file__).resolve().parents[2]
repo='https://github.com/kat-titter/datum-line/'
web='https://kat-titter.github.io/datum-line/'
base=repo+'blob/6ffac4ef278e96ea0a0564fb8b475defe7c2a341/'
jump='https://github.com/jump-cellpainting/datasets'
analysis=repo+'tree/main/analysis/control-drift'
def results(name):return repo+'blob/main/analysis/control-drift/'+name+'.csv'
def res(label,filename):
    assert (root/'results'/filename).exists()
    return (label,base+'results/'+filename)
def docs(name):return web+'docs/'+name+'.html'
def arc(i):return web+'archive.html#A'+str(i)
white=('White paper',docs('whitepaper'))
prod=('Product vision',docs('product-vision'))
data=('JUMP dataset',jump)
R9=res('Batches','e9-replay.json')
R10=res('Drug responses','e10-certificate-predicts-answer.json')
R20=res('Alignment','e20-alignment-by-labs.json')
R13=res('Map distances','e13-baseline-density.json')
R1=res('Classification','e1.json')
R2=res('Map data (CSV)','e2-embedding.csv')
R18=res('Cell images','e18-median-cell.json')
# Each tuple gives the page label, a compact caption for the stage, a longer D note, and the figure links.
views={
1:[
 ('Founder','Four U.S. grants across two titles','AxiomBio, Inc. is the assignee. Select a number for the claims.',[('Patent summaries',docs('patents'))]+[('US '+g.number,g.url) for g in GRANTS]),
 ('Question','U2OS cells from lab 2, grown with the solvent DMSO and no drug.','DMSO is the vehicle control. These cells provide the baseline for measuring a drug response.',[data,white]),
 ('Two deliveries','Two U2OS runs at one JUMP site. Cell counts are estimated from nuclei.','The runs were selected retrospectively. Run 6 contained 18 plates and run 11 contained five.',[R9,white])],
2:[
 ('Batch review','Public JUMP example with 32 solvent wells and 32 drug controls on one plate.','Plate 1086292266, 16 August 2021. The check uses both vehicle and drug controls. The map shows a sample of DMSO wells.',[R9,res('Drug controls','e11-known-answer.json'),prod]),
 ('Drug response','The bars show median nuclear area relative to each lab’s own DMSO controls.','AMG900 at 5 µM. Each crop shows a representative cell. Each bar summarizes plates for one lab, independently of the crop.',[R18,res('Plate summary','e19-rank-order.json'),('Product vision',docs('product-vision'))])],
3:[
 ('Lab identification','Each image shows cells grown without a drug.','All 11 labs used the same U2OS cell line and Cell Painting assay. Each field spans 627 µm.',[data,white]),
 ('Lab identification','Rows show how often each lab was identified correctly or mistaken for another.','Logistic regression used 3,773 features from 93,228 wells. Entire plates were held out in each of five folds.',[R1,data])],
4:[
 ('Reference map','The map projects DMSO profiles onto two principal components.','Each point represents a sampled well. Distances use the full profile and are measured in units of within-plate variation.',[R2,R13,white]),
 ('Batch drift','Both traces compare lab 2 with its first batch. The correlation uses all 11 labs.','A batch is flagged when most plates are closer to another lab than to their own baseline. Correlation is calculated after centering within each lab.',[R9,R10,white]),
 ('Control check','Selected example. A one-class SVM scored held-out vehicle wells in two dimensions.','Separate run 1 plates trained and calibrated the model. Each plate used four reference wells and four test wells. The projection uses all labs.',[('Run data',results('by_batch')),('Methods',analysis),white])],
5:[
 ('Lab identification','A linear classifier scored 38,063 held-out wells. The maps show the same 601 wells.','The plot includes three extra lab 2 plates for visibility. With squared features, the model still identifies the lab in 44.3% of cases by balanced accuracy.',[res('Map data (CSV)','e22-points.csv'),R20,white]),
 ('Drug response','Each lab is compared with the others. The baseline subtracts the plate’s DMSO mean.','Seven drugs were scored (six for lab 9). Four batches failed positive-control checks. Compared with local scaling, 107 of 125 batches improved.',[res('JUMP data (CSV)','e12-points.csv'),res('Lab means','e12-field-normalization.json'),('Methods',base+'analysis/e12_field_normalization.py')]),
 ('Reference size','Adding labs also adds wells. What happens if we hold the number of plates fixed?','Left, 400 draws per group size. Right, three draws per size except one at ten labs. The shaded ranges describe draws, not confidence intervals.',[R13,R20,res('Batch data (CSV)','e20-points.csv')]),
 ('Threshold calibration','Each method scored the same 6,584 vehicle wells. Error is averaged across 11 labs.','Median across 100 splits. The local model uses an F distribution. All methods share a two-component projection and the same batch adjustment.',[('Calibration data',results('calibration')),('Methods',analysis),white])],
6:[('Proposed pilot','With one review per lab, profile drift and cell count each found the least reproducible run in 5 of 11 labs.','This example uses public data. The proposed decision has not been validated against independent repeats. The 11-lab comparison uses full-profile drift.',[('Review data',results('triage')),prod])],
7:[('Existing tools','','The proposed drift check complements cell authentication, contamination testing and the lab’s own plate controls.',[('Landscape',docs('landscape'))])],
8:[('Funding','The proposed pilot would track the cost of each alert and whether it changed a decision.','The initial request includes $884,000 in planned costs and an equal contingency, rounded to $1.8M.',[('Budget',arc(21)),('Roadmap',docs('roadmap'))])],
10:[('Appendix','','',[('Control drift analysis',analysis),('Patent record',docs('patents')),('Market assumptions',arc(22))])]}
def link(v):return f'<a href="{v[1]}" target="_blank" rel="noopener">{v[0]}</a>'
def nav(t,k):
    ink,accent=('#c9cfd1','#3fe0a0') if k in (2,4,5,6) else ('#454c50','#0c7559')
    css="""<style>:host{position:relative}.cue,.cap,.pdf,.pdfv,[aria-hidden="true"][style*="bottom:22px"],[style*="bottom:44px"][style*="width:1168px"],a.doc,.cite,.foot{display:none!important}
.dlmeta{position:absolute;inset:0;z-index:99;pointer-events:none;color:INK;font:400 17px/1.3 Archivo,sans-serif;text-align:left}
.dlmeta .kicker{position:absolute;left:56px;top:35px;font:500 16px/1.15 'IBM Plex Mono',monospace;letter-spacing:.075em;text-transform:uppercase}
.dlmeta .kicker b{font-weight:500;margin-right:20px;color:ACC}
.dlmeta .refrow{position:absolute;left:56px;right:56px;bottom:29px;display:flex;align-items:center;justify-content:space-between;gap:26px;min-height:33px}
.dlmeta .sources{flex:none;display:flex;gap:21px;align-items:baseline}
.dlmeta a,.dlmeta a:visited{color:ACC;text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px;pointer-events:auto}
.dlmeta .reader{display:none}
:host(.details) .dlmeta .reader{display:inline}
:host(.details) .dlmeta .stage-note{display:none}
</style>""".replace('INK',ink).replace('ACC',accent)
    v=views[k]
    for j,(title,caption,info,urls) in enumerate(v):
        mark=('A' if k==10 else str(k+1).zfill(2))+(chr(65+j) if len(v)>1 else '')
        if len(v)>1:css+=f'<style>.flow:not(.step-{j}) ~ .nav{j}{{display:none!important}}</style>'
        css+=f'<div class="dlmeta nav{j}"><div class="kicker"><b>{mark}</b>{title}</div><div class="refrow"><span><span class="stage-note">{caption}</span><span class="reader">{info}</span></span><span class="sources">{"".join(map(link,urls))}</span></div></div>'
    return t.replace('</template>',css+'</template>')
def edit(m):
    t=m[0];k=int(m[1])
    if k==0:return t.replace('</template>','<style>[aria-hidden=true][style*="bottom:22px"]{display:none!important}</style></template>')
    if k==1:t=decision.contrast(founder.transform(t,k))
    if k in [2,3]:
        t=micro.transform(t,k).replace("Share only your control wells","Start with the control wells")
        t=t.replace('&#8220;normal&#8221;</text>','In range</text>').replace('Compare your batch with 11 labs','Compare the new batch with prior runs')
        t=t.replace('AMG900 enlarged nuclei in all 11 labs','Nuclei were larger with AMG900 in all 11 labs')
        t=t.replace('Tap an image to reveal its lab','Which images look alike?')
        t=t.replace('How AMG900 blocks cell division','How AMG900 affects cell division')
        t=t.replace('>Share per row</span>','>Row share</span>')
    if k==4:
        t=maps.transform(t,k).replace('As control cells drift from baseline,','Greater drift in DMSO controls').replace('drug responses become less reproducible','tracked with less reproducible drug responses')
    if k==5:
        t=controls.transform(t,k)
        t=decision.threshold(alignment.replace_chart(t))
        t=t.replace('After DMSO alignment, a linear model’s','With DMSO alignment, a linear model’s').replace('From one lab to five, maps differ 55% less','Five-lab maps differ 55% less than one-lab maps').replace('Drug response agreement then levels off','Agreement on known drugs rose most at first')
    if k==6:t=decision.decision(t)
    if k==8:t=business.transform(t,k)
    if k in [7,10]:t=other.transform(t,k)
    if k==9:
        t=t.replace('There&#8217;s a tile for your lab.','Bring a batch you question').replace('Let&#8217;s map &#8220;normal&#8221; together.','Test the next one with us').replace('Have control images? Talk to me.','Talk to Kat Titterton').replace('to start a nonprofit FRO, 18 months','for the first 18 months').replace('font-size:72px; font-weight:700;','font-size:64px; font-weight:700;')
        return t.replace('</template>','<style>[aria-hidden=true][style*="bottom:22px"],.pdfv{display:none!important} .band a.doc{font-size:21px!important;letter-spacing:0!important;text-transform:none!important;text-decoration:underline!important;text-underline-offset:4px}</style></template>')
    if k==1:
        t=t.replace('patents granted','U.S. patents granted')
        t=t.replace('Co-inventor at Axiom Bio</span>',f'<a href="{docs("patents")}" style="color:inherit;text-decoration:underline;text-underline-offset:3px" target="_blank" rel="noopener">Co-inventor at AxiomBio</a></span>')

        t=t.replace('</template>','<style>.benches,.step-0 .s,.step-1 .s2,.step-2 .s1{display:none!important}.s.s1 h2{margin-top:105px!important}.mycell{transform:translateY(32px)!important}</style></template>')
    if k==3:
        t=t.replace('>None</span>','>0%</span>').replace('>Few</span>','>&lt;1%</span>').replace('>Most</span>','>≥99%</span>').replace('>Row share</span>','>Share of row</span>')
        start=t.index('<div class="cm"')
        z=t[start:]
        z=z.replace('rx="4" fill="#be1e74"','rx="4" fill="#0a5c46"',1)
        z=z.replace('>Predicted lab</text>', '>Predicted lab</text>').replace('x="76" y="22"','x="205" y="-4" text-anchor="middle"',1)
        z=z.replace('viewBox="-4 -8 348 310"', 'viewBox="-4 -32 348 338"')
        labels=''.join(f'<text x="{86+24*j}" y="25" text-anchor="middle" font-family="Archivo" font-size="23" fill="#454c50">{n}</text>' for j,n in enumerate([1,2,3,5,6,7,8,9,10,11,15]))
        z=z.replace('>Predicted lab</text>', '>Predicted lab</text>'+labels)
        u=z.index("</svg>")
        matrix=z[:u].replace('viewBox="-4 -32 348 338" width="348"', 'viewBox="-4 -32 436 338" width="400"').replace('x="205" y="-4"', 'x="249" y="-4"').replace('width="20" height="20"', 'width="27" height="20"')
        matrix=re.sub(r'x="(\d+)" y="(\d+)"',lambda m:f'x="{90+(int(m[1])-86)//24*32}" y="25"' if m[2]=='25' else (f'x="{76+(int(m[1])-76)//24*32}" y="{m[2]}"' if int(m[1])>=76 else m[0]),matrix)
        t=t[:start]+matrix+z[u:]
    if k==4:
        t=anomaly.add(t).replace('Lab 2 · DMSO drift','Lab 2 DMSO drift')
    if k==5:
        t=t.replace('With DMSO alignment, a linear model’s','Local controls cut lab identification to 13.0%').replace('lab identification accuracy falls from 99.9% to 11.8%','Alignment across labs brought it to 11.8%')
    t=re.sub(r'(animation-delay:\s*)([0-9.]+)s',lambda m:m[1]+format(float(m[2])*.26,'.3f')+'s',t)
    return nav(t,k)

def render(s):
    s=re.sub(r'<template id="t(\d+)">.*?</template>',edit,s,flags=re.S)
    s=s.replace('["The map", "The proof"]','["The map", "The proof", "Control check"]')
    s=s.replace('["The alignment", "The actives", "The standard"]','["The alignment", "The actives", "The standard", "Threshold calibration"]')
    s=s.replace('href="docs/"' ,f'href="{web}docs/"').replace('href="explainers/amg900/"',f'href="{web}explainers/amg900/"')
    s=s.replace('Evidence shown is public JUMP Cell Painting data (CC0). Click, or press the space bar or an arrow, for the next view or slide; press D for sources and figure legends; scroll to browse.', 'Click or use the arrow keys to advance. Press D for methods. Scroll to browse.')
    s=s.replace('Documents: white paper, product vision, roadmap, landscape, brand','Supporting documents')
    s=s.replace("window.__details?'.talk{display:none!important}':'.pdf{display:none!important}.pdfv{visibility:hidden!important}'","'.pdf{display:none!important}.pdfv{visibility:hidden!important}'")
    s=s.replace("if(S.i<10){S.hide", "S.st.classList.toggle('details',!!window.__details);if(S.i<10){S.hide")
    s=s.replace("if(S.hide)S.hide.textContent","S.st.classList.toggle('details',!!window.__details);if(S.hide)S.hide.textContent")
    s=s.replace("const k=e.key;const base=","const k=e.key;if(k==='Enter'&&e.composedPath().some(n=>n.tagName==='A'))return;const base=")
    s=s.replace('</head>','<style>.label{display:none!important}</style></head>')
    # Re-entering a previously visited slide via a link should preserve the requested subview.
    s=s.replace("const S=secs[+m[1]-1];show(S,", "const S=secs[+m[1]-1];if(S.dirty){mount(S);S.dirty=false;}show(S,")
    return s
