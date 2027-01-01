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

    s=_sub(s,r'Were these all grown in one lab\?<br>.*?</span>', 'One cell line, one solvent, 11 JUMP labs<br><span style="color:#0c7559;">Each lab has its own “normal”</span>')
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
    # The key sits in one row under the matrix, on the matrix's left edge, as every other key in the deck sits under its plot.
    # Rows are 1 px shorter and the header 12 px tighter to make its room; the top title keeps its whole text box inside the figure. Its baseline is the stain key's, left of it on the page.
    x0,y0,dx,dy,w,h=72,56,29,24,25,20
    xmid=x0+((n-1)*dx+w)/2
    ymid=y0+((n-1)*dy+h)/2
    texts=[f'<text x="{xmid}" y="21" text-anchor="middle" font-weight="600" fill="#14171a">Predicted lab</text>',
           f'<text transform="translate(21,{ymid}) rotate(-90)" text-anchor="middle" font-weight="600" fill="#14171a">Actual lab</text>']
    cells=[]
    for i,ri in enumerate(order):
        y=y0+i*dy
        accent='fill="#be1e74" font-weight="700"' if str(labs[ri])=='2' else ''
        texts.append(f'<text x="{x0+i*dx+w/2}" y="45" {accent} text-anchor="middle">{labs[ri]}</text>')
        texts.append(f'<text x="58" y="{y+h/2+7.5}" {accent} text-anchor="end">{labs[ri]}</text>')
        total=sum(raw[ri])
        for j,cj in enumerate(order):
            v=raw[ri][cj]
            p=v/total
            assert p==0 or 0<p<.01 or .99<=p<=1,(labs[ri],labs[cj],p)
            color=bins[0 if p==0 else 1 if p<.01 else 2][0]
            title=f'Lab {labs[ri]} predicted as lab {labs[cj]}: {v:,} of {total:,} wells ({p:.3%})'
            cells.append(f'<rect class="f" style="animation-delay:{.30+.025*(i+j):.2f}s" x="{x0+dx*j}" y="{y}" width="{w}" height="{h}" rx="4" fill="{color}"><title>{title}</title></rect>')
    ky=328.5
    key=[f'<text x="{x0}" y="{ky+17.5}" font-weight="600">Share of row</text>']
    # Entry starts measured from the printed labels at 22 px: 16 px between entries, 8 px from swatch to label, all inside the 576 px panel.
    for (color,label),x in zip(bins,(214,297,446),strict=True):
        key.append(f'<rect x="{x}" y="{ky}" width="{w}" height="{h}" rx="4" fill="{color}"/><text x="{x+w+8}" y="{ky+17.5}">{label}</text>')
    matrix=f'''<div class="stat" style="position:absolute;left:648px;top:204px;width:576px;font:22px Archivo,Helvetica,sans-serif;color:#454c50">
    <div class="lab-score" data-stage="number"><b>{a['balanced_accuracy']:.1%}</b><span data-stage="label">balanced accuracy <span>({a['chance']:.0%} by chance)</span></span></div>
    <div class="cm"><svg viewBox="0 0 576 352" width="576" height="352" role="img" aria-label="Rows are actual labs and columns are predictions for {a['n_wells']:,} held-out wells. Each row sums to 100 percent." font-size="22" fill="#454c50" style="display:block">
    {''.join(texts)}{''.join(cells)}<g data-stage="key">{''.join(key)}</g></svg></div></div>'''
    s=_sub(s,r'<div class="stat" .*?(?=<div class="foot")',matrix)
    css="""<style id="micro-keys">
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
    # In the talk, keep both Lab 2 batches in the original six-column grid.
    # The held-out classifier retains one tile per lab in the appendix.
    from .decision import field_uri, PAIR
    gallery=[]
    assets=Path(__file__).resolve().parents[1]/'assets/tile-composite'
    fields=json.loads((assets/'fields.json').read_text())
    width=min(v['field_um'] for v in fields.values())
    for lab in sorted(int(k.split('_')[1]) for k in fields):
        field=fields[f'source_{lab}']
        if lab==2:
            choices=[(f'Lab 2, Batch {v["batch"].split("_")[-1]}',field_uri(j),PAIR['field_width_um']) for j,v in enumerate(PAIR['fields'])]
        else:
            import base64
            src='data:image/jpeg;base64,'+base64.b64encode((assets/f'source_{lab}.jpg').read_bytes()).decode('ascii')
            choices=[(f'Lab {lab}',src,field['field_um'])]
        for label,url,size in choices:
            gallery.append(f'<button type="button" class="field" data-lab="{lab}" aria-label="Enlarge {label}">'
                f'<img alt="DMSO control, {label}" src="{url}" style="transform:scale({size/width:.6f})">'
                f'<span>{label}</span></button>')
    assert len(gallery)==12
    viewer=('<div class="gallery">' + ''.join(gallery) + '</div>'
            '<div class="field-hint">Select a field to enlarge</div>'
            '<button type="button" class="field-view" aria-label="Close enlarged field" hidden>'
            '<span class="field-photo"><img alt=""><span class="identity"></span>'
            f'<span class="scale" style="width:{10000/width:.6f}%">100 µm</span></span></button>')
    pos=s.index('<div class="grid"')
    s=s[:pos]+viewer+s[pos:]
    css+="""<style>
      [data-lab-test].step-0 :is(.same,.src03,.wn,.stat,.h1,.grid),
      [data-lab-test].step-1 :is(.gallery,.field-hint,.field-view,.h0){display:none!important}
      [data-lab-test].step-0 .stain-cap{top:609px!important}
      .gallery{position:absolute;left:56px;top:204px;width:1168px;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
      .field,.field-view,.field-photo{cursor:zoom-in;border:none;margin:0;padding:0;background:#0c0e10;overflow:hidden;
        border-radius:10px;position:relative;display:block;font:500 19px/1.2 Archivo,Helvetica,sans-serif}
      .field{aspect-ratio:1}
      .field img,.field-photo img{display:block;width:100%;height:100%;object-fit:cover}
      .field span,.field-photo .identity{position:absolute;top:8px;left:8px;border-radius:4px;
        color:white;padding:3px 7px;background:#0a5343}
      .field[data-lab="2"] span,.field-view[data-lab="2"] .identity{background:#b91e6e}
      .field[data-lab="2"]{box-shadow:0 0 0 3px #be1e74}
      .field:is(:focus-visible,:hover){outline:3px solid #0c7559;outline-offset:1px}
      .field[data-lab="2"]:is(:focus-visible,:hover){outline-color:#be1e74;outline-offset:3px}
      .field-view[hidden]{display:none}
      .field-view{position:absolute;inset:0;z-index:150;width:100%;height:100%;background:rgba(10,13,15,.84);
        display:grid;place-items:center;cursor:zoom-out;border-radius:0}
      .field-photo{height:636px;width:636px;display:block;cursor:zoom-out;box-shadow:0 0 0 1px #647473}
      .field-photo .identity{top:16px;left:16px;font:600 24px Archivo,sans-serif;padding:6px 12px}
      .field-photo .scale{position:absolute;right:20px;bottom:22px;color:white;border-bottom:5px solid white;text-align:right;
        font:500 20px/1.7 'IBM Plex Mono',monospace;text-shadow:0 1px 4px black;white-space:nowrap}
      .gallery .field:last-child:before{content:"";position:absolute;bottom:10px;right:9px;width:15.953%;height:3px;background:white;z-index:1}
      .gallery .field:last-child:after{position:absolute;right:9px;bottom:13px;content:"100 µm";
        color:white;text-align:right;white-space:nowrap;
        font:500 15px/1.5 Archivo,Helvetica,sans-serif;text-shadow:0 1px 4px black}
      .field-hint{position:absolute;right:56px;top:609px;font:400 22px Archivo,sans-serif;color:#454c50}
      @media print{.field-hint,.field-view{display:none!important}}
      @media(prefers-reduced-motion:no-preference){
        @keyframes focus-control {from{opacity:.50}to{opacity:1}}
        .field-photo{animation:focus-control .2s ease-out both}}
    </style>"""
    return s.replace('</template>',css+'</template>')

def transform(t:str,k:int)->str:
    if k not in (2,3) or '<!--micro-view-->' in t:return t
    assert t.startswith(f'<template id="t{k}">')
    s=(_lab if k==2 else _game)(t)
    return s.replace('</template>','<!--micro-view--></template>')
