"""Install the short talk after the full archive has been assembled and reordered."""
from pathlib import Path
import re
from parts import set_meta
from . import anomaly, founder, micro, map as maps, controls, business, other, alignment, decision, workflow, route, story, hero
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
def now(label,filename):
    # A result newer than the pinned commit links to main.
    assert (root/'results'/filename).exists()
    return (label,repo+'blob/main/results/'+filename)
def docs(name):return web+'docs/'+name+'.html'
def arc(i):return web+'archive.html#A'+str(i)
pair_link=('Compare images','#A1')
source_link=('Source fields',repo+'blob/main/figures/assets/lab2/fields.json')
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
 ('Founder','','The patent summaries link to all four grants.',[]),
 ('Same question, every lab','<b>Vehicle-treated U2OS cell, Lab 2.</b> DNA, pink; actin, Golgi and membrane, green','DMSO is the solvent control. The image shows a representative cell from Lab 2.',[R18,data]),
 ('Time and money','<b>Sources of a control reference.</b> Cost and delay are estimates from screening experience, not measurements','Kat Titterton estimates $50,000 per run and three runs a week. Waiting for advice or repeating a screen can take months.',[res('Image credits','search-tiles.json')]),
 ('Batch images','<b>DMSO-treated U2OS cells, Lab 2.</b> Acquired five weeks apart; identical intensity scaling. Field width, 647 µm','Plates 1086293386 and 1086290477. Staining, imaging and cell state can all change the signal. Each field is one example.',[('Batch 7',web+'figures/assets/lab2/batch-7.jpg'),('Batch 11',web+'figures/assets/lab2/batch-11.jpg'),source_link]),
 ('Batch comparison',decision.count_note,decision.count_detail,[pair_link,res('Plate counts','cell-count-1053600681.csv'),now('Features','e23-feature-shifts.csv'),('Statistics',analysis+'#plate-counts')])],
2:[
 ('Control wells','<b>Vehicle-control layout of a 384-well plate.</b> Lab 2, plate 1053597806. Right, one field of well A02','Illustrative plate from Batch 5. Each pink well received DMSO without a test drug. The image shows one field in well A02.',[('Image',repo+'blob/main/figures/assets/tile-composite/source_2.jpg'),data,prod]),
 ('Case study',hero.caption(),hero.detail(),[R18,res('Plate summary','e19-rank-order.json'),('Mechanism',web+'explainers/amg900/')])],
3:[
 ('DMSO controls','<b>DMSO-treated U2OS cells, 11 laboratories.</b> Intensity is scaled within each laboratory. Field width, 627 µm','Lab 2’s two fields share one intensity scale; compare brightness only within that pair.',[pair_link,('Other fields',repo+'blob/main/figures/assets/tile-composite/fields.json'),data,white]),
 ('Lab identification','<b>Laboratory classification.</b> Fivefold cross-validation by plate (n = 93,228 wells)','Logistic regression used 3,773 features. Rows show the distribution of predictions for each true lab. Each plate appears in only one fold.',[R1,data])],
4:[
 ('The problem',maps.caption(),maps.detail(),[R2,now('Distances','e23-same-count-different-cells.json'),white]),
 ('Batch drift','<b>Control drift and drug-profile similarity, Lab 2.</b> Both are measured relative to the first batch. Spearman correlation is within laboratories','A flag means most plates were closer to another lab’s baseline. We centered values within labs before calculating the correlation.',[R9,R10,white]),
 ('Control check','<b>Outlier detection in DMSO wells, one-class SVM.</b> Bars, median; error bars, 10th–90th percentiles of 100 random splits','In the fields shown, Batch 11 had 8.9× the mean raw DNA intensity and 9.1× the cell body signal of Batch 7. The model flags unusual profiles.',[pair_link,('Batches',results('by_batch')),('Intensity',analysis+'#raw-intensity'),('Methods',analysis)])],
5:[
 ('The solution',controls.caption,controls.method,[res('Map data','e22-points.csv'),R20,white]),
 ('What a lab gets',alignment.caption,alignment.details,[res('Batch data','e12-points.csv'),res('Model data','e21-auc-lift.json'),white]),
 ('Reference size','<b>Reference stability by number of laboratories.</b> Lines, mean; shading, 10th–90th percentiles of random laboratory subsets','Left, 400 draws per size. Right, three per size and one at ten labs. Shading shows variation across draws.',[R13,R20,res('Batch data','e20-points.csv')]),
 ('Threshold calibration','<b>Calibration of the alert threshold.</b> Deviation from a nominal 5% flag rate (n = 6,584 DMSO wells, 11 laboratories, 100 random splits)','Each method scored the same wells in the same two-dimensional projection. The local statistical model uses an F distribution.',[('Calibration data',results('calibration')),('Methods',analysis),white])],
6:[('Proposed review','<b>Drug-profile reproducibility, Lab 2.</b> Cosine similarity to the first batch','Inspect the five plates and check the reference drugs. With one review per lab, profile drift and cell count each found the weakest batch in 5 of 11 labs.',[('Batch data',results('by_batch')),('Review test',results('triage')),prod]),
 ('Control record',story.record_caption(),story.record_detail(),[res('Batch data','e10-certificate-predicts-answer.json'),('Checksums',repo+'blob/main/benchmark/SHA256SUMS'),white]),
 ('Benchmark playground',story.playground_caption(),story.playground_detail(),[('Playground',web+'benchmark/'),res('Variance data','e22-variance-by-factor.json'),('Scores',repo+'blob/main/benchmark/scores.json')]),
 ('Sharing layer',story.summaries_caption(),story.summaries_detail(),[('Method',repo+'blob/main/analysis/e12_field_normalization.py'),res('Result','e12-field-normalization.json'),white])],
7:[('Existing tools','','The lab supplies identity and contamination results. Datum Line would combine them with plate checks and a comparison across labs.',[('Landscape',docs('landscape'))])],
8:[('Funding','','Pre-revenue. The 18-month budget includes $884,000 in planned costs and the same amount in contingency, rounded to $1.8M.',[('Budget',arc(21)),('Roadmap',docs('roadmap')),('Funding options',docs('funders'))])],
10:[('Appendix','','',[])]}
ARROW='<svg aria-hidden="true" viewBox="0 0 24 24" width="0.95em" height="0.95em" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="display:inline-block;vertical-align:-0.1em"><path d="M7 17 17 7M9 7h8v8"/></svg>'
def link(v):
    attrs='' if v[1].startswith('#') else ' target="_blank" rel="noopener"'
    return f'<a href="{v[1]}"{attrs}>{v[0]}&nbsp;{ARROW}</a>'
LONG_NOTE=180      # characters: two lines beside the source links
def nav(t,k):
    ink,accent=('#c9cfd1','#3fe0a0') if k in (2,4,5,6) else ('#454c50','#0c7559')
    css="""<style>:host{position:relative}.cue,.cap,.pdf,.pdfv,[aria-hidden="true"][style*="bottom:22px"],[style*="bottom:44px"][style*="width:1168px"],a.doc,.cite,.foot{display:none!important}
.dlmeta{position:absolute;inset:0;z-index:99;pointer-events:none;color:INK;font:400 17px/1.3 Archivo,sans-serif;text-align:left}
.dlmeta .kicker{position:absolute;left:56px;top:35px;font:500 16px/1.15 'IBM Plex Mono',monospace;letter-spacing:.075em;text-transform:uppercase}
.dlmeta .kicker b{font-weight:500;margin-right:20px;color:ACC}
.dlmeta .refrow{position:absolute;left:56px;right:56px;bottom:29px;display:flex;align-items:center;justify-content:space-between;gap:26px;min-height:33px}
.dlmeta .sources{flex:none;display:flex;gap:19px;align-items:baseline;white-space:nowrap}
.dlmeta a,.dlmeta a:visited{color:ACC;text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px;pointer-events:auto}
.dlmeta.light{color:#454c50}.dlmeta.light a,.dlmeta.light a:visited,.dlmeta.light .kicker b{color:#0c7559}
.dlmeta .stage-note,.dlmeta .reader{text-wrap:pretty}
.dlmeta .reader{display:none}
:host(.details) .dlmeta .reader{display:inline}
:host(.details) .dlmeta .stage-note{display:none}
:host(.details) .dlmeta.long .refrow{flex-direction:column;align-items:flex-start;gap:5px;font-size:15px}
</style>""".replace('INK',ink).replace('ACC',accent)
    v=views[k]
    for j,(title,caption,info,urls) in enumerate(v):
        mark=route.names[k,j]
        if caption:
            # A legend: bold title, panels in order, n and interval. A quantity never breaks from its sign or unit.
            caption=re.sub(r'(?<=\bn) = |(?<=<i>P</i>) = ','&nbsp;=&nbsp;',re.sub(r'(?<=\d) (?=µ|&#181;)','&nbsp;',caption))
            caption=f'<b>Fig. {mark.lstrip("0")} |</b> {caption}.'
        if mark.startswith('A') and k!=10:
            urls=[*urls,('Appendix','#A0')]
        if len(v)>1 and k!=3:
            css+=f'<style>.flow.step-{j} .s:not(.s{j}){{display:none!important}}</style>'
        if len(v)>1:css+=f'<style>.flow:not(.step-{j}) ~ .nav{j}{{display:none!important}}</style>'
        # Two lines of note fit under a figure. A longer one gets the room from the figure, which steps down to 76% while D is on.
        # `scale`, not `transform`: the card's entrance animation holds `transform`.
        long=len(re.sub(r'<[^>]+>|&#?\w+;','.',info))>LONG_NOTE
        if long:
            at=f'.flow.step-{j} ' if len(v)>1 else ''
            css+=f'<style>:host(.details) {at}:is(.fig,.figcard){{scale:.76;transform-origin:0 0}}</style>'
        css+=f'<div class="dlmeta nav{j}{" light" if (k,j) in story.LIGHT else ""}{" long" if long else ""}"><div class="kicker"><b>{mark}</b>{title}</div><div class="refrow"><span><span class="stage-note">{caption}</span><span class="reader">{info}</span></span><span class="sources">{"".join(map(link,urls))}</span></div></div>'
    return t.replace('</template>',css+'</template>')
def edit(m):
    t=m[0];k=int(m[1])
    if k==0:return t.replace('</template>','<style>[aria-hidden=true][style*="bottom:22px"]{display:none!important}</style></template>')
    if k==1:t=decision.contrast(founder.transform(t,k))
    if k in [2,3]:
        t=micro.transform(t,k).replace("Share only your control wells","Start with the control wells")
        t=t.replace('&#8220;normal&#8221;</text>','In range</text>').replace('Compare your batch with 11 labs','Compare the new batch with prior runs')
        t=t.replace('AMG900 enlarged nuclei in all 11 labs','Nuclei were larger with AMG900 in all 11 labs')
        t=t.replace('How AMG900 blocks cell division','How AMG900 affects cell division')
        t=t.replace('>Share per row</span>','>Row share</span>')
    if k==2:t=hero.transform(workflow.transform(t).replace('AMG900','AMG 900'))
    if k==4:
        t=maps.transform(t,k).replace('As control cells drift from baseline,','Greater drift in DMSO controls').replace('drug responses become less reproducible','tracked with less reproducible drug responses')
    if k==5:
        t=controls.transform(t,k)
        t=decision.threshold(alignment.replace_chart(t))
        t=t.replace('From one lab to five, maps differ 55% less','Five-lab maps differ 55% less than one-lab maps').replace('Drug response agreement then levels off','Agreement on known drugs rose most at first')
    if k==6:t=story.add(decision.decision(t))
    if k in (7,8):
        t=business.transform(t,k)
        if k==8:
            t=t.replace('{benchmark_link}',link(('normalization benchmark',web+'benchmark/')))
    if k==10:t=other.index(t,link,web,analysis,route.LAST_TALK)
    if k==9:
        t=t.replace('There&#8217;s a tile for your lab.','There’s a tile for your lab').replace('Let&#8217;s map &#8220;normal&#8221; together.','Let’s map “normal” together').replace('Have control images? Talk to me.','Talk to Kat Titterton').replace('to start a nonprofit FRO, 18 months','for the first 18 months').replace('font-size:72px; font-weight:700;','font-size:64px; font-weight:700;')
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
    if k==4:
        t=anomaly.add(t).replace('Lab 2 · DMSO drift','Lab 2 DMSO drift')
    t=re.sub(r'(animation-delay:\s*)([0-9.]+)s',lambda m:m[1]+format(float(m[2])*.26,'.3f')+'s',t)
    return nav(t,k)

def render(s):
    s,_=set_meta(s,'Founder',{'tag':[v[0] for v in views[1]]})
    s,_=set_meta(s,'Product',{'tag':[v[0] for v in views[6]]})
    s=re.sub(r'<template id="t(\d+)">.*?</template>',edit,s,flags=re.S)
    s=s.replace('["The map", "The proof"]','["The map", "The proof", "Control check"]')
    s=s.replace('["The alignment", "The actives", "The standard"]','["The alignment", "The actives", "The standard", "Threshold calibration"]')
    s=s.replace('href="docs/"' ,f'href="{web}docs/"').replace('href="explainers/amg900/"',f'href="{web}explainers/amg900/"')
    return route.install(s)
