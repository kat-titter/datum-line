"""Compute all slide 06B estimates from the paired, unrounded E12 batch records."""
from pathlib import Path
import html, json, csv, collections
from statistics import mean
repo = Path(__file__).resolve().parents[2]
q=json.loads((repo/'results/e12-field-normalization.json').read_text())
w=collections.defaultdict(dict)
with (repo/'results/e12-points.csv').open() as f:
    for x in csv.DictReader(f):
        if x['compound'] not in q['compounds'] or x['method'] not in ('field','raw','own'):continue
        key=int(x['lab'].split('_')[-1]),x['batch'],x['method']
        assert x['compound'] not in w[key]
        w[key][x['compound']]=float(x['agree_field'])
totals=collections.defaultdict(list)
for i,b in sorted(set(k[:2] for k in w)):
    assert w[i,b,'raw'].keys()==w[i,b,'own'].keys()==w[i,b,'field'].keys()
    totals[i].append([mean(w[i,b,m].values())for m in ('raw','own','field')])
def stats(rows):
    a,o,b=map(mean,zip(*rows))
    return dict(n=len(rows),raw=a,own=o,field=b,diff=b-a,gain=sum(y>x for x,z,y in rows),better=sum(y>z for x,z,y in rows))
labs={i:stats(rows) for i,rows in totals.items()}
overall=stats(sum(totals.values(),[]))
for i,t in [(None,overall),*labs.items()]:
    src=q['by_lab'][f'source_{i}'] if i else q['every_batch']
    assert t['n']==src['n_batches']
    for m in ('raw','own','field'):assert round(t[m],3)==src['agree_field'][m]
    assert src['agree_field']['field_better_in']==f"{t['gain']} of {t['n']}"
    assert t['diff']>0
assert all(s['field']>s['own'] for i,s in labs.items() if i!=10) and labs[10]['field']<labs[10]['own']
assert overall['n']==125 and overall['gain']==121 and overall['better']==107

ink='#14171a'; gray='#454c50'; gr='#0c7559'; grid='#d7dcde'; light='#f6f7f7'; mint='#3fe0a0'
def txt(x,y,s,anchor='middle',color=ink,size=22,wt=400,attrs=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-size="{size}px" font-weight="{wt}" {attrs}>{html.escape(str(s))}</text>'
def path(d,color=gray,lw=2,attrs=''):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{lw}" {attrs}/>'
def starts(x,y):
    return path(f'M{x:.2f} {y-7}v14',gray,3.5)
def end(x,y):
    return f'<path d="M{x:.2f} {y}l-9 -7v14Z" fill="{gr}"/>'
def make_graph():
    g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1132 406" width="1132" height="406" role="img" aria-label="Each row compares one lab’s drug profiles with the other labs’ average for the same drugs. The total gives each batch equal weight." style="font-family:Archivo, Helvetica, Arial, sans-serif;font-variant-numeric:tabular-nums;">']
    X=lambda v: 215+(v-.55)/.35*484
    g+=[txt(26,27,'Lab',wt=700),txt(109,27,'Batches',wt=700),txt(444,27,'Mean cosine similarity',anchor='end',wt=700),txt(451,27,'(higher = more aligned)',anchor='start',color=gray),txt(767,27,'Change',wt=700)]
    for j in range(8):
        v=.55+.05*j;x=X(v)
        g+=[path(f'M{x:.2f} 43V322',grid,1.2),path(f'M{x:.2f} 322v7',gray,1.7),txt(round(x,2),353,f'{v:.2f}',color=gray)]
    g+=[path('M167 43V322H180 M201 322H700 M167 322v7',gray,1.8),path('M180 329l10 -14 M190 329l10 -14',gray,2.3),txt(167,353,'0',color=gray)]
    for j,(i,t) in enumerate(labs.items()):
        y=57+j*25
        a,b=X(t['raw']),X(t['field'])
        assert b-a>11
        tooltip=f"Lab {i}   {t['gain']}/{t['n']} batches improved. Mean cosine similarity rose from {t['raw']:.4f} to {t['field']:.4f} ({t['diff']:+.4f})."
        g+=[f'<g class="arow"><title>{html.escape(tooltip)}</title><rect x="0" y="{y-12}" width="812" height="25" fill="transparent"/>',
            txt(26,y+7,i),txt(109,y+7,t['n'],color=gray),starts(a,y),
            path(f'M{a+1.7:.2f} {y}H{b-7:.2f}',gr,3.6),end(b,y),
            txt(767,y+7,f"{t['diff']:+.3f}",color=gr),'</g>']
    g+=[starts(264,388),txt(278,395,'Before alignment',anchor='start',color=gray),end(473,388),txt(483,395,'After alignment',anchor='start',color=gray)]
    g+=[path('M825 10V396', '#cfd6d7',1.5)]
    n=overall['n'];k=overall['gain'];own=overall['better'];mid=981
    g+=[txt(mid,43,'Mean across batches',wt=700),
        txt(mid-24,97,f"{overall['raw']:.3f}",anchor="end",size=44,wt=600),
        path(f'M{mid-13} 82h26m-10 -10l10 10-10 10',gray,3,'stroke-linecap="round" stroke-linejoin="round"'),
        txt(mid+24,97,f"{overall['field']:.3f}",anchor="start",size=44,wt=600,color=gr),
        txt(mid,138,f"({overall['diff']:+.3f})",color=gr,size=28,wt=600),
        txt(mid,178,'Each batch counts equally',color=gray),
        path('M849 207H1115','#cfd6d7',1.5),
        txt(mid,248,'Batches that improved',wt=700),
        txt(mid,322,f"{k}/{n}",color=gr,size=72,wt=700),
        txt(mid,368,f"({100*k/n:.1f}%)",color=gr,size=28,wt=600)]
    return ''.join(g)+'</svg>'
def replace_chart(t):
    a,b=t.index('<h2 class="s s1"'),t.index('<h2 class="s s2"')
    original=t[a:b]
    head=original[:original.index('>',original.index('<h2'))+1]
    card=original[original.index('<div class="s s1">'):original.index('<svg ')]
    headline=f'After DMSO alignment,<br><span style="color:#3fe0a0;">all {len(labs)} labs agreed more closely on drug responses</span></h2>'
    return t[:a]+head+headline+card+make_graph()+'</div></div>'+t[b:]
