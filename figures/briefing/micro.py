"""Presentation edits for the control workflow, drug comparison and lab challenge."""
import re


def _sub(s, pattern, value):
    out,n = re.subn(pattern,lambda _:value,s,count=1,flags=re.S)
    assert n==1,pattern
    return out


def _lab(s):
    # One heading per view. Retain the measured lab-specific fold range.
    s=_sub(s,r'The product is the data\.<br>.*?</span>', 'AMG900 enlarged nuclei in all 11 labs<br><span style="color:#3fe0a0;">1.3–2.1&#215; the nuclear area of DMSO controls</span>')
    s=_sub(s,r'Image as usual\. Send only the controls\.<br>.*?</span>', 'Share only your control wells<br><span style="color:#3fe0a0;">Compare your batch with 11 labs</span>')
    s=s.replace('viewBox="0 0 1124 366"', 'viewBox="0 -18 1124 366"')
    s=s.replace('>lab 2&#8217;s plate</text>', '>Lab 2 plate</text>').replace('>64 control wells sent</text>','>64 controls shared</text>').replace('>320 private, backed up free</text>', '>320 wells stay private</text>')
    s=s.replace('>11 labs&#8217; public images<tspan fill="#be1e74">, plus yours</tspan>', '>Reference map<tspan fill="#be1e74"> with your batch</tspan>')
    s=s.replace('>the check</text>', '>Distance from batch</text>').replace('>own lab</text>', '>Lab 2</text>').replace('>next lab</text>', '>Lab 6</text>')
    s=s.replace('>drugs match</text>', '>Control drugs responded</text>').replace('>cells grew as usual</text>', '>Cell count in range</text>')
    s=s.replace('>signal: nuclear area vs own DMSO</text>', '>Nuclear area relative to DMSO</text>').replace('>AMG900 blocks cell division: DNA doubles</text>', '>How AMG900 blocks cell division</text>')
    # The micrographs show two channel groups. The bar directly below a pair
    # of cells reports the median over plates, not a two-cell estimate.
    g='''<g class="f" style="animation-delay:1.65s" fill="#454c50" font-family="Archivo, Helvetica, sans-serif" font-size="23.1" data-stage="key">
    <rect x="452" y="211" width="18" height="18" rx="4" fill="#ef74ad"/><text x="478" y="228">Nuclei</text>
    <rect x="586" y="211" width="18" height="18" rx="4" fill="#3fe0a0"/><text x="612" y="228">Cell body</text>
    </g>'''
    s=s.replace('<text x="124.0" y="272.0"',g+'<text x="124.0" y="272.0"',1)
    # Map labels and a legend in the space formerly used for pitch copy.
    key='''<g class="f" style="animation-delay:1.65s" font-family="Archivo, Helvetica, sans-serif" font-size="22" fill="#454c50" data-stage="key">
    <circle cx="443" cy="283" r="5" fill="#0c7559"/><text x="458" y="290">DMSO well</text>
    <circle cx="603" cy="283" r="10" fill="#fff" stroke="#0c7559" stroke-width="2.5"/><text x="622" y="290">Lab mean</text>
    </g>'''
    s=_sub(s,r'<g class="f" style="animation-delay:3.6s"><svg x="372".*?</g>',key)
    s=s.replace('<g class="pop" style="animation-delay:3.0s"><svg x="834"', '''<g class="f" style="animation-delay:2.7s" font-family="Archivo, Helvetica, sans-serif" font-size="22" fill="#454c50" data-stage="key"><text x="978" y="157" text-anchor="middle">1&#215; = within-plate spread</text></g>
    <g transform="translate(0 47)"><g class="pop" style="animation-delay:3.0s"><svg x="834"''')
    s=_sub(s,r'<g class="f" style="animation-delay:3.6s"><svg x="836".*?</g>','</g>')
    return s


def _game(s):
    s=_sub(s,r'Were these all grown in one lab\?<br>.*?</span>', 'Did one lab grow all these cells?<br><span style="color:#0c7559;">Tap an image to reveal its lab</span>')
    s=_sub(s,r'Which lab grew them\?<br>.*?</span>', 'A classifier identified the lab<br><span style="color:#0c7559;">from control wells alone</span>')
    s=s.replace('same cells: <b', 'Cell line <b').replace('same stain: <span>', 'Assay <span>').replace('Cell Painting</b>, six dyes','Cell Painting</b>').replace('DMSO</b> vehicle control: solvent only, no drug','DMSO</b> control')
    s=s.replace('>public</b> JUMP data','>JUMP</b> data')
    s=s.replace('More public cell data<span','DMSO controls from 11 labs<span').replace('AI thirsty for large data pools','Performance on held-out plates')
    s=s.replace('names the lab<br>chance 9%', 'balanced accuracy<br>9% by chance').replace('>named lab</text>', '>Predicted lab</text>').replace('>true lab</text>', '>Actual lab</text>')
    s=_sub(s,r'<div class="bio" .*?(?=<div class="foot")','''<div class="bio" data-stage="key" style="position:absolute;left:674px;top:618px;width:512px;display:flex;align-items:center;justify-content:center;gap:9px;font:22px Archivo,Helvetica,sans-serif;color:#454c50">
    <span>Share per row</span><i style="width:20px;height:20px;border-radius:4px;background:#e4e8e9"></i><span>None</span><i style="width:20px;height:20px;border-radius:4px;background:#a3dcc6"></i><span>Few</span><i style="width:20px;height:20px;border-radius:4px;background:#0a5c46"></i><span>Most</span></div>''')
    s=s.replace('>nuclei<span class="pdf">','>Nuclei<span class="pdf">').replace('>cell body<span class="pdf">','>Cell body<span class="pdf">')
    s=s.replace('class="flow step-0"','class="flow step-0" data-lab-test="1"',1)
    css="""<style id="micro-keys">
    [data-lab-test].step-0 .peek .startag {display:none!important}
    [data-lab-test].step-0 .peek:has(.startag) .tag {background:#be1e74!important}
    [data-lab-test].step-1 .tile:has(.startag) .tag {background:#be1e74!important}
    [data-lab-test].step-1 .startag {display:none!important}
    [data-lab-test] .h {width:1168px!important}
    [data-lab-test] .hint,[data-lab-test] .wn-m,[data-lab-test] .wn-l>.pdf,[data-lab-test] .cm>.pdf {display:none!important}
    [data-lab-test].step-0 .same {top:195px!important;left:56px!important;gap:36px!important}
    [data-lab-test] .src03 {left:auto!important;right:56px;top:192px!important}
    [data-lab-test].step-0 .grid {width:1150px!important;left:65px!important;top:230px!important;gap:10px!important}
    [data-lab-test] .stain-cap {justify-content:center}
    [data-lab-test].step-0 .stain-cap {left:65px!important;top:620px!important;width:1150px}
    [data-lab-test].step-1 .stain-cap {left:56px!important;top:618px!important;width:500px}
    [data-lab-test].step-1 .grid {width:500px!important;top:225px!important}
    [data-lab-test] .wn {top:184px!important}
    [data-lab-test] .stat {top:224px!important}
    [data-lab-test] .stain-cap .chan {gap:26px!important}
    [data-lab-test] .stain-cap .chan>span {gap:8px!important;white-space:nowrap}
    [data-lab-test].step-0 .stat,[data-lab-test].step-0 .bio,[data-lab-test].step-0 .wn,[data-lab-test] .cite {pointer-events:none}
    @media (prefers-reduced-motion:reduce) { [data-lab-test] .grid .tile, [data-lab-test].step-1 .tag {opacity:1!important} }
    </style>"""
    return s.replace('</template>',css+'</template>')


def transform(t:str,k:int)->str:
    if k not in (2,3) or '<!--micro-view-->' in t:return t
    assert t.startswith(f'<template id="t{k}">')
    s=(_lab if k==2 else _game)(t)
    return s.replace('</template>','<!--micro-view--></template>')
