"""The map of DMSO wells (talk view 07) and the matched E9/E10 timeline (appendix A5)."""
from pathlib import Path
from datetime import date
import csv
import math, re, json
from functools import lru_cache
from parts import greens

DATA=Path(__file__).resolve().parents[2]/'results'
INK='#14171a'
SOFT='#454c50'
PINK='#be1e74'
GREEN='#0c7559'

def load(name):
    return json.loads((DATA/name).read_text())

# A batch name sits among other labs' wells: a halo in the plot's ground keeps the name readable and removes no well.
HALO='paint-order:stroke;stroke:#eceeef;stroke-width:7px;stroke-linejoin:round'

def label(x,y,s,anchor='start',weight=400,colour=SOFT,size=22):
    return (f'<text x="{x}" y="{y}" font-family="Archivo, Helvetica, sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}" text-anchor="{anchor}">{s}</text>')

def batch_of():
    """Plate to batch for Lab 2, from the committed plate counts."""
    with (DATA/'cell-count-1053600681.csv').open() as f:
        return {r['plate']:r['batch'] for r in csv.DictReader(f)}

def window(rows,marked,x0,y0,w,h,pad=.06):
    """One scale for both axes. Holds the middle 99% of wells, as the archive map does, and every well of the marked batches."""
    def limits(key):
        v=sorted(float(r[key]) for r in rows)
        lo,hi=v[int(.005*(len(v)-1))],v[int(.995*(len(v)-1))]
        m=[float(r[key]) for r in marked]
        lo,hi=min(lo,*m),max(hi,*m)
        return lo-pad*(hi-lo),hi+pad*(hi-lo)
    (a,b),(c,d)=limits('pc1'),limits('pc2')
    unit=min(w/(b-a),h/(d-c))
    a,c=(a+b)/2-w/unit/2,(c+d)/2-h/unit/2
    inside=lambda r:0<=float(r['pc1'])-a<=w/unit and 0<=float(r['pc2'])-c<=h/unit
    scale=((lambda v:x0+(v-a)*unit),(lambda v:y0+h-(v-c)*unit),(a,a+w/unit),(c,c+h/unit))      # the axes' ticks come from this same mapping
    return (lambda r:x0+(float(r['pc1'])-a)*unit),(lambda r:y0+h-(float(r['pc2'])-c)*unit),inside,scale

def centre(points,X,Y):
    """A lab's average: the mean of its plates, each plate one vote."""
    plates={}
    for r in points:plates.setdefault(r['plate'],[]).append((X(r),Y(r)))
    means=[[sum(v)/len(v) for v in zip(*p)] for p in plates.values()]
    return [sum(v)/len(v) for v in zip(*means)]

def apart(badge,gap):
    """Move rings that touch apart along the line between them. The true centre keeps a dot and a lead line."""
    for _ in range(80):
        for i,a in enumerate(badge):
            for b in list(badge)[i+1:]:
                dx,dy=badge[b][0]-badge[a][0],badge[b][1]-badge[a][1]
                d=max((dx*dx+dy*dy)**.5,.1)
                if d<gap:
                    push=(gap-d)/2
                    badge[a][0]-=dx/d*push;badge[a][1]-=dy/d*push;badge[b][0]+=dx/d*push;badge[b][1]+=dy/d*push
    return badge

def clear(badge,true,points,R,gap,box):
    """Move a ring that covers a marked well to the nearest spot clear of every marked well and every other ring.

    The slide says every well of the two compared batches is drawn, so no ring may sit on one. The search walks out
    from the lab's true centre, so the lead line back to it stays short."""
    x0,y0,x1,y1=box
    free=lambda c,l:(all((c[0]-px)**2+(c[1]-py)**2>=(R+8)**2 for px,py in points)
                     and all((c[0]-b[0])**2+(c[1]-b[1])**2>=gap**2 for k,b in badge.items() if k!=l)
                     and x0+R<=c[0]<=x1-R and y0+R<=c[1]<=y1-R)
    for l in sorted(badge,key=number):
        if free(badge[l],l):continue
        spots=((true[l][0]+r*math.cos(a*math.pi/18),true[l][1]+r*math.sin(a*math.pi/18)) for r in range(4,240,4) for a in range(36))
        badge[l]=list(next(c for c in spots if free(c,l)))
    return badge

def rings(order,true,badge,shade,R,T):
    """One numbered ring per lab at its average, moved clear of its neighbours; a centre left outside its ring keeps a dot and a lead."""
    out=[]
    for l in order:
        c,ink=(shade[l],INK) if l in shade else (PINK,PINK)
        (x,y),(rx,ry)=true[l],badge[l]
        lead=''
        if (rx-x)**2+(ry-y)**2>R**2:      # the average lies outside its ring: mark it and lead the ring back to it
            lead=f'<path d="M{x:.1f} {y:.1f}L{rx:.1f} {ry:.1f}" stroke="{SOFT}" stroke-width="2"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{c}" stroke="#fff" stroke-width="1.5"/>'
        out.append(f'<g class="pop" style="animation-delay:{1.1+.06*number(l):.2f}s">{lead}<circle cx="{rx:.1f}" cy="{ry:.1f}" r="{R}" fill="#fff" stroke="{c}" stroke-width="5"/>'
                   +label(rx,ry+T*.35,number(l),'middle',700,ink,T)+'</g>')
    return out

def arrow(start,end,floor):
    """A curve from one batch to the other along the map's floor, and the points of a head that follows its last stretch."""
    (ax,ay),(bx,by)=start,end
    bend,tip=((ax+bx)/2-60,floor),(bx-40,by-6)
    path=f'<path class="draw" pathLength="1" style="animation-delay:3.0s" d="M{ax:.0f} {ay:.0f}Q{bend[0]:.0f} {bend[1]:.0f} {tip[0]:.0f} {tip[1]:.0f}" fill="none" stroke="{PINK}" stroke-width="3.5"/>'
    ux,uy=tip[0]-bend[0],tip[1]-bend[1]
    n=(ux*ux+uy*uy)**.5
    ux,uy=ux/n,uy/n
    return path,' '.join(f'{tip[0]+a*ux+b*-uy:.1f},{tip[1]+a*uy+b*ux:.1f}' for a,b in ((16,0),(-4,9),(-4,-9)))

def wells_svg(points,fill,r,rings,room):
    """Dots for wells, leaving out those within `room` of a ring's centre."""
    shown=[(x,y) for x,y in points if all((x-a)**2+(y-b)**2>=room**2 for a,b in rings)]
    return f'<g fill="{fill}">'+''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}"/>' for x,y in shown)+'</g>'

def first_label(words,ax,ay,marked,badge,R,T):
    """The first batch's name beside its own wells, in their colour. It must clear every marked well and every ring."""
    lx,ly=ax-64,ay-40
    box=(lx-4.2*T,ly-T,lx,ly+6)
    assert not any(box[0]-6<px<box[2]+6 and box[1]-6<py<box[3]+6 for px,py in marked), 'the Batch 7 label sits on a marked well'
    assert not any(box[0]-R<rx<box[2]+R and box[1]-R<ry<box[3]+R for rx,ry in badge.values()), 'the Batch 7 label sits on a ring'
    return f'<g class="f" style="animation-delay:2.4s;{HALO}">'+label(lx,ly,words,'end',700,PINK,T)+'</g>'

def colour_key(x,y,green,field,T):
    """One row under the x title, from the plot block's left edge: the two colours, a wider gap, then the two kinds of mark."""
    dot=lambda cx,c:f'<circle cx="{cx}" cy="{y-11}" r="6" fill="{c}"/>'
    return (dot(x+12,PINK)+label(x+28,y,'Lab 2',size=T)+dot(x+157,green)+label(x+173,y,f'{field} other labs',size=T)
            +dot(x+467,SOFT)+label(x+483,y,'DMSO well',size=T)
            +f'<circle cx="{x+688}" cy="{y-11}" r="15" fill="#fff" stroke="{SOFT}" stroke-width="4"/>'+label(x+714,y,'Lab average',size=T))

def ticks(lo,hi,target=5):
    """Round tick values inside a range: the step is 1, 2 or 5 times a power of ten."""
    raw=(hi-lo)/target
    step=min((m*10**math.floor(math.log10(raw)+k) for k in (0,1) for m in (1,2,5)),key=lambda v:abs(v-raw))
    first=math.ceil(lo/step)
    return [n*step for n in range(first,math.floor(hi/step)+1)]

def axes(scale,x0,y0,w,h,share,T):
    """Both axes of the projection: a line, ticks on round values and a title that says what the component is."""
    fx,fy,(a,b),(c,d)=scale
    minus=lambda v:f'{v:g}'.replace('-','−')
    g=[f'<path d="M{x0} {y0}V{y0+h}H{x0+w}" fill="none" stroke="#666e72" stroke-width="2"/>']
    for v in ticks(a,b):
        g+=[f'<path d="M{fx(v):.1f} {y0+h}v9" stroke="#666e72" stroke-width="2"/>',label(round(fx(v),1),y0+h+40,minus(v),'middle',size=T)]
    for v in ticks(c,d,4):
        g+=[f'<path d="M{x0} {fy(v):.1f}h-9" stroke="#666e72" stroke-width="2"/>',label(x0-16,round(fy(v)+T*.35,1),minus(v),'end',size=T)]
    g.append(label(x0+w/2,y0+h+82,f'PC1 ({share[0]:.1%} of variance)','middle',600,INK,T))
    g.append(label(0,0,f'PC2 ({share[1]:.1%} of variance)','middle',600,INK,T).replace('<text ',f'<text transform="translate({x0-96} {y0+h/2}) rotate(-90)" ',1))
    return g

def number(lab):return int(lab.split('_')[1])

def name(batch):return 'Batch '+batch.rsplit('_',1)[1]

def compared(rows,e23):
    """Lab 2's wells in the two batches the count slide compares, by batch."""
    batch=batch_of()
    mine={b:[r for r in rows if r['lab']=='source_2' and batch[r['plate']]==b] for b in (e23['early']['batch'],e23['late']['batch'])}
    assert [len({r['plate'] for r in v}) for v in mine.values()]==e23['count']['n_plates']
    return mine

@lru_cache(maxsize=1)
def reference_map():
    """Talk view of the map. DMSO wells on the first two principal components (results/e2), Lab 2 in pink and the field in green.

    Lab 2 shows the two batches the count slide compares, so the room sees where the batch with the same count sits."""
    e23=load('e23-same-count-different-cells.json')
    e13=load('e13-baseline-density.json')
    between=e13['field_reference_by_labs']['1']['mean']
    moved=e23['map']['batch_7_to_batch_11']
    assert e23['map']['spread']==e13['within_plate_spread'], 'both bars are multiples of one within-plate spread'
    assert moved>between, 'the headline says Batch 11 sits further from Batch 7 than labs sit from each other'
    with (DATA/'e2-embedding.csv').open() as f:rows=list(csv.DictReader(f))
    early,late=mine=list(compared(rows,e23).items())
    pca=load('e2-plate-position-1053600681.json')['pca']
    assert pca['wells']==len(rows), 'the axis titles give the variance shares of the fit these wells were projected by'
    x0,y0,w,h,R,T=128,12,800,404,25,31.9
    X,Y,inside,scale=window(rows,early[1]+late[1],x0,y0,w,h)
    others=sorted({r['lab'] for r in rows}-{'source_2'},key=number)
    shade=dict(zip(others,greens(len(others))))
    true={l:centre([r for r in rows if r['lab']==l],X,Y) for l in [*others,'source_2']}
    marked=[(X(p),Y(p)) for p in early[1]+late[1]]
    badge=clear(apart({l:list(p) for l,p in true.items()},2*R+14),true,marked,R,2*R+14,(x0,y0,x0+w,y0+h))
    def dots(points,fill,r,whole=False):
        """Wells as dots. The field's wells leave room for the rings; the two compared batches are drawn whole."""
        return wells_svg([(X(p),Y(p)) for p in points if inside(p)],fill,r,[] if whole else badge.values(),R+4)
    g=[f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#eceeef"/>']+axes(scale,x0,y0,w,h,pca['variance_explained'],T)
    g+=[f'<g class="f" style="animation-delay:{.15+.09*k:.2f}s">'+dots([r for r in rows if r['lab']==l][::3],shade[l],3.6)+'</g>' for k,l in enumerate(others)]
    # Every well of the two batches is drawn. The arrow between them runs under the labs' rings.
    (ax,ay),(bx,by)=centre(early[1],X,Y),centre(late[1],X,Y)
    path,head=arrow((ax,ay),(bx,by),y0+h-8)
    g.append(path)
    g+=rings([*others,'source_2'],true,badge,shade,R,T)
    g.append('<g class="f" style="animation-delay:2.4s">'+dots(early[1],PINK,4.4,True)+'</g>')
    g.append('<g class="f" style="animation-delay:4.2s">'+dots(late[1],PINK,4.4,True)+f'<polygon points="{head}" fill="{PINK}"/></g>')
    assert all(inside(p) for p in early[1]+late[1]), 'the reader line counts every well of both batches as drawn'
    g.append(first_label(name(early[0]),ax,ay,marked,badge,R,T))
    g.append(f'<g class="f" style="animation-delay:4.2s;{HALO}">'+label(x0+w-24,by-62,name(late[0]),'end',700,PINK,T)+'</g>')
    g.append(colour_key(8,y0+h+134,shade[others[2]],len(others),T))
    g+=ruler(moved,between,e23,load('e2-plate-position-1053600681.json')['n_features'],T)
    wells=[len(v) for _,v in mine]
    alt=(f'DMSO wells from {len(others)+1} labs on two principal components. Each lab forms its own group. Lab 2 {name(early[0])} ({wells[0]} wells) sits beside Lab 2 and Lab 6. '
         f'{name(late[0])} ({wells[1]} wells) sits at the far edge. In all features the two batches are {moved:.1f} within-plate spreads apart. Two labs average {between:.1f}.')
    figure=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1640 608" preserveAspectRatio="xMidYMid meet" role="img" data-map-revision="3" aria-label="{alt}" '
            'style="display:block; width:100%; height:auto;">'+''.join(g)+'</svg>')
    return figure,moved,between,wells

def caption():
    """The stage line under the map: its n and what is drawn."""
    rows=load('e2-plate-position-1053600681.json')
    return f"{rows['pca']['wells']:,} DMSO wells from {rows['n_labs']} labs, 8 per plate. PCA of {rows['n_features']:,} features."

def detail():
    """The reader's line for the map view, with its counts from the data."""
    wells=reference_map()[3]
    features=load('e9-replay.json')['labs']['source_2']['n_features']
    return (f'Eight wells per plate. Batch 7, {wells[0]} wells. Batch 11, {wells[1]}. Other labs, one well in three drawn. '
            f'Closer on the map means more alike. The 2D map is for the eye. Distances at right use all {features:,} features. '
            f'Two labs: the mean distance between two single-lab reference maps (e13).')

def ruler(moved,between,e23,features,T):
    """The measured distances beside the projection, as a bar chart on one axis, and the count of the same two batches under it.

    A 2D map is only for the eye: the bars use every feature. The unit, one within-plate spread, is the third bar."""
    zero,per=1214,23.2
    minus=lambda v:v.replace('-','−')
    g=['<g class="f" style="animation-delay:4.6s">',label(990,40,f'Distance, all {features:,} features',weight=700,colour=INK,size=T)]
    for y,value,name,c,weight in [(84,moved,'Batch 7 to 11',PINK,700),(150,between,'Two labs',GREEN,400),(216,1,'One plate',SOFT,400)]:
        g.append(label(zero-16,y+26,name,'end',weight,c if c==PINK else INK,T))
        g.append(f'<rect x="{zero}" y="{y}" width="{per*value:.1f}" height="34" fill="{c}"/>')
        g.append(label(round(zero+per*value+12,1),y+26,f'{value:.0f}' if value==1 else f'{value:.1f}',weight=weight,colour=c,size=T))
    base=270
    g.append(f'<path d="M{zero} 70V{base}H{zero+per*15:.0f}" fill="none" stroke="#666e72" stroke-width="2"/>')
    for v in (0,5,10,15):
        g+=[f'<path d="M{zero+per*v:.1f} {base}v9" stroke="#666e72" stroke-width="2"/>',label(round(zero+per*v,1),base+40,v,'middle',size=T)]
    mid=zero+per*7.5
    g+=[label(mid,base+82,'Distance','middle',600,INK,T),label(mid,base+118,'(× within-plate spread)','middle',600,INK,T)]
    count=e23['count']
    assert not count['significant_at_0.05'] and count['percent_ci95'][0]<0<count['percent_ci95'][1], 'the line reads as no change in the count'
    g+=[f'<path d="M990 440H1620" stroke="#d1d6d8" stroke-width="2"/>',
        label(990,490,'Cell count, Batch 11 vs 7',weight=700,colour=INK,size=T),
        label(990,532,minus(f"{count['percent']:+.1f}%"),weight=700,colour=PINK,size=T)
        +label(1096,532,minus(f"95% CI {count['percent_ci95'][0]:+.1f}% to {count['percent_ci95'][1]:+.1f}%"),size=T)]
    return g+['</g>']

def timeline():
    e9=load('e9-replay.json')['labs']['source_2']['batches']
    e10=load('e10-certificate-predicts-answer.json')
    corr=e10['inside_labs']['drift_vs_agreement_with_own_baseline']
    series=e10['batches']['source_2']
    events={b['batch']:b for b in e9}
    assert len(series)==len(events)==13 and all(b['drift']==events[b['batch']]['from_baseline'] for b in series)
    assert [b['run'] for b in series if b['outside']]==[11,12,13]
    # One plot, two y axes: drift on the left in pink, drug response similarity on the right in green, on one date axis,
    # so the two lines cross where the drift rises. Each axis takes its line's colour, which names the line without a key row.
    # Both scales are the ones the two panels had (0 to 15 and 0.5 to 1). Gridlines follow the left axis; the right axis has its own ticks.
    x0,x1,top,foot=76,690,20,309
    x=lambda day:round(x0+(day-date(2021,6,1)).days*(x1-x0)/135,1)
    green_text='#0a7457'      # the green that passes AA as text on the card; the line keeps the deck's mark green
    g=[]
    for n in range(4):
        y=round(foot-(foot-top)*n/3,1)
        g.append(f'<path d="M{x0} {y} H{x1}" stroke="#d1d6d8" stroke-width="1.4"/>')
        g.append(label(x0-10,y+7,f'{5*n}','end',colour=PINK))
    for n in range(3):
        y=round(foot-(foot-top)*n/2,1)
        g.append(f'<path d="M{x1} {y} h7" stroke="#666e72" stroke-width="2"/>')
        g.append(label(x1+14,y+7,f'{.5+.25*n:g}',colour=green_text))
    g.append(f'<path d="M{x0} {top} V{foot} H{x1} V{top}" stroke="#666e72" fill="none" stroke-width="2"/>')
    middle=(top+foot)/2
    for tx,title,colour in [(x0-50,'DMSO drift (plate spreads)',PINK),(x1+82,'Cosine similarity',green_text)]:
        g.append(label(0,0,title,'middle',600,colour).replace('<text ',f'<text transform="translate({tx} {middle:g}) rotate(-90)" '))
    for i,(field,lo,hi,colour) in enumerate([('drift',0,15,PINK),('agree_own_baseline',.5,1,GREEN)]):
        Y=lambda z:round(top+(foot-top)*(hi-z)/(hi-lo),1)
        points=[(x(date.fromisoformat(events[b['batch']]['date'])),Y(b[field]),b) for b in series if b[field]!=None]
        assert all(lo<=b[field]<=hi for _,_,b in points)
        d='M'+' L'.join(f'{a} {b}' for a,b,_ in points)
        g.append(f'<path class="draw" pathLength="1" d="{d}" fill="none" stroke="{colour}" stroke-width="3.4" stroke-linejoin="round" style="animation-delay:{i*.45}s"/>')
        for px,py,point in points:
            g.append(f'<g class="pop" style="animation-delay:{i*.45+.0025*(px-x0):.2f}s"><circle cx="{px}" cy="{py}" r="6.5" fill="{colour}"/>')
            # The flag is read from the controls, so the ring sits on the drift point.
            if point['outside'] and not i:
                g.append(f'<circle cx="{px}" cy="{py}" r="12" stroke="{PINK}" stroke-width="2.5" fill="none"/>')
            g.append('</g>')
    for month in range(6,11):
        day=date(2021,month,1)
        g.append(label(x(day),foot+29,day.strftime('%b'),'middle'))
        g.append(f'<path d="M{x(day)} {foot} v7" stroke="#666e72" stroke-width="2"/>')
    # The months carry no year, so the axis title names it. The key follows on the plot's left edge.
    g.append(label((x0+x1)/2,foot+57,'Batch date (2021)','middle',600,INK))
    ky=foot+80
    g.append(f'<circle cx="{x0+6.5}" cy="{ky}" r="6.5" fill="{PINK}"/><circle cx="{x0+24.5}" cy="{ky}" r="6.5" fill="{GREEN}"/>'+label(x0+43,ky+7,'Lab 2 batch'))
    g.append(f'<circle cx="{x0+196}" cy="{ky}" r="6.5" fill="{PINK}"/><circle cx="{x0+196}" cy="{ky}" r="12" stroke="{PINK}" stroke-width="2.5" fill="none"/>'+label(x0+220,ky+7,'Flagged by controls'))
    g.append('<g class="f" style="animation-delay:1.9s">')
    g.append(label(826,82,f'Across {corr["n_labs"]} labs',weight=700,colour=INK))
    g.append(label(826,173,f'−{abs(corr["spearman"]):.2f}',weight=700,colour=GREEN,size=72))
    g.append(label(826,218,'Spearman correlation',weight=700,colour=INK))
    g.append(label(826,251,'between control drift and'))
    g.append(label(826,279,'drug response similarity'))
    g.append(label(826,330,f'{corr["n_batches"]} follow-up batches'))
    g.append('</g>')
    return ''.join(g)

def transform(t: str,k: int)->str:
    if 'data-map-revision="2"' in t: return t
    assert '<template id="t4">' in t
    figure,moved,between,_=reference_map()
    heads=[('Control cells vary inside a lab and between labs',f'Two batches, same cell count: {moved:.1f} plate spreads apart'),
           ('As control cells drift from baseline,','drug responses become less reproducible')]
    for i,(a,b) in enumerate(heads):
        t,n=re.subn(f'(<h2 class="s s{i}"[^>]+>).*?</h2>',lambda m:m[1].replace('width:900px','width:1168px')+a+'<br><span style="color:#3fe0a0;">'+b+'</span></h2>',t,count=1)
        assert n==1
    # The talk draws its own map: a wider window that holds Batch 11, the two batches marked, and no image data.
    start=t.index('<svg',t.index('<div class="s s0" style="position:absolute; inset:0; display:flex; align-items:center;">'))
    end=t.index('</svg>',start)+6
    assert 'dl-fly' in t[start:end]
    t=t[:start]+figure+t[end:]
    start=t.index('aria-label="Left: lab 2')
    end=t.index('</svg>',start)
    t=t[:start]+('data-map-revision="2" aria-label="Lab 2, June to October 2021. Its three flagged batches had the lowest agreement with its first drug responses. Across labs, greater control drift correlated with lower drug response similarity." style="display:block; width:100%; height:100%;">')+timeline()+t[end:]
    t=re.sub('(<span [^>]*>fig 4</span>).*?</span></div>',lambda m:m[1]+
             ' Lab 2, June–October 2021. Drift measures DMSO distance from baseline in within-plate spreads. Rings flag batches with most plates closer to another lab. Drug responses are compared with the first batch, so the green series starts at batch 2. Spearman correlation after centering within lab, permutation p = 0.0005. JUMP [7], results/e9 and e10, archive A6</span></div>',t)
    return t
