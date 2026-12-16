"""The modeled market and 18-month ask, using the assumptions on A21/A22."""
from pathlib import Path
import ast, json, re

ROOT = Path(__file__).resolve().parents[2]
INK, TEXT, GREEN, PINK = '#14171a','#454c50','#0c7559','#be1e74'

def _assumptions():
    module = ast.parse((ROOT / 'figures/appendix_business.py').read_text())
    return {s.targets[0].id: ast.literal_eval(s.value) for s in module.body if isinstance(s,ast.Assign)
            and getattr(s.targets[0],'id',None) in ('MARKET','PRESEED','MULTIPLIER')}

def _text(x,y,s,colour=TEXT,weight=400,size=22,align='start'):
    return (f'<text x="{x:g}" y="{y:g}" font-family="Archivo, Helvetica, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{colour}">{s}</text>')

def _svg(graphics,description):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1168 430" width="1168" height="430" '
            f'role="img" aria-label="{description}" class="fig" style="position:absolute; left:56px; top:204px; display:block;">'
            + ''.join(graphics)+'</svg>')

def _milestones(data):
    budget=data['PRESEED']
    total=sum(v for _,_,v in budget)*data['MULTIPLIER']/1000
    partners=next(int(v.split()[0]) for name,v,_ in budget if name=='partner-lab bench time')
    labs=json.loads((ROOT/'results/e9-replay.json').read_text())['labs']
    batches=sum(len(s['batches']) for s in labs.values())
    stages=[f'Recruit {partners} labs for a blinded pilot','Record which plates each lab would review',
            'Compare alerts with independent repeats','Measure missed failures and needless reruns',
            'Ask partners to pay for the next delivery']
    g=['<rect x="355" y="0" width="813" height="430" rx="16" fill="#ffffff"/>',
       _text(0,48,'Today',INK,700,28),
       _text(0,112,f'{len(labs)} labs',GREEN,700,44),
       _text(0,163,f'{batches} batches',GREEN,700,44),
       _text(0,205,'Public JUMP data'),
       _text(0,239,'No revenue yet'),
       '<path d="M0 277 H305" stroke="#d3d8da" stroke-width="2"/>',
       _text(0,331,'Next funding goal',INK,700,28),
       _text(0,376,'Five years of FRO support'),
       _text(395,48,'Proposed milestones',INK,700,28)]
    for i,txt in enumerate(stages):
        y=117+i*68
        g.append(f'<path d="M395 {y-40} H1128" stroke="#dfe3e5" stroke-width="1.5"/>')
        col=PINK if i==1 else GREEN
        g.append(f'<g class="f" style="animation-delay:{.16*i:.2f}s">')
        g.append(_text(395,y+4,str(i+1),col,700,28))
        g.append(_text(458,y+4,txt,col if i==1 else INK,600 if i==1 else 400,28))
        g.append('</g>')
    desc=(f'Public data from {len(labs)} labs and {batches} batches. No revenue yet. Milestones in order. '
          +'. '.join(stages)+'. Then seek five-year FRO funding.')
    return f'Raising ${total:.1f}M to launch the nonprofit FRO','18 months to test whether alerts improve decisions',_svg(g,desc)

def transform(t: str,k: int)->str:
    assert k==8 and f'<template id="t{k}">' in t
    title,sub,graphic=_milestones(_assumptions())
    ink,accent=INK,GREEN
    opening=re.search(r'</style>\s*<div[^>]*>',t)
    assert opening
    heading=(f'<h2 style="position:absolute; left:56px; top:86px; width:1168px; margin:0; font-family: Archivo, Helvetica, sans-serif; '
             f'font-size:44px; font-weight:600; letter-spacing:-0.028em; line-height:1.05; color:{ink};">'
             f'{title}<br><span style="color:{accent};">{sub}</span></h2>')
    return t[:opening.end()]+heading+graphic+'</div></template>'
