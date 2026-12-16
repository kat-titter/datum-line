"""Selected run comparison, calibration evidence and a worked decision example."""
from pathlib import Path
import csv, json, re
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

def contrast(t):
    # E9 weights each plate equally, including the plate with only DMSO wells.
    # Whiskers show dispersion among plate means within one run, not a CI.
    from datetime import date
    from statistics import mean, stdev

    batches=json.loads((ROOT/'results/e9-replay.json').read_text())['labs']['source_2']['batches']
    by_run={b['run']:b for b in batches}
    with (ROOT/'results/cell-count-1053600681.csv').open(encoding='utf8',newline='') as f:
        plates=list(csv.DictReader(f))

    x0,scale=246,3.35
    x1=x0+200*scale
    label=x0-24
    s=[text(label,48,'Lab 2',24,INK,600,'end'),text(1128,48,'Mean ± SD',24,INK,600,'end')]
    for tick in range(0,201,50):
        x=x0+scale*tick
        s+=[f'<path d="M{x} 63V324" stroke="#d6dbdc" stroke-width="1.5"/>',
            f'<path d="M{x} 324v7" stroke="#666e72" stroke-width="2"/>',
            text(x,357,tick,anc='middle')]
    s+=[f'<path d="M{x0} 63V324H{x1}" fill="none" stroke="#666e72" stroke-width="2"/>',
        text((x0+x1)/2,402,'Estimated cells per well',24,INK,600,'middle')]
    descriptions=[]
    for j,(n,expected) in enumerate(((6,18),(11,5))):
        batch=by_run[n]
        group=[row for row in plates if row['batch']==batch['batch']]
        assert {r['plate'] for r in group}==set(batch['plates'])
        assert len(group)==batch['n_plates']==expected
        values=[float(r['cells_per_well']) for r in group]
        v,sd=mean(values),stdev(values)
        assert round(v,1)==batch['cells_per_well']==float(runs[n]['count'])
        d=date.fromisoformat(batch['date']).strftime('%d %B %Y')
        y=128+130*j
        lo,hi=x0+scale*(v-sd),x0+scale*(v+sd)
        path=f'M{lo:.2f} {y}H{hi:.2f} M{lo:.2f} {y-12}v24 M{hi:.2f} {y-12}v24'
        s+=[text(label,y-23,f'Run {n}',28,INK,600,'end'),
            text(label,y+8,d,anc='end'),text(label,y+37,f'{len(group)} plates',anc='end'),
            f'<rect x="{x0}" y="{y-26}" width="{v*scale:.2f}" height="52" fill="{PINK}"/>',
            f'<path d="{path}" stroke="#fff" stroke-width="6" fill="none"/>',
            f'<path d="{path}" stroke="{INK}" stroke-width="3" fill="none"/>',
            text(1128,y+9,f'{v:.1f} ± {sd:.1f}',28,INK,600,'end')]
        descriptions.append(f'Run {n}, {d}, {len(group)} plates, {v:.1f} ± {sd:.1f} estimated cells per well.')
    alt='Lab 2. Each plate contributes one DMSO mean. Whiskers show one sample standard deviation across plates. '+' '.join(descriptions)
    a=t.index('<div class="s s2"')
    b=t.index('<div class="team"',a)
    t=t[:a]+'<div class="s s2" style="position:absolute;inset:0;z-index:5">'+title('Can we pool these two runs?','The cell counts look almost identical',False)+card(s,alt,False)+'</div>'+t[b:]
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
    r=runs[11]; count=float(r['count'])
    s=[text(32,52,'Lab 2, run 11',26,INK,700),text(400,52,'What the controls show',24,INK,600),
       text(869,52,'Decision',24,INK,600),horizontal(30,80,1138)]
    for i,(label,note,value) in enumerate([
        ('Cell count','Run 6 had 164.5 cells per well',f'{count:.1f}'),
        ('Unusual DMSO wells','Median over 100 splits',f"{float(r['median']):.0%}"),
        ('Drug agreement','Cosine similarity to run 1',f"{float(r['agreement']):.3f}")]):
        y=134+104*i
        s+=[text(32,y,label,26,INK,600),text(32,y+33,note),text(400,y+20,value,42,PINK if i==1 else INK,600)]
    s+=[text(869,148,'Review',44,PINK,600),text(869,185,'before pooling',27,INK,600),
        text(869,259,'Inspect all five plates.'),text(869,292,'Check the drug controls'),text(869,325,'and request a repeat'),text(869,358,'if the shift persists.')]
    s+=[text(584,153,'Similar count'),text(584,257,'High flag rate'),text(584,361,'Lowest in lab 2')]
    start=re.search(r'</style>\s*<div[^>]*>',t).end()
    return t[:start]+title('Which plates need a second look?', 'A proposed review for the next delivery')+card(s,'Worked JUMP example. A screening lead would review lab 2 run 11 before combining it with earlier runs.')+'</div></template>'
