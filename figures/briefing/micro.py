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
    """04A and 04B share the same image grid. The right panel is the held-out confusion matrix."""
    from pathlib import Path
    import json

    s=_sub(s,r'Were these all grown in one lab\?<br>.*?</span>', 'One cell line, one solvent, 11 JUMP labs<br><span style="color:#0c7559;">Even without a drug, the cells look different</span>')
    s=_sub(s,r'Which lab grew them\?<br>.*?</span>', 'A classifier identified the lab <span style="color:#0c7559;">using only DMSO wells</span>')
    s=s.replace('same cells: <b', 'Cell line <b').replace('same stain: <span>', 'Assay <span>').replace('Cell Painting</b>, six dyes','Cell Painting</b>').replace('DMSO</b> vehicle control: solvent only, no drug','DMSO</b> control')
    s=s.replace('>public</b> JUMP data','>JUMP</b> data')
    s=s.replace('More public cell data<span','DMSO controls from 11 labs<span').replace('AI thirsty for large data pools','Performance on held-out plates')
    s=s.replace('>nuclei<span class="pdf">','>Nuclei<span class="pdf">').replace('>cell body<span class="pdf">','>Cell body<span class="pdf">')
    s=s.replace('class="flow step-0"','class="flow step-0" data-lab-test="1"',1)

    # Read the source table before constructing the axes. JSON uses lexicographic
    # source order, while the image grid and both matrix axes use numeric lab IDs.
    a=json.loads((Path(__file__).resolve().parents[2]/'results'/'e1.json').read_text())['all_sources']
    cm=a['confusion_matrix']
    labs=[int(name.split('_')[-1]) for name in cm['labels']]
    order=sorted(range(len(labs)),key=labs.__getitem__)
    raw=cm['rows_true_cols_pred']
    n=len(order)
    assert n==11 and sum(map(sum,raw))==a['n_wells']
    assert abs(a['chance']-1/n)<1e-9
    # Only three bins occur in E1. Fail if any new data would need another bin.
    bins=[('#e0e5e6','0%'),('#85cfb4','&gt;0 to &lt;1%'),('#0a5c46','99–100%')]
    x0,y0,dx,dy,w,h=72,68,29,25,25,21
    xmid=x0+((n-1)*dx+w)/2
    ymid=y0+((n-1)*dy+h)/2
    texts=[f'<text x="{xmid}" y="20" text-anchor="middle">Predicted lab</text>',
           f'<text transform="translate(21,{ymid}) rotate(-90)" text-anchor="middle">Actual lab</text>']
    cells=[]
    for i,ri in enumerate(order):
        y=y0+i*dy
        texts.append(f'<text x="{x0+i*dx+w/2}" y="54" text-anchor="middle">{labs[ri]}</text>')
        texts.append(f'<text x="58" y="{y+h/2+7.5}" text-anchor="end">{labs[ri]}</text>')
        total=sum(raw[ri])
        for j,cj in enumerate(order):
            v=raw[ri][cj]
            p=v/total
            assert p==0 or 0<p<.01 or .99<=p<=1,(labs[ri],labs[cj],p)
            color=bins[0 if p==0 else 1 if p<.01 else 2][0]
            title=f'Lab {labs[ri]} predicted as lab {labs[cj]}: {v:,} of {total:,} wells ({p:.3%})'
            cells.append(f'<rect class="f" style="animation-delay:{.30+.025*(i+j):.2f}s" x="{x0+dx*j}" y="{y}" width="{w}" height="{h}" rx="4" fill="{color}"><title>{title}</title></rect>')
    key=['<text x="416" y="85" font-weight="600">Share of row</text>']
    for i,(color,label) in enumerate(bins):
        y=105+38*i
        key.append(f'<rect x="416" y="{y}" width="{w}" height="{h}" rx="4" fill="{color}"/><text x="450" y="{y+18}">{label}</text>')
    matrix=f'''<div class="stat" style="position:absolute;left:648px;top:204px;width:576px;font:22px Archivo,Helvetica,sans-serif;color:#454c50">
    <div class="lab-score" data-stage="number"><b>{a['balanced_accuracy']:.1%}</b><span data-stage="label">balanced accuracy <span>({a['chance']:.0%} by chance)</span></span></div>
    <div class="cm"><svg viewBox="0 0 576 348" width="576" height="348" role="img" aria-label="Rows are actual labs and columns are predictions for {a['n_wells']:,} held-out wells. Each row sums to 100 percent." font-size="22" fill="#454c50" style="display:block">
    {''.join(texts)}{''.join(cells)}<g data-stage="key">{''.join(key)}</g></svg></div></div>'''
    s=_sub(s,r'<div class="stat" .*?(?=<div class="foot")',matrix)
    css="""<style id="micro-keys">
    [data-lab-test].step-0 .peek .startag {display:none!important}
    [data-lab-test].step-0 .peek:has(.startag) .tag {background:#be1e74!important}
    [data-lab-test].step-1 .tile:has(.startag) .tag {background:#be1e74!important}
    [data-lab-test].step-1 .startag {display:none!important}
    [data-lab-test] .h {width:1168px!important}
    [data-lab-test] .hint,[data-lab-test] .wn-m,[data-lab-test] .wn-l>.pdf {display:none!important}
    [data-lab-test].step-0 .same {top:188px!important;left:56px!important;gap:36px!important}
    [data-lab-test] .src03 {left:auto!important;right:56px;top:185px!important}
    [data-lab-test].step-0 .grid {width:1168px!important;left:56px!important;top:225px!important;gap:10px!important}
    [data-lab-test] .stain-cap {justify-content:flex-start;left:56px!important;top:619px!important}
    [data-lab-test].step-1 .grid {width:540px!important;top:204px!important}
    [data-lab-test] .wn {top:157px!important}
    [data-lab-test] .wn-r {left:648px!important}
    [data-lab-test] .lab-score {display:flex;align-items:baseline;gap:18px;white-space:nowrap;height:88px}
    [data-lab-test] .lab-score b {font-size:72px;line-height:.95;letter-spacing:-.045em;color:#14171a}
    [data-lab-test] .stain-cap .chan {gap:26px!important}
    [data-lab-test] .stain-cap .chan>span {gap:8px!important;white-space:nowrap}
    [data-lab-test].step-0 .stat, [data-lab-test].step-0 .wn,[data-lab-test] .cite {pointer-events:none}
    @media (prefers-reduced-motion:reduce) { [data-lab-test] .grid .tile, [data-lab-test].step-1 .tag {opacity:1!important} }
    </style>"""
    # Reuse the same calibrated 627 µm fields in the talk and the classifier.
    # A focused tile spans two columns and rows. The same field then gets a
    # proportionally longer scale bar. The PDF shows Lab 2 by default.
    tiles=list(re.finditer(r'<div class="tile"[^>]*>',s))
    assert len(tiles)==11
    idx=tiles[1].start()
    s=s[:idx]+s[idx:].replace('class="tile"','class="tile focus-field"',1)
    css+="""<style>
      [data-lab-test].step-0 .same,[data-lab-test].step-0 .src03,[data-lab-test].step-0 .wn,
      [data-lab-test].step-0 .stat,[data-lab-test].step-0 .h1,[data-lab-test].step-1 .h0,
      [data-lab-test].step-0 .tile .startag,[data-lab-test].step-0 .grid .tile .bar{display:none!important}
      [data-lab-test].step-0 .grid{grid-template-columns:repeat(7,minmax(0,1fr))!important;
         grid-template-rows:repeat(2,160px)!important;gap:8px!important;top:222px!important}
      [data-lab-test].step-0 .grid .tile {border-radius:9px!important;box-shadow:none!important;transform:none!important}
      [data-lab-test].step-0 .grid .tile .tag {opacity:1!important;animation:none!important;
         border-radius:4px!important;background:rgba(12,27,25,.86)!important;font-weight:500;line-height:1.15;color:white!important}
      [data-lab-test].step-0 .grid .tile .ring {display:none!important}
      [data-lab-test].step-0 .grid .tile .tag::before{content:"Lab "}
      [data-lab-test].step-0 .grid .tile.focus-field{grid-area:1 / 1 / span 2 / span 2}
      [data-lab-test].step-0 .grid .tile.focus-field .tag{background:#be1e74!important}
      [data-lab-test].step-0 .grid .tile.focus-field .bar{display:flex!important;opacity:1!important;transform:none!important;animation:none!important;right:16px!important;bottom:14px!important}
      [data-lab-test].step-0 .grid .tile.focus-field .bar span{font-size:18px!important}
      [data-lab-test].step-0 .grid .tile:hover,[data-lab-test].step-0 .grid .tile:focus-visible{outline:3px solid #0c7559;outline-offset:1px}
      [data-lab-test].step-0 .stain-cap{top:574px!important}
      [data-lab-test].step-0 .grid:after{content:"Select a field to enlarge";position:absolute;right:0;bottom:-49px;
         font:400 22px Archivo,sans-serif;color:#454c50;pointer-events:none}
      @media print{[data-lab-test].step-0 .grid:after{display:none}}
      @media(prefers-reduced-motion:no-preference){
        @keyframes focus-control {from{opacity:.68}to{opacity:1}}
        [data-lab-test].step-0 .grid .tile.focus-field img{animation:focus-control .24s ease-out both}}
    </style>"""
    return s.replace('</template>',css+'</template>')


def transform(t:str,k:int)->str:
    if k not in (2,3) or '<!--micro-view-->' in t:return t
    assert t.startswith(f'<template id="t{k}">')
    s=(_lab if k==2 else _game)(t)
    return s.replace('</template>','<!--micro-view--></template>')
