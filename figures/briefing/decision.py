"""Selected run comparison, calibration evidence and a worked decision example."""
from pathlib import Path
import csv, json, re
from dataclasses import dataclass
from statistics import mean, stdev
from scipy.stats import ttest_ind
from html import escape

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'analysis/control-drift'
PINK='#b91e6e'
GREEN='#0c7559'
INK='#14171a'
GRAY='#454c50'
PAPER='#f6f7f7'

def rows(stem):
    with (DATA/(stem+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

runs={int(r['run']):r for r in rows('by_batch') if r['lab']=='2'}
dates={b['run']:b['date'] for b in json.loads((ROOT/'results/e9-replay.json').read_text())['labs']['source_2']['batches']}
review={r['rule']:r for r in rows('triage') if r['exclude_failed']=='False'}
cal={r['method']:r for r in rows('calibration') if r['scope']=='all'}
assert review['count']['hits']==review['drift']['hits']=='5' and review['count']['labs']=='11'

def text(x,y,value,size=22,color=GRAY,w=400,anc='start'):
    return f'<text x="{x}" y="{y}" text-anchor="{anc}" font-size="{size}" font-weight="{w}" fill="{color}">{escape(str(value))}</text>'

def horizontal(x,y,x2):
    return f'<path d="M{x} {y}H{x2}" stroke="#cfd6d7" stroke-width="1.5"/>'

def title(a,b,dark=True):
    return (f'<h2 style="position:absolute;top:86px;left:56px;width:1168px;margin:0;font:600 44px/1.05 Archivo,Helvetica,sans-serif;letter-spacing:-.028em;color:{PAPER if dark else INK}">{a}<br>'
            f'<span style="color:{"#3fe0a0" if dark else GREEN}">{b}</span></h2>')

def card(labels,alt,dark=True):
    return ('<svg viewBox="0 0 1168 430" width="1168" height="430" role="img" '
            f'aria-label="{alt}" style="position:absolute;left:56px;top:204px;font-family:Archivo,Helvetica,sans-serif;font-variant-numeric:tabular-nums">'
            f'<rect width="1168" height="430" rx="16" fill="{PAPER if dark else "#fff"}"/>'
            +''.join(labels)+'</svg>')

# JUMP's recorded batch number differs from the date-ordered E9 run index.
# Keep the original identifiers in the input files and join on the full batch ID.

@dataclass(frozen=True)
class Batch:
    name: str
    date: str
    plates: tuple
    wells: int
    metric: dict

    @property
    def count(self):return mean(self.plates)
    @property
    def sd(self):return stdev(self.plates)

def selected():
    e9=json.loads((ROOT/'results/e9-replay.json').read_text())['labs']['source_2']['batches']
    by_id={r['batch']:r for r in e9}
    scored={r['batch']:r for r in runs.values()}
    with (ROOT/'results/cell-count-1053600681.csv').open(encoding='utf8',newline='') as f:
        plates=list(csv.DictReader(f))
    for key in ['20210726_Batch_7','20210830_Batch_11']:
        b=by_id[key]
        group=[p for p in plates if p['batch']==key]
        assert sorted(p['plate'] for p in group)==sorted(b['plates'])
        assert b['n_plates']==len(group)==int(scored[key]['test_plates'])
        assert int(scored[key]['test_wells'])==len(group)*4
        estimate=tuple(float(p['cells_per_well']) for p in group)
        assert round(mean(estimate),1)==b['cells_per_well']==float(scored[key]['count'])
        yield Batch('Batch '+key.rsplit('_',1)[1],b['date'],estimate,
                    sum(int(r['n_wells']) for r in group),scored[key])

early,late=selected()
diff=late.count-early.count
percent=100*diff/early.count
test=ttest_ind(late.plates,early.plates,equal_var=False,alternative='two-sided')
interval=test.confidence_interval()
count_note=f'Mean ± 1 SD across plates. Exploratory Welch test, <i>p</i> = {test.pvalue:.2f}'
count_detail=(f'95% CI for the change, {interval.low:.2f} to +{interval.high:.2f} nuclei per field. '
              'The test assumes independent plates in two selected batches. It cannot establish equivalence.').replace('-','−')

# Common geometry keeps the dates, batches, and zero baseline in place on 03 and 05.
LEFT=198
RIGHT=738
ROWS=(127,256)
def axis(maximum,unit,percent_ticks=False):
    x=lambda v:LEFT+(RIGHT-LEFT)*v/maximum
    g=[text(LEFT-22,47,'Lab 2',22,INK,600,'end')]
    for i in range(5):
        v=maximum*i/4
        tick=f'{v:.0%}' if percent_ticks else f'{v:.0f}'
        g.extend([f'<path d="M{x(v)} 61V324" stroke="#d5dbdc" stroke-width="1.5"/>',
                  f'<path d="M{x(v)} 324v7" stroke="#666e72" stroke-width="2"/>',
                  text(x(v),357,tick,anc='middle')])
    g.extend([f'<path d="M{LEFT} 61V324H{RIGHT}" fill="none" stroke="#666e72" stroke-width="2"/>',
              text((LEFT+RIGHT)/2,403,unit,22,INK,600,'middle')])
    for b,y in zip((early,late),ROWS):
        g.extend([text(LEFT-22,y-4,b.name,26,INK,600,'end'),
                  f'<text x="{LEFT-22}" y="{y+29}" text-anchor="end" font-family="IBM Plex Mono, monospace" font-size="20" fill="{GRAY}">{b.date}</text>'])
    return g,x

def bar(x,y,value,lo,hi,color):
    a,z=x(lo),x(hi)
    whisk=f'M{a:.2f} {y}H{z:.2f} M{a:.2f} {y-12}v24 M{z:.2f} {y-12}v24'
    return (f'<rect x="{LEFT}" y="{y-25}" width="{x(value)-LEFT:.2f}" height="50" fill="{color}"/>'
            f'<path d="{whisk}" stroke="#000" stroke-width="3" fill="none"/>')

def contrast(t):
    # Nuclei_Number_Object_Number is an image-level index averaged into a well
    # profile. The CSV column called cells_per_well is not a whole-well total.
    s,x=axis(200,'Estimated nuclei per image field')
    descriptions=[]
    for b,y,c in zip((early,late),ROWS,('#53b99b','#e55d9f')):
        s+=[bar(x,y,b.count,b.count-b.sd,b.count+b.sd,c),
            text(795,y-2,f'{b.count:.2f} ± {b.sd:.2f}',30,INK,600),
            text(795,y+32,f'{len(b.plates)} plates, {b.wells} DMSO wells',22,GRAY)]
        descriptions.append(f'{b.name}, {b.date}, {len(b.plates)} plates, {b.wells} DMSO wells, {b.count:.2f} ± {b.sd:.2f} estimated nuclei per image field.')
    alt='Lab 2. Equal plate weights. Whiskers show one sample standard deviation across plates. '+' '.join(descriptions)
    a=t.index('<div class="s s2"')
    b=t.index('<div class="team"',a)
    headline=title('Can we pool these two batches?',f'{late.name} averaged {diff:.2f} more nuclei per field (+{percent:.2f}%)',False)
    t=t[:a]+'<div class="s s2" style="position:absolute;inset:0;z-index:5">'+headline+card(s,alt,False)+'</div>'+t[b:]
    t=t.replace('Do my cells<br>','Can we pool<br>').replace('look &#8220;normal&#8221;?', 'this batch?')
    a=t.index('<div data-stage="key" class="normal-def"')
    b=t.index('<div class="s s2"',a)
    t=t[:a]+'<p style="margin:34px 0 0;font:400 28px/1.35 Archivo,sans-serif;color:#454c50">A partner lab just sent a new screen.</p></div>'+t[b:]
    return t

def threshold(t):
    s=[text(32,51,'Source of the threshold',23,INK,600),text(420,51,'Error from a 5% flag rate (percentage points)',23,INK,600),
       text(420,84,'Lower is better')]
    for j in range(5):
        x=420+j*162
        s+=[f'<path d="M{x} 102V370" stroke="#cdd5d6" stroke-width="1.5"/>',text(x,403,j,anc='middle')]
    for j,(code,label) in enumerate([('own_first','Local first run'),('other_matched_first','Other labs, same plate count'),('other_first','Other labs, all first runs'),('own_prior','All earlier local runs'),('local_F','Local statistical model')]):
        val=float(cal[code]['median_pp'])
        y=128+j*54
        fill=GREEN if j in (1,2) else GRAY
        s+=[text(32,y+8,label,23,INK),f'<rect x="420" y="{y-14}" width="{162*val}" height="28" fill="{fill}"/>',text(435+162*val,y+8,f'{val:.2f}',23,fill,600)]
    s+=[horizontal(420,370,1068)]
    result=title('A larger reference helped set the alert threshold','At equal plate counts, the advantage disappeared')
    result+=card(s,'External thresholds had 3.33 points of error at matched plate counts and 1.25 with the entire pool. Earlier local runs gave 1.24.')
    i=t.index('<h2 class="s s2"')
    return (t[:i]+'<div class="s s3">'+result+'</div>'+t[i:]).replace('.step-2 .s2 { opacity: 1;', '.step-2 .s2, .step-3 .s3 { opacity: 1;')

def decision(t):
    """A retrospective check against a separate readout from the reference drugs."""
    from datetime import date
    ordered=sorted(runs.values(),key=lambda r:dates[int(r['run'])])
    assert min(ordered,key=lambda r:float(r['agreement']))==late.metric
    first=date.fromisoformat(dates[2])
    last=date.fromisoformat(dates[13])
    X=lambda d:112+978*(date.fromisoformat(d)-first).days/(last-first).days
    Y=lambda v:315-(float(v)-.6)*615
    g=[text(32,46,'Drug response agreement with the first batch',24,INK,600)]
    for n in range(5):
        v=.6+n/10
        g.extend([horizontal(92,Y(v),1120),text(77,Y(v)+7,f'{v:.1f}',anc='end')])
    g.append('<path d="M92 69V315H1120" fill="none" stroke="#666e72" stroke-width="2"/>')
    points=[(X(dates[int(r['run'])]),Y(r['agreement'])) for r in ordered]
    coords=' '.join(f'{x:.1f},{y:.1f}' for x,y in points)
    g.append(f'<polyline points="{coords}" fill="none" stroke="#85969b" stroke-width="3.5"/>')
    for (x,y),r in zip(points,ordered):
        special=r in (early.metric,late.metric)
        c=GREEN if r==early.metric else PINK if special else '#62767b'
        name=r['batch'].split('_')[-1]
        g.append(f'<circle cx="{x}" cy="{y}" r="{9 if special else 5}" fill="{c}"><title>Batch {name}, {dates[int(r["run"])]}, {r["agreement"]}</title></circle>')
        if special:
            if r==early.metric:
                g.extend([f'<path d="M{x} {y-10}v-21" stroke="{c}" stroke-width="2"/>',
                          text(x,y-40,f'Batch {name}   {float(r["agreement"]):.3f}',23,c,600,'middle')])
            else:
                g.extend([f'<path d="M{x-9} {y}h-32" stroke="{c}" stroke-width="2"/>',
                          text(x-51,y+8,f'Batch {name}   {float(r["agreement"]):.3f}',23,c,600,'end')])
    for dt in (dates[2],early.date,late.date,dates[13]):
        x=X(dt)
        g.extend([f'<path d="M{x} 315v7" stroke="{GRAY}" stroke-width="2"/>',
                  f'<text x="{x}" y="354" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="20" fill="{GRAY}">{dt}</text>'])
    g.append(text(604,400,'Batch date',22,INK,600,'middle'))
    start=re.search(r'</style>\s*<div[^>]*>',t).end()
    rate=float(late.metric['median'])
    heading=title(f'<span style="color:#ef74ad">{rate:.0%} flagged</span> &nbsp;→&nbsp; Review before pooling',
                  'Batch 11 had the lowest drug agreement in Lab 2')
    return t[:start]+heading+card(g,'Lab 2, 12 batches compared with the first batch. Drug response agreement was 0.860 for Batch 7 and 0.628 for Batch 11, the lowest value.')+'</div></template>'
