"""Compute all slide 06 estimates from the paired, unrounded E12 batch records."""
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

# The sign test is nominal, since the leave-one-lab-out reference sets overlap.
from scipy.stats import binomtest
wins=sum(s['diff']>0 for s in labs.values())
p_lab=binomtest(wins,len(labs),alternative='two-sided').pvalue
local_wins=sum(s['field']>s['own'] for s in labs.values())
p_local=binomtest(local_wins,len(labs),alternative='two-sided').pvalue
caption=f"{overall['gain']}/{overall['n']} batches improved ({overall['gain']/overall['n']:.1%}) on a panel of seven reference drugs"
details=(f'Nominal lab sign test, <i>p</i> ≈ {p_lab:.3f}. Labs share reference data. '
         f'Against local scaling, {overall["better"]}/{overall["n"]} batches and {local_wins}/{len(labs)} lab means improved.')

ink='#14171a'
gray='#454c50'
green='#0c7559'
pink='#b91e6e'

def txt(x,y,s,anchor='middle',color=ink,wt=400):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-weight="{wt}">{html.escape(str(s))}</text>'

def path(d,color=gray,lw=2):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{lw}"/>'

def start(x,y,color=gray):
    return path(f'M{x:.2f} {y-8}v16',color,4.5)

def end(x,y,color=gray):
    return f'<path d="M{x:.2f} {y}l-11 -8v16Z" fill="{color}"/>'

def make_graph():
    g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1132 406" width="1132" height="406" role="img" aria-label="All 11 lab means rose after alignment. Each lab is compared with the average response to the same drugs in the other labs." style="font:22px Archivo,Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums">']
    X=lambda v:241+(v-.55)/.35*851
    g+=[txt(36,26,'Lab',wt=600),txt(127,26,'Batches',wt=600),
        txt(666,26,'Mean cosine similarity (higher = more aligned)',wt=600)]
    for j in range(8):
        v=.55+.05*j
        x=X(v)
        g+=[path(f'M{x:.2f} 42V322','#d5dbdc',1.4),path(f'M{x:.2f} 322v7',gray,1.7),txt(round(x,2),352,f'{v:.2f}',color=gray)]
    g+=[path('M189 42V322H203 M222 322H1092 M189 322v7',gray,1.8),path('M202 329l10 -14 M212 329l10 -14',gray,2.3),txt(189,352,'0',color=gray)]
    for j,(i,t) in enumerate(labs.items()):
        y=57+j*25
        a,b=X(t['raw']),X(t['field'])
        assert b-a>15
        color=pink if i==2 else green
        tooltip=f"Lab {i}. {t['gain']}/{t['n']} batches improved. Mean similarity {t['raw']:.3f} to {t['field']:.3f} (Δ {t['diff']:+.3f})."
        g+=[f'<g><title>{html.escape(tooltip)}</title><rect x="0" y="{y-12}" width="1120" height="25" fill="transparent"/>',
            txt(36,y+7,i,color=pink if i==2 else ink,wt=700 if i==2 else 400),txt(127,y+7,t['n'],color=pink if i==2 else gray),start(a,y,color),
            path(f'M{a+2:.2f} {y}H{b-9:.2f}',color,3.5),end(b,y,color),'</g>']
    g+=[start(371,387),txt(387,394,'Before alignment',anchor='start',color=gray),
        end(598,387),txt(612,394,'After alignment',anchor='start',color=gray)]
    return ''.join(g)+'</svg>'

def replace_chart(t):
    a,b=t.index('<h2 class="s s1"'),t.index('<h2 class="s s2"')
    original=t[a:b]
    head=original[:original.index('>',original.index('<h2'))+1]
    card=original[original.index('<div class="s s1">'):original.index('<svg ')]
    headline=(f'Drug responses agreed more closely in all {wins} labs<br>'
              f'<span style="color:#3fe0a0;">Mean similarity rose from {overall["raw"]:.3f} to {overall["field"]:.3f} (+{overall["diff"]:.3f})</span></h2>')
    return t[:a]+head+headline+card+make_graph()+'</div></div>'+t[b:]
