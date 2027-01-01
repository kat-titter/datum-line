"""Selected run comparison, calibration evidence and a worked decision example."""
from pathlib import Path
from base64 import b64encode
from functools import lru_cache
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

def rotated(x,y,value,size=22,color=INK,w=600):
    """A y-axis title, read bottom to top along the left axis and centred on (x, y)."""
    return f'<text transform="translate({x} {y}) rotate(-90)" text-anchor="middle" font-size="{size}" font-weight="{w}" fill="{color}">{escape(str(value))}</text>'

def horizontal(x,y,x2):
    return f'<path d="M{x} {y}H{x2}" stroke="#cfd6d7" stroke-width="1.5"/>'

def title(a,b,dark=True):
    return (f'<h2 style="position:absolute;top:86px;left:56px;width:1168px;margin:0;font:600 44px/1.05 Archivo,Helvetica,sans-serif;letter-spacing:-.028em;color:{PAPER if dark else INK}">{a}<br>'
            f'<span style="color:{"#3fe0a0" if dark else GREEN}">{b}</span></h2>')

def card(labels,alt,dark=True):
    return ('<svg class="figcard" viewBox="0 0 1168 430" width="1168" height="430" role="img" '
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
# Two examples from all-DMSO plates. The radiometric transfer function and
# physical width are identical across the two fields. Values are batch means.
IMAGES=ROOT/'figures/assets/lab2'
PAIR=json.loads((IMAGES/'fields.json').read_text())
assert PAIR['source']=='source_2' and PAIR['treatment']=='DMSO'
for batch,field in zip((early,late),PAIR['fields'],strict=True):
    assert field['batch']==batch.metric['batch']
    assert field['well']=='C04' and field['site']==1
    assert any(p['batch']==field['batch'] and p['plate']==field['plate'] and p['n_wells']=='384'
               for p in csv.DictReader((ROOT/'results/cell-count-1053600681.csv').read_text().splitlines()))

@lru_cache(maxsize=2)
def field_uri(index):
    return 'data:image/jpeg;base64,'+b64encode((IMAGES/PAIR['fields'][index]['render']).read_bytes()).decode('ascii')

def photo(index,x,y,size,large=False):
    field=PAIR['fields'][index]
    width=size*100/PAIR['field_width_um']
    r=x+size-15
    bottom=y+size-15
    caption=f"Lab 2, {field['batch']}, plate {field['plate']}, C04 site 1. DMSO. Full field, {PAIR['field_width_um']:.1f} µm."
    return (f'<g class="source-field"><title>{caption}</title>'
            f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="{field_uri(index)}"/>'
            f'<path d="M{r-width} {bottom}H{r}" stroke="#fff" stroke-width="4"/>'
            f'<text x="{r}" y="{bottom-10}" fill="white" text-anchor="end" font-size="{20 if large else 17}" '
            f'stroke="#080b0b" stroke-width="3" paint-order="stroke">100 µm</text></g>')

def stain_key(x,y):
    return (f'<rect x="{x}" y="{y-17}" width="18" height="18" rx="4" fill="#ef74ad"/>'
            +text(x+27,y,'Nuclei')
            +f'<rect x="{x+129}" y="{y-17}" width="18" height="18" rx="4" fill="#3fe0a0"/>'
            +text(x+156,y,'Cell body'))

def large_pair():
    body=[]
    for j,(x,b) in enumerate([(112,early),(664,late)]):
        body+=[text(x,155,b.name,26,INK,600),text(x+392,155,b.date,22,GRAY,400,'end'),
               photo(j,x,174,392,True)]
    body.extend([stain_key(112,607),text(1056,607,'DMSO, well C04, site 1',anc='end')])
    return ('<div class="s s3" style="position:absolute;inset:0;z-index:5">'
            +'<svg width="1168" height="638" role="img" aria-label="Two DMSO control fields five weeks apart in Lab 2, on one shared scale." '
            +'style="position:absolute;left:56px;top:0;font-family:Archivo,Helvetica,sans-serif">'
            +f'<text x="0" y="117" font-size="44" font-weight="600" fill="{INK}"><tspan fill="{PINK}">Lab 2</tspan> controls, five weeks apart</text>'+''.join(body)+'</svg></div>')

# Keep the images, batch labels and axes fixed while changing the readout.
LEFT=743
RIGHT=1126
ROWS=(122,262)
LAB_COLOR='#d84b92'

def fields(note=lambda b:''):
    """The two matched control fields, with their stain key. Both views of the pair open on this block."""
    g=[text(26,36,'Lab 2',24,PINK,600),text(100,36,'DMSO controls',24,INK,600)]
    for j,(px,b) in enumerate([(26,early),(301,late)]):
        g.extend([text(px+131,70,b.name+note(b),22,INK,600,'middle'),photo(j,px,86,262)])
    return g+[stain_key(26,403),text(563,403,'(shared intensity scale)',21,GRAY,400,'end')]

def axis(maximum,unit,percent_ticks=False):
    x=lambda v:LEFT+(RIGHT-LEFT)*v/maximum
    g=fields()
    for i in range(5):
        v=maximum*i/4
        tick=f'{v:.0%}' if percent_ticks else f'{v:.0f}'
        g.extend([f'<path d="M{x(v)} 324v7" stroke="#666e72" stroke-width="2"/>',
                  text(x(v),357,tick,color=INK,anc='middle')])
    g.extend([f'<path d="M{LEFT} 62V324H{RIGHT}" fill="none" stroke="#666e72" stroke-width="2"/>',
              text((LEFT+RIGHT)/2,403,unit,22,INK,600,'middle')])
    for b,y in zip((early,late),ROWS):
        g.extend([text(LEFT-16,y-3,b.name,23,INK,600,'end'),
                  f'<text x="{LEFT-16}" y="{y+24}" text-anchor="end" font-family="IBM Plex Mono, monospace" font-size="19" fill="{INK}">{b.date}</text>'])
    return g,x

def bar(x,y,value,lo,hi):
    a,z=x(lo),x(hi)
    whisk=f'M{a:.2f} {y}H{z:.2f} M{a:.2f} {y-10}v20 M{z:.2f} {y-10}v20'
    return (f'<rect x="{LEFT}" y="{y-17}" width="{x(value)-LEFT:.2f}" height="34" fill="{LAB_COLOR}"/>'
            f'<path d="{whisk}" stroke="#000" stroke-width="2.6" fill="none"/>')

# The count and the feature families on one axis (analysis/e23). The unit is one SD of the other ten labs' DMSO wells.
E23=json.loads((ROOT/'results/e23-same-count-different-cells.json').read_text())
COUNT=E23['count']
FAMILIES=E23['features']['families']
SHOWN=E23['features']['on_slide']
assert E23['early']['batch']==early.metric['batch'] and E23['late']['batch']==late.metric['batch']
assert COUNT['n_plates']==[len(early.plates),len(late.plates)] and COUNT['n_wells']==[early.wells,late.wells]
assert abs(COUNT['difference']-diff)<5e-3 and abs(COUNT['p_welch']-test.pvalue)<1e-4
assert abs(COUNT['ci95'][0]-interval.low)<5e-3 and abs(COUNT['ci95'][1]-interval.high)<5e-3
moved=[g for g in SHOWN if FAMILIES[g]['p_exact']<E23['features']['alpha']]
# The headline calls the count the same only when neither test finds a change and its own family stays in the shuffled range.
assert not COUNT['significant_at_0.05'] and COUNT['p_exact']>=.05 and 'nuclei count' not in moved
assert COUNT['ci95'][0]<0<COUNT['ci95'][1]
minus=lambda v:v.replace('-','−')
count_change=minus(f"{COUNT['percent']:+.1f}% (95% CI {COUNT['percent_ci95'][0]:+.1f}% to {COUNT['percent_ci95'][1]:+.1f}%)")
count_note=('<b>Morphological shift, Lab 2.</b> Dots, mean; lines, 95% CI; gray, 95th percentile of permuted batches. SD, other laboratories’ wells')      # SD is defined here because the axis carries only quantity and unit; n on the images, the count's interval in the headline and its p on its row
count_detail=minus(f"Plates are the unit. Welch test for the count. Dot, a family’s mean shift. Line, 95% interval. Gray, the 95th percentile with batch labels shuffled. Count change {diff:+.2f} nuclei per field, 95% CI {interval.low:+.2f} to {interval.high:+.2f}. Exact permutation p = {COUNT['p_exact']:.2f}. "
                   f"Families were fixed by CellProfiler measurement type before the comparison. Two selected batches. Equivalence is not established.")

def sentence(names):
    return names[0] if len(names)==1 else ', '.join(names[:-1])+' and '+names[-1]

def family_row(name,y,x,x0,x1):
    """One family: its name and mean absolute shift, the shuffled band, then the interval and the dot. Pink when it moved."""
    f=FAMILIES[name]
    flagged=name in moved
    c,weight=(PINK,600) if flagged else (INK,400)
    lo,hi=f['ci95']
    value=f"{f['mean_abs_shift']:.2f}"
    if name=='nuclei count':value+=f', p = {test.pvalue:.2f}'
    return [text(x0+10,y+22,name.capitalize(),22,INK,weight),
            text(x1,y+22,value,22,c,weight,'end'),
            f'<rect x="{x0}" y="{y+31:.1f}" width="{x(f["shuffled_p95"])-x0:.1f}" height="22" fill="#d5dadc"/>',
            f'<path d="M{x(lo):.1f} {y+42:.1f}H{x(hi):.1f}" stroke="{c}" stroke-width="3"/>',
            f'<circle cx="{x(f["mean_abs_shift"]):.1f}" cy="{y+42:.1f}" r="8" fill="{c}"/>']

def shift_axis(x,x0,x1,top,base,ticks):
    """The shared axis, and the key for the permutation null and the pink dot."""
    s=[]
    for v in ticks:
        s+=[f'<path d="M{x(v):.1f} {base}v7" stroke="#666e72" stroke-width="2"/>',
            text(x(v),base+33,f'{v:g}',color=INK,anc='middle')]
    return s+[f'<path d="M{x0} {top}V{base}H{x1}" fill="none" stroke="#666e72" stroke-width="2"/>',
              text((x0+x1)/2,base+66,'Mean absolute shift (SD)',22,INK,600,'middle'),
              f'<rect x="{x0}" y="386" width="30" height="22" fill="#d5dadc"/>',text(x0+40,403,'Permutation null'),
              f'<circle cx="{x0+252}" cy="396" r="8" fill="{PINK}"/>',text(x0+268,403,'Exceeds null',22,PINK)]

def contrast_alt():
    rows=' '.join(f"{g.capitalize()}, {FAMILIES[g]['n_features']} features, mean shift {FAMILIES[g]['mean_abs_shift']:.2f} SD, "
                  f"95% interval {FAMILIES[g]['ci95'][0]:.2f} to {FAMILIES[g]['ci95'][1]:.2f}, shuffled 95th percentile {FAMILIES[g]['shuffled_p95']:.2f}." for g in SHOWN)
    return (f'Lab 2 DMSO controls, {early.name} ({early.date}, {len(early.plates)} plates, {early.wells} wells) and {late.name} ({late.date}, {len(late.plates)} plates, {late.wells} wells). '
            f'Images share one intensity scale. Estimated nuclei per field {early.count:.2f} and {late.count:.2f}. Shifts in SDs of the other ten labs. '+rows)

def contrast(t):
    """One view: the two fields, the count on zero, and the feature families that moved."""
    x0,x1,top,base=600,1140,62,300
    worst=max(FAMILIES[g]['ci95'][1] for g in SHOWN)
    step=next(v for v in (.25,.5,1,2) if worst/v<=4.5)
    maximum=step*(int(worst/step)+1)
    def x(v):return x0+(x1-x0)*v/maximum
    s=fields(lambda b:f', {len(b.plates)} plates')
    pitch=(base-top)/len(SHOWN)
    for j,name in enumerate(SHOWN):
        s+=family_row(name,top+pitch*j,x,x0,x1)
    s+=shift_axis(x,x0,x1,top,base,[step*i for i in range(int(maximum/step)+1)])
    # Append both batch views after the original question and cost slides.
    b=t.index('<div class="team"')
    # The headline names the families that moved by more than one SD of the field. Every family that moved is pink on the figure.
    large=[g for g in moved if FAMILIES[g]['mean_abs_shift']>1]
    assert large
    headline=title(f'Similar count: {count_change}',f'Different cells: {sentence(large)} moved',False)
    return t[:b]+large_pair()+'<div class="s s4" style="position:absolute;inset:0;z-index:5">'+headline+card(s,contrast_alt(),False)+'</div>'+t[b:]

def threshold(t):
    # Row names right-align against the zero line, which is drawn as the y axis. The x title sits under its axis as
    # quantity and unit on one line, so the rows start 40 px higher and keep their pitch.
    x0,x1,top,base=340,1068,62,337
    unit=(x1-x0)/4
    s=[text(x0-16,46,'Source of the threshold',23,INK,600,'end')]
    for j in range(5):
        x=x0+j*unit
        if j:s.append(f'<path d="M{x:g} {top}V{base}" stroke="#cdd5d6" stroke-width="1.5"/>')
        s+=[f'<path d="M{x:g} {base}v7" stroke="#666e72" stroke-width="2"/>',text(x,base+33,j,anc='middle')]
    pitch=(base-top)/5
    for j,(code,label) in enumerate([('own_first','Local first run'),('other_matched_first','Other labs, same plate count'),('other_first','Other labs, all first runs'),('own_prior','All earlier local runs'),('local_F','Local statistical model')]):
        val=float(cal[code]['median_pp'])
        y=top+pitch*(j+.5)
        fill=GREEN if j in (1,2) else GRAY
        s+=[text(x0-16,y+8,label,23,INK,anc='end'),f'<rect x="{x0}" y="{y-14:g}" width="{unit*val:g}" height="28" fill="{fill}"/>',text(x0+15+unit*val,y+8,f'{val:.2f}',23,fill,600)]
    s+=[f'<path d="M{x0} {top}V{base}H{x1}" fill="none" stroke="#666e72" stroke-width="2"/>',
        text((x0+x1)/2,base+66,'Error from a 5% flag rate (percentage points)',22,INK,600,'middle')]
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
    # The rotated y title starts on the card's 32 px content edge, so the axis moves right to hold it and the tick values.
    # The last date label ends on the same margin at the right (1136).
    axis,end=116,1100
    X=lambda d:axis+20+934*(date.fromisoformat(d)-first).days/(last-first).days
    Y=lambda v:315-(float(v)-.6)*615
    g=[text(32,46,'Lab 2',24,PINK,600),text(108,46,'Drug response agreement with the first batch',24,INK,600),
       rotated(49,192,'Cosine similarity')]
    for n in range(5):
        v=.6+n/10
        g.extend([horizontal(axis,Y(v),end),text(axis-15,Y(v)+7,f'{v:.1f}',anc='end')])
    g.append(f'<path d="M{axis} 69V315H{end}" fill="none" stroke="#666e72" stroke-width="2"/>')
    points=[(X(dates[int(r['run'])]),Y(r['agreement'])) for r in ordered]
    coords=' '.join(f'{x:.1f},{y:.1f}' for x,y in points)
    g.append(f'<polyline points="{coords}" fill="none" stroke="#d875a9" stroke-width="3.5"/>')
    for (x,y),r in zip(points,ordered):
        special=r in (early.metric,late.metric)
        c=PINK if special else '#dc82b1'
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
                  f'<text x="{x}" y="354" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="22" fill="{GRAY}">{dt}</text>'])
    g.append(text((axis+end)/2,400,'Batch date',22,INK,600,'middle'))
    start=re.search(r'</style>\s*<div[^>]*>',t).end()
    rate=float(late.metric['median'])
    heading=title(f'<span style="color:#ef74ad">{rate:.0%} flagged</span> &nbsp;→&nbsp; Review before pooling',
                  'Drug agreement was lowest in Batch 11')
    return t[:start]+heading+card(g,'Lab 2, 12 batches compared with the first batch. Drug response agreement was 0.860 for Batch 7 and 0.628 for Batch 11, the lowest value.')+'</div></template>'
