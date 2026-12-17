"""The three founder views, retaining the original assets, timing and controls."""
import re

CSS="""<style id="founder-layout">
[data-founder] .team {position:absolute;left:56px;top:86px;width:1168px;height:544px;display:grid!important;grid-template-columns:234px minmax(0,1fr) 390px;grid-template-rows:44px auto;gap:24px 40px!important}
[data-founder] .intro {display:flex;grid-column:1/-1;gap:24px;align-items:baseline;font:500 28px Archivo,Helvetica,sans-serif;color:#0c7559}
[data-founder] .intro h2 {font-weight:600!important}
[data-founder] .team>div:nth-child(2) {width:auto!important;align-items:flex-start}
[data-founder] .team>div:nth-child(2)>div:first-child {width:234px!important;height:234px!important}
[data-founder] .team>div:nth-child(2)>div:nth-child(2) {display:none!important}
[data-founder] .cv {font-size:22px!important;color:#454c50!important}
[data-founder] .tl {margin-top:0!important;height:468px!important}
[data-founder] .tl .row>div:last-child>div {width:136px!important}
[data-founder] .team>div:last-child {width:390px!important}
[data-founder] .ft.evidence {display:flex!important;flex-direction:column;height:468px!important;gap:12px!important}
[data-founder] .ft.evidence>a>div,[data-founder] .ft.evidence>div {justify-content:center!important;padding:12px 21px!important}
[data-founder] .ft.evidence>a>div>span:last-child,[data-founder] .ft.evidence>div>span:last-child {color:#454c50!important}
[data-founder] .pdf,[data-founder] .pdfv,[data-founder] .cue {display:none!important}
[data-founder].step-0 .s {display:none!important}
[data-founder].step-4 .s4 {opacity:1;pointer-events:auto}
[data-founder] .s.s1 {top:86px!important;bottom:92px!important;background:none!important}
[data-founder] .s.s1 {justify-content:flex-start!important;gap:0!important}
[data-founder] .s.s1 h2 {margin-top:68px!important;font-size:92px!important}
[data-founder] .s.s1 .mycell {top:14px!important;right:120px!important;gap:16px!important}
[data-founder] .normal-def {margin-top:46px!important;align-items:center;gap:24px!important}
[data-founder] .normal-def>span:first-child {font-size:22px!important;color:#454c50!important;font-weight:500!important}
[data-founder] .normal-def>span:nth-child(2),[data-founder] .normal-def>span:nth-child(4) {display:none!important}
[data-founder] .benches {position:absolute;bottom:8px;left:56px}
[data-founder] .cellkey {display:flex;align-items:center;justify-content:center;gap:10px;font:22px Archivo,Helvetica,sans-serif;color:#454c50}
[data-founder] .cellkey i {width:17px;height:17px;border-radius:4px;background:#ef74ad}
[data-founder] .cellkey i+i {margin-left:8px;background:#3fe0a0}
[data-founder] .s.s2 {gap:30px!important;background:none!important}
[data-founder] .wc>span:first-child {font-size:28px!important;color:#14171a!important}
[data-founder] .wc .cost>div>span:first-child {font-family:Archivo,Helvetica,sans-serif!important;letter-spacing:normal!important;text-transform:none!important}
[data-founder] .s.s2 .cost.c2 {border-top:1px solid #dfe3e5}
[data-founder] .wc {padding:22px!important;gap:17px!important}
[data-founder] .cost {grid-template-columns:44px minmax(0,1fr)!important}
[data-founder] .cost svg {width:42px;height:42px}
[data-founder] .ft.evidence>div,[data-founder] .ft.evidence>a {min-height:0;flex:1 1 0!important;box-sizing:border-box}
[data-founder] .ft.evidence>div {padding-block:0!important}
@media (prefers-reduced-motion:reduce){[data-founder] .s,[data-founder] .team {transition:none!important}[data-founder] .row,[data-founder] .bq {opacity:1!important}}
</style>"""


def transform(t:str,k:int)->str:
    if k!=1 or 'id="founder-layout"' in t:return t
    assert t.startswith('<template id="t1">')
    t=t.replace('class="flow step-0"','class="flow step-0" data-founder="1"',1)
    t=t.replace('* { animation: none !important; opacity: 1 !important; }','* { animation: none !important; }')
    # Keep the original grid when removing the superseded navigation.
    a=t.index('<style>.cue i{')
    b=t.index('<div class="team"',a)
    t=t[:a]+t[b:]
    name=re.search(r'<h2 [^>]*>Kat Titterton</h2>',t)[0]
    t=t.replace(name,'')
    t=re.sub(r'(<div class="team"[^>]*>)',r'\1<div class="intro">'+name+'<span data-stage="label">Scientific lead</span></div>',t,1)
    t=t.replace('class="ft talk"','class="ft evidence"').replace('>resume <svg','>Resume <svg')
    t=t.replace('>two in Nature Communications <svg', '>Two in <i>Nature Communications</i> <svg')
    t=t.replace('>co-inventor, Axiom Bio</span>','>Co-inventor at Axiom Bio</span>').replace('>two Cell Painting datasets <svg','>Two Cell Painting datasets <svg')
    t=t.replace('>expansion microscopy<span','>Expansion microscopy<span').replace('>tau immunotherapy<span','>Tau immunotherapy<span').replace('>electrophysiology<span','>Electrophysiology<span').replace('>neuroscience, math<span','>Neuroscience, math<span')
    # The lab image is one representative cell, not a definition of normal.
    t=t.replace('>my cells, lab 2</span>','>Lab 2 DMSO control</span>').replace('>DMSO, no drug</span>', ' class="cellkey" data-stage="key"><i></i>Nucleus<i></i>Cell body</span>')
    t=t.replace('>&#8220;normal&#8221;</span>', '>Compare with</span>').replace('published images</span>','Published images</span>').replace('past data</span>','Past runs</span>')
    t=re.sub(r'(?m)^[ \t]+$', '', t)
    return t.replace('</template>',CSS+'</template>')
