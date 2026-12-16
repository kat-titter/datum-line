"""Slide 05. Preserve the original map and use the matched E9/E10 timeline."""
from pathlib import Path
from datetime import date
import re, json

DATA=Path(__file__).resolve().parents[2]/'results'
INK='#14171a'
SOFT='#454c50'
PINK='#be1e74'
GREEN='#0c7559'

def load(name):
    return json.loads((DATA/name).read_text())

def label(x,y,s,anchor='start',weight=400,colour=SOFT,size=22):
    return (f'<text x="{x}" y="{y}" font-family="Archivo, Helvetica, sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}" text-anchor="{anchor}">{s}</text>')

def map_key():
    # x=520 is the centre of the 1000-unit panel. Size to the rendered 22px.
    key='<g class="f" style="animation-delay:1.4s">'
    key+='<circle cx="157" cy="545" r="6" fill="#0a5c46"/>'
    key+=label(177,556,'DMSO well',size=31.9)
    key+='<circle cx="406" cy="545" r="23" fill="white" stroke="#549883" stroke-width="4"/>'
    key+=label(406,556,'6','middle',700,INK,31.9)+label(444,556,'Lab average',size=31.9)
    key+='<circle cx="698" cy="545" r="6" fill="#be1e74"/>'
    key+=label(718,556,'Lab 2 in June',size=31.9)
    return key+'</g>'

def ruler():
    value=load('e13-baseline-density.json')['field_reference_by_labs']['1']['mean']
    right='<g class="f" style="animation-delay:1.9s">'
    right+=label(1090,133,f'{value:.1f}×',weight=700,colour=GREEN,size=104.3)
    right+=label(1090,190,'Mean distance between labs',weight=700,colour=INK,size=31.9)
    right+=label(1090,234,'in units of within-plate spread',size=31.9)
    for y,unit,caption,c,delay in [(341,1,'Within a plate',SOFT,2.0),(457,value,'Between labs',GREEN,2.4)]:
        right+=label(1090,y-22,caption,size=31.9)
        right+=f'<rect class="bar" x="1090" y="{y}" width="{70*unit:.1f}" height="24" fill="{c}" style="animation-delay:{delay}s"/>'
        right+=label(round(1110+70*unit,1),y+23,f'{unit:g}×' if unit==1 else f'{unit:.1f}×',colour=c,size=31.9)
    return right+'</g>'

def timeline():
    e9=load('e9-replay.json')['labs']['source_2']['batches']
    e10=load('e10-certificate-predicts-answer.json')
    corr=e10['inside_labs']['drift_vs_agreement_with_own_baseline']
    series=e10['batches']['source_2']
    events={b['batch']:b for b in e9}
    assert len(series)==len(events)==13 and all(b['drift']==events[b['batch']]['from_baseline'] for b in series)
    assert [b['run'] for b in series if b['outside']]==[11,12,13]
    x=lambda day:round(66+(day-date(2021,6,1)).days*4.8,1)
    g=[]
    for i,(field,y,lo,hi,ticks,title) in enumerate([
        ('drift',46,0,15,[0,5,10,15],'Lab 2 · DMSO drift from June baseline (plate spreads)'),
        ('agree_own_baseline',207,.5,1,[.5,.75,1],'Drug response vs June baseline (cosine similarity)')]):
        height=113
        Y=lambda z:round(y+height*(hi-z)/(hi-lo),1)
        g.append(label(66,y-16,title,weight=700,colour=INK))
        g.append(f'<rect x="66" y="{y}" width="648" height="{height}" fill="#eceeef"/>')
        for v in ticks:
            g.append(label(52,Y(v)+7,f'{v:g}','end'))
            g.append(f'<path d="M66 {Y(v)} h648" stroke="#d1d6d8" stroke-width="1.4"/>')
        g.append(f'<path d="M66 {y} v{height} h648" stroke="#666e72" fill="none" stroke-width="2"/>')
        points=[(x(date.fromisoformat(events[b['batch']]['date'])),Y(b[field]),b) for b in series if b[field]!=None]
        d='M'+' L'.join(f'{a} {b}' for a,b,_ in points)
        g.append(f'<path class="draw" pathLength="1" d="{d}" fill="none" stroke="{PINK}" stroke-width="3.4" stroke-linejoin="round" style="animation-delay:{i*.45}s"/>')
        for px,py,point in points:
            g.append(f'<g class="pop" style="animation-delay:{i*.45+.0025*(px-66):.2f}s"><circle cx="{px}" cy="{py}" r="6.5" fill="{PINK}"/>')
            if point['outside']:
                g.append(f'<circle cx="{px}" cy="{py}" r="12" stroke="{PINK}" stroke-width="2.5" fill="none"/>')
            g.append('</g>')
    for month in range(6,11):
        day=date(2021,month,1)
        g.append(label(x(day),351,day.strftime('%b'),'middle'))
        g.append(f'<path d="M{x(day)} 320 v7" stroke="#666e72" stroke-width="2"/>')
    g.append(f'<circle cx="199" cy="383" r="6.5" fill="{PINK}"/>'+label(218,390,'Lab 2 batch'))
    g.append(f'<circle cx="381" cy="383" r="6.5" fill="{PINK}"/><circle cx="381" cy="383" r="12" stroke="{PINK}" stroke-width="2.5" fill="none"/>'+label(405,390,'Flagged by controls'))
    g.append('<g class="f" style="animation-delay:1.9s">')
    g.append(label(795,82,f'Across {corr["n_labs"]} labs',weight=700,colour=INK))
    g.append(label(795,173,f'−{abs(corr["spearman"]):.2f}',weight=700,colour=GREEN,size=72))
    g.append(label(795,218,'Spearman correlation',weight=700,colour=INK))
    g.append(label(795,251,'between control drift and'))
    g.append(label(795,279,'drug response similarity'))
    g.append(label(795,330,f'{corr["n_batches"]} follow-up batches'))
    g.append('</g>')
    return ''.join(g)

def transform(t: str,k: int)->str:
    if 'data-map-revision="2"' in t: return t
    assert '<template id="t4">' in t
    for i,(a,b) in enumerate([('One cell line across 11 labs','Each lab has its own “normal”'),('As control cells drift from baseline,','drug responses become less reproducible')]):
        t,n=re.subn(f'(<h2 class="s s{i}"[^>]+>).*?</h2>',lambda m:m[1].replace('width:900px','width:1168px')+a+'<br><span style="color:#3fe0a0;">'+b+'</span></h2>',t,count=1)
        assert n==1
    start=t.index('<g class="f" style="animation-delay:2.9s"><circle cx="34"')
    end=t.index('<style>@keyframes dl-fly',start)
    t=t[:start]+map_key()+t[end:]
    start=t.index('<g class="f" style="animation-delay:2.4s"><text x="1090.0"')
    end=t.index('</svg>',start)
    t=t[:start]+ruler()+t[end:]
    start=t.index('aria-label="Left: lab 2')
    end=t.index('</svg>',start)
    t=t[:start]+('data-map-revision="2" aria-label="Lab 2, June to October 2021. Its three flagged batches had the lowest agreement with its first drug responses. Across labs, greater control drift correlated with lower drug response similarity." style="display:block; width:100%; height:100%;">')+timeline()+t[end:]
    t=re.sub('(<span [^>]*>fig 4</span>).*?</span></div>',lambda m:m[1]+
             ' Lab 2, June–October 2021. Drift measures DMSO distance from baseline in within-plate spreads. Rings flag batches with most plates closer to another lab. Drug responses are compared with the first batch, so the lower series starts at batch 2. Spearman correlation after centering within lab, permutation p = 0.0005. JUMP [7], results/e9 and e10, archive A6</span></div>',t)
    return t
