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
# The model result (results/e21): a classifier trained on ten labs names the compound in the eleventh, scored as measured
# and after alignment. Held-out labs are scored one at a time, so each lab has its own pair of values.
e21=json.loads((repo/'results/e21-auc-lift.json').read_text())
lr=e21['all compounds']['name the compound']['logistic regression']
auc={int(k.split('_')[-1]):(v['as measured'],v["field's frame"]) for k,v in lr['by_held_out_lab'].items()}
lift=lr['lift_over_as_measured']
assert sorted(auc)==sorted(labs) and all(b>a for a,b in auc.values()) and lift['labs_higher']==f'{len(auc)} of {len(auc)}'
assert lift['ci95'][0]>0 and e21['chance']==0.5
shuffled=e21['all compounds']['name the compound']['control: training labels shuffled']['auc']
assert shuffled<0.51
amg=[(float(x['agree_field']),x['method'],x['lab'],x['batch']) for x in csv.DictReader((repo/'results/e12-points.csv').open()) if x['compound']=='AMG900' and x['method'] in ('raw','field')]
pairs=collections.defaultdict(dict)
for v,m,l,bt in amg:pairs[l,bt][m]=v
amg_up=sum(v['field']>v['raw'] for v in pairs.values())
assert len(pairs)==overall['n'] and amg_up==119
high=lr['labs_at_0.99_or_more_in_every_arm']
assert high=='6 of 11'
caption=(f"<b>Drug profiles before and after alignment.</b> Left, n = {overall['n']} batches. "
         f"Right, held-out laboratories (n = {e21['n_wells']:,} wells); mean &#916;AUC, {lift['mean']:.3f} (95% CI, {lift['ci95'][0]:.3f}&#8211;{lift['ci95'][1]:.3f}); six &#8805; 0.99 in both arms")
details=(f"Seven compounds. Plate-centered: each plate&#8217;s DMSO mean subtracted, the baseline for both panels. Left: each lab&#8217;s mean agreement with the other labs&#8217; average response to the same drug; {overall['gain']}/{overall['n']} batches rose (1 means the same direction of response), "
         f"AMG 900 in {amg_up}/{len(pairs)}. Lab means rose in {wins}/{len(labs)} (nominal two-sided sign test, <i>p</i> ≈ {p_lab:.3f}). "
         f"Against scaling to each batch&#8217;s own controls, {overall['better']}/{overall['n']} batches and {local_wins}/{len(labs)} lab means rose (<i>p</i> ≈ {p_local:.3f}). Labs share reference data. "
         f"Right: one-vs-rest ROC AUC averaged over compounds, logistic regression trained on ten labs, tested on the eleventh, {e21['n_plates']:,} plates; an AUC of 1 is perfect and 0.5 is chance. The interval is a bootstrap over held-out labs. {high} labs score 0.99 or more either way, so their gains are smaller than the marks. "
         f"With training labels shuffled the AUC is {shuffled:.3f}. The alignment was learned on DMSO wells only, against the DMSO wells of the other ten labs. It ran on pooled public profiles; no lab sent summaries.")

ink='#14171a'
gray='#454c50'
green='#0c7559'
pink='#b91e6e'

def txt(x,y,s,anchor='middle',color=ink,wt=400):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-weight="{wt}">{html.escape(str(s))}</text>'

def path(d,color=gray,lw=2):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{lw}"/>'

def start(x,y,color=gray):
    return path(f'M{x:.2f} {y-9}v18',color,3)

def end(x,y,color=gray):
    return f'<circle cx="{x:.2f}" cy="{y}" r="5" fill="{color}"/>'

def move(a,b,y,color):
    """One lab's move, to scale: a tick at the value as measured, a dot at the aligned value, a line between. Each mark is centred
    on its value and the tick is taller than the dot, so a gain too small to see reads as a dot on its tick, never as a loss."""
    return start(a,y,color)+path(f'M{a:.2f} {y}H{b:.2f}',color,3)+end(b,y,color)

def axis(g,X,x0,ticks,fmt,y0,y1):
    """A value axis broken from zero: zero, the break, then ticks with light guides."""
    for v in ticks:
        x=X(v)
        g+=[path(f'M{x:.2f} {y0}V{y1}','#d5dbdc',1.4),path(f'M{x:.2f} {y1}v7',gray,1.7),txt(round(x,2),y1+27,fmt(v),color=gray)]
    g+=[path(f'M{x0} {y0}V{y1}H{x0+14} M{x0+33} {y1}H{X(ticks[-1]):.2f} M{x0} {y1}v7',gray,1.8),
        path(f'M{x0+13} {y1+7}l10 -14 M{x0+23} {y1+7}l10 -14',gray,2.3),txt(x0,y1+27,'0',color=gray)]

def make_graph():
    """Two plots on one set of lab rows, one mark for both: the same drugs against other labs, and a model in a lab it never saw."""
    g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1132 406" width="1132" height="406" role="img" aria-label="Two plots, one row per lab. Left: all 11 labs agreed more closely with the other labs on the same drugs after alignment. Right: a model trained on ten labs named the compound better in the eleventh, in all 11 labs." style="font:22px Archivo,Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums">']
    X=lambda v:110+(v-.55)/.35*510
    A=lambda v:802+(v-.85)/.15*300
    y0,y1=42,312
    g+=[txt(28,26,'Lab',wt=600),txt(62,26,'Drug-profile similarity across labs',anchor='start',wt=600),
        txt(722,26,'Lab',wt=600),txt(754,26,'Compound classification',anchor='start',wt=600)]
    axis(g,X,62,[.55+.05*j for j in range(8)],'{:.2f}'.format,y0,y1)
    axis(g,A,754,[.85,.90,.95,1.0],'{:.2f}'.format,y0,y1)
    g+=[txt(365,y1+55,'Cosine similarity',color=ink),txt(952,y1+55,'AUC',color=ink)]
    for j,(i,t) in enumerate(labs.items()):
        y=58+j*24
        color=pink if i==2 else green
        name=dict(color=pink if i==2 else ink,wt=700 if i==2 else 400)
        a,b=auc[i]
        tooltip=(f"Lab {i}. {t['gain']}/{t['n']} batches improved. Mean similarity {t['raw']:.3f} to {t['field']:.3f} (Δ {t['diff']:+.3f}). "
                 f"Held out, AUC {a:.4f} to {b:.4f}.")
        g+=[f'<g><title>{html.escape(tooltip)}</title><rect x="0" y="{y-12}" width="1132" height="24" fill="transparent"/>',
            txt(28,y+7,i,**name),move(X(t['raw']),X(t['field']),y,color),
            txt(722,y+7,i,**name),move(A(a),A(b),y,color),'</g>']
    g+=[start(6,389),txt(20,396,'Plate-centered',anchor='start',color=gray),
        end(188,389),txt(202,396,'Aligned',anchor='start',color=gray)]
    return ''.join(g)+'</svg>'

def replace_chart(t):
    a,b=t.index('<h2 class="s s1"'),t.index('<h2 class="s s2"')
    original=t[a:b]
    head=original[:original.index('>',original.index('<h2'))+1]
    card=original[original.index('<div class="s s1">'):original.index('<svg ')]
    assert wins==len(labs)==len(auc)
    headline=(f'Aligning on control wells made drug profiles clearer<br>'
              f'<span style="color:#3fe0a0;">{overall["gain"]}/{overall["n"]} batches moved closer to other labs ({overall["gain"]/overall["n"]:.0%})</span></h2>')
    return t[:a]+head+headline+card+make_graph()+'</div></div>'+t[b:]
