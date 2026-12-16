"""Install the short talk after the full archive has been assembled and reordered."""
from pathlib import Path
import re
from . import anomaly, founder, micro, map as maps, controls, business, other, alignment, decision, workflow, route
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
 ('Founder','','Each card links to the supporting record. The patent summaries link to all four grants.',[]),
 ('Question','','Lab 2 imaged U2OS cells in DMSO, the solvent used to deliver a drug. The control wells contain no test drug.',[data,white]),
 ('Two runs','Mean ± 1 SD across plates, weighted equally','Nuclei estimate cell counts. Each plate has equal weight. Runs 6 and 11 had 928 and 512 DMSO wells, respectively.',[res('Plate counts','cell-count-1053600681.csv'),R9])],
2:[
 ('Batch review','32 solvent-only wells (DMSO) and 32 drug controls','Plate 1086292266, 16 August 2021. Compare the DMSO wells first, then check known drugs separately.',[R9,res('Drug controls','e11-known-answer.json'),prod]),
 ('Drug response','AMG 900 at 5 µM relative to each lab’s DMSO controls','The crops show representative cells. Each bar summarizes nuclear area across plates at one lab.',[R18,res('Plate summary','e19-rank-order.json'),prod])],
3:[
 ('Lab identification','U2OS cells in DMSO, 627 µm per field','All 11 labs used the same cell line and Cell Painting assay. Select a field to see which lab produced it.',[data,white]),
 ('Lab identification','93,228 wells across five held-out plate groups','Logistic regression used 3,773 features. Rows show the distribution of predictions for each true lab. Each plate appears in only one fold.',[R1,data])],
4:[
 ('Reference map','Each point is a DMSO well','The map shows two principal components. Distances use all features and are expressed in units of within-plate variation.',[R2,R13,white]),
 ('Batch drift','Both traces use lab 2’s first run as the baseline','A flag means most plates were closer to another lab’s baseline. We centered values within labs before calculating the correlation.',[R9,R10,white]),
 ('Control check','Selected runs, four test wells per plate in each of 100 splits','A one-class SVM used separate run 1 plates for training and calibration. The two-dimensional projection uses all labs. We selected these runs retrospectively.',[('Run data',results('by_batch')),('Methods',analysis),white])],
5:[
 ('Lab identification','38,063 held-out wells, 601 shown','We held out entire plates when testing the linear classifier. Adding squared features raised balanced accuracy to 44.3%.',[res('Map data','e22-points.csv'),R20,white]),
 ('Drug response','Baseline subtracts the plate’s mean DMSO profile','We scored seven drugs (six in lab 9) and excluded four batches that failed drug controls. Against local scaling, 107 of 125 improved.',[res('JUMP data','e12-points.csv'),res('Lab means','e12-field-normalization.json'),('Methods',base+'analysis/e12_field_normalization.py')]),
 ('Reference size','Each added lab also contributes more wells','Left, 400 draws per size. Right, three per size and one at ten labs. Shading shows variation across draws.',[R13,R20,res('Batch data','e20-points.csv')]),
 ('Threshold calibration','6,584 DMSO wells, 11 labs and 100 splits','Each method scored the same wells in the same two-dimensional projection. The local statistical model uses an F distribution.',[('Calibration data',results('calibration')),('Methods',analysis),white])],
6:[('Proposed pilot','Drift and cell count each found the least reproducible run in 5 of 11 labs','One review per lab. A blinded pilot would test these retrospective alerts against independent repeats.',[('Review data',results('triage')),prod])],
7:[('Existing tools','','The lab supplies identity and contamination results. Datum Line would combine them with plate checks and a comparison across labs.',[('Landscape',docs('landscape'))])],
8:[('Funding','','Pre-revenue. The 18-month budget includes $884,000 in planned costs and the same amount in contingency, rounded to $1.8M.',[('Budget',arc(21)),('Roadmap',docs('roadmap')),('Funding options',docs('funders'))])],
10:[('Appendix','','',[])]}
ARROW='<svg aria-hidden="true" viewBox="0 0 24 24" width="0.95em" height="0.95em" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="display:inline-block;vertical-align:-0.1em"><path d="M7 17 17 7M9 7h8v8"/></svg>'
def link(v):
    attrs='' if v[1].startswith('#') else ' target="_blank" rel="noopener"'
    return f'<a href="{v[1]}"{attrs}>{v[0]}&nbsp;{ARROW}</a>'
def nav(t,k):
    ink,accent=('#c9cfd1','#3fe0a0') if k in (2,4,5,6) else ('#454c50','#0c7559')
    css="""<style>:host{position:relative}.cue,.cap,.pdf,.pdfv,[aria-hidden="true"][style*="bottom:22px"],[style*="bottom:44px"][style*="width:1168px"],a.doc,.cite,.foot{display:none!important}
.dlmeta{position:absolute;inset:0;z-index:99;pointer-events:none;color:INK;font:400 17px/1.3 Archivo,sans-serif;text-align:left}
.dlmeta .kicker{position:absolute;left:56px;top:35px;font:500 16px/1.15 'IBM Plex Mono',monospace;letter-spacing:.075em;text-transform:uppercase}
.dlmeta .kicker b{font-weight:500;margin-right:20px;color:ACC}
.dlmeta .refrow{position:absolute;left:56px;right:56px;bottom:29px;display:flex;align-items:center;justify-content:space-between;gap:26px;min-height:33px}
.dlmeta .sources{flex:none;display:flex;gap:19px;align-items:baseline;white-space:nowrap}
.dlmeta a,.dlmeta a:visited{color:ACC;text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px;pointer-events:auto}
.dlmeta .reader{display:none}
:host(.details) .dlmeta .reader{display:inline}
:host(.details) .dlmeta .stage-note{display:none}
</style>""".replace('INK',ink).replace('ACC',accent)
    v=views[k]
    for j,(title,caption,info,urls) in enumerate(v):
        mark=route.names[k,j]
        if caption and k!=6:
            caption=f'<b>Fig. {mark.lstrip("0")}</b>&ensp;{caption}'
        if mark.startswith('A') and k!=10:
            urls=[*urls,('Appendix','#A0')]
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
    if k==2:t=workflow.transform(t).replace('>Lab 2 plate</text>','>Lab 2, run 9</text>')
    if k==4:
        t=maps.transform(t,k).replace('As control cells drift from baseline,','Greater drift in DMSO controls').replace('drug responses become less reproducible','tracked with less reproducible drug responses')
    if k==5:
        t=controls.transform(t,k)
        t=decision.threshold(alignment.replace_chart(t))
        t=t.replace('After DMSO alignment, a linear model’s','With DMSO alignment, a linear model’s').replace('From one lab to five, maps differ 55% less','Five-lab maps differ 55% less than one-lab maps').replace('Drug response agreement then levels off','Agreement on known drugs rose most at first')
    if k==6:t=decision.decision(t)
    if k in (7,8):t=business.transform(t,k)
    if k==10:t=other.index(t,link,web,analysis)
    if k==9:
        t=t.replace('There&#8217;s a tile for your lab.','Bring a batch you question').replace('Let&#8217;s map &#8220;normal&#8221; together.','Test the next one with us').replace('Have control images? Talk to me.','Talk to Kat Titterton').replace('to start a nonprofit FRO, 18 months','for the first 18 months').replace('font-size:72px; font-weight:700;','font-size:64px; font-weight:700;')
        t=t.replace('>kat-titter.github.io/datum-line</a>',f'>kat-titter.github.io/datum-line&nbsp;{ARROW}</a>')
        t=t.replace('</template>',f'<div style="position:absolute;right:56px;bottom:30px;z-index:9;font:500 20px Archivo,sans-serif"><a href="#A0" style="color:#3fe0a0;text-underline-offset:5px">Appendix&nbsp;{ARROW}</a></div></template>')
        return t.replace('</template>','<style>:host{position:relative}[aria-hidden=true][style*="bottom:22px"],.pdfv{display:none!important} .band a.doc{font-size:21px!important;letter-spacing:0!important;text-transform:none!important;text-decoration:underline!important;text-underline-offset:4px}</style></template>')
    if k==1:
        t=t.replace('patents granted','U.S. patents granted')
        a=t.index('</a><div',t.index('class="ft evidence"'))+4
        b=t.index('<a ',a)
        card=t[a:b].replace('Co-inventor at Axiom Bio</span>',f'Co-inventor at AxiomBio {ARROW}</span>')
        assert 'U.S. patents granted' in card and ARROW in card
        t=t[:a]+f'<a href="{docs("patents")}" aria-label="Patent summaries and grants" target="_blank" rel="noopener" style="flex:1; display:flex; text-decoration:none; color:inherit;">{card}</a>'+t[b:]
        t=t.replace('</template>','<style>.benches,.step-0 .s,.step-1 .s2,.step-2 .s1{display:none!important}.s.s1 h2{margin-top:105px!important}.mycell{transform:translateY(32px)!important}</style></template>')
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
    return route.install(s)
