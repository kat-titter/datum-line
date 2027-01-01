"""Views 06a and 06c from E13, E20 and E22. View 06b belongs to the parent build."""
import csv, json, re
from pathlib import Path
from html import escape

R = Path(__file__).resolve().parents[2]/'results'
INK, SOFT, PINK, GREEN, DARK, GRID='#14171a','#454c50','#be1e74','#0f8f6c','#0c7559','#d3d8da'
def label(x,y,t,anchor='middle',weight=400,fill=SOFT,px=22):
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{px}" fill="{fill}" font-weight="{weight}">{escape(str(t))}</text>'
def line(x,y,X,Y,c=GRID,w=1.5,dash=''):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x:g}" y1="{y:g}" x2="{X:g}" y2="{Y:g}" stroke="{c}" stroke-width="{w}"{d}/>'
def svg(parts,desc):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1132 406" role="img" aria-label="{escape(desc)}" style="display:block;width:100%;height:100%;font-family:Archivo,Helvetica,sans-serif">{"".join(parts)}</svg>'
def clouds(E):
    with (R/'e22-points.csv').open() as f:
        wells=sorted((r for r in csv.DictReader(f) if r['drug']=='DMSO'),key=lambda r:r['lab']=='source_2')
    h=E['named']
    B=h['balanced_accuracy']
    n=h['n_labs']
    assert len({v['lab'] for v in wells})==n
    g=[]
    for i,(mode,head) in enumerate([('measured','Before alignment'),('field','After alignment')]):
        x=75+331*i
        g.append(label(x+156,46,head,weight=700,fill=INK,px=24))
        def X(a):return x+156+1.64*a
        def Y(a):return 207-1.64*a
        g.append(f'<rect x="{x}" y="79" width="312" height="236" rx="4" fill="#eceeef"/>')
        g.extend([line(x,207,x+312,207),line(x+156,79,x+156,315)])
        for k in (-80,0,80):g.append(label(X(k),343,str(k).replace('-','−')))
        if not i:
            for k in (-50,0,50):g.append(label(x-8,Y(k)+7,str(k).replace('-','−'),'end'))
            g.append(label(0,0,'PC2',weight=600).replace('<text ', '<text transform="translate(19 202) rotate(-90)" '))
        g.append(label(x+156,373,'PC1',weight=600))
        for r in wells:
            cx,cy=X(float(r[mode+'_pc1'])),Y(float(r[mode+'_pc2']))
            assert x<cx<x+312 and 79<cy<315
            c=PINK if r['lab']=='source_2' else GREEN
            g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.2" fill="{c}" opacity=".67"/>')
    for x,c,s in [(198,PINK,'Lab 2'),(315,GREEN,'Other labs')]:
        g.append(f'<circle cx="{x}" cy="392" r="6" fill="{c}"/>'+label(x+15,399,s,'start'))
    g.append(label(464,399,'1 dot = 1 DMSO well','start'))
    g.extend([line(740,24,740,381),label(940,46,'Lab identification',weight=700,fill=INK,px=24),label(940,76,'Balanced accuracy')])
    for i,(t,key) in enumerate([('As measured','as measured'),('Local DMSO','own controls'),('Aligned DMSO',"field's frame")]):
        y=123+i*88
        a=B[key]['balanced_accuracy']
        col=DARK if i==2 else INK
        g.append(label(776,y,t,'start',500,col)+label(1105,y,f'{a:.1%}','end',700,col))
        g.append(f'<rect x="776" y="{y+12}" width="329" height="20" rx="3" fill="#e3e7e8"/><rect x="776" y="{y+12}" width="{329*a:.2f}" height="20" rx="3" fill="{GREEN if i==2 else "#818c90"}"/>')
        xx=776+329*h['chance']
        g.append(line(xx,y+6,xx,y+38,INK,2,'5 3'))
    g.append(line(847,369,875,369,INK,2,'5 3')+label(885,376,f'Chance {h["chance"]:.1%}','start'))
    desc=f'{len(wells)} DMSO wells from {n} labs, before and after alignment. Lab identification from control wells by logistic regression.'
    return svg(g,desc),len(wells)

def curves(ref,curve):
    # Each panel's unit is its rotated y title, so the title above says only what is plotted and the unit is written once.
    # The plots take the subtitle's row, and the right panel moves right to hold its own y title.
    top,bottom=52,292
    g=[line(552,26,552,bottom+64)]
    for i,(values,name,unit) in enumerate([(ref,'Distance between reference maps','Distance (plate spreads)'),
                                           ({k:v["field\'s frame"]['agree'] for k,v in curve['by_reference_labs'].items()},'Agreement on the same drugs','Cosine similarity')]):
        a=80+i*580
        end=a+446
        steps=sorted(map(int,values))
        X=lambda k:a+18+(k-1)*410/(steps[-1]-1)
        Y=lambda v:bottom-((v-.74)/.05 if i else v/10)*(bottom-top)
        g.append(label(a+223,32,name,weight=700,fill=INK,px=24))
        ticks=[.74,.75,.76,.77,.78,.79] if i else [0,2,4,6,8,10]
        for tick in ticks:
            g.append(line(a,Y(tick),end,Y(tick)))
            g.append(label(a-10,Y(tick)+7,f'{tick:.2f}' if i else str(tick),'end'))
        g.append(f'<path d="M{a} {top}V{bottom}H{end}" fill="none" stroke="#666e72" stroke-width="2"/>')
        g.append(label(0,0,unit,weight=600,fill=INK).replace('<text ',f'<text transform="translate({a-(66 if i else 46)} {(top+bottom)/2:g}) rotate(-90)" '))
        def path(m,seq):
            return ' '.join(f'{X(k):.1f},{Y(values[str(k)][m]):.1f}' for k in seq)
        g.append(f'<polygon points="{path("p10",steps)} {path("p90",reversed(steps))}" fill="{GREEN}" opacity=".17"/>')
        g.append(f'<polyline points="{path("mean",steps)}" stroke="{GREEN}" stroke-width="3.5" fill="none"/>')
        for k in steps:
            g.append(label(X(k),bottom+27,k))
            g.append(line(X(k),bottom,X(k),bottom+7,'#666e72',2))
            g.append(f'<circle cx="{X(k):g}" cy="{Y(values[str(k)]["mean"]):.1f}" r="5.5" fill="{DARK}"/>')
        g.append(label(a+223,bottom+57,'Labs in the reference',weight=600,fill=INK))
    # One key for both panels, on the figure's left edge under the x title.
    ky=bottom+88
    g.extend([line(80,ky,120,ky,GREEN,3.5),f'<circle cx="100" cy="{ky}" r="5.5" fill="#0c7559"/>',label(132,ky+7,'Mean','start'),
              f'<rect x="222" y="{ky-9}" width="38" height="18" fill="#0f8f6c" opacity=".17"/>',label(272,ky+7,'10th–90th percentile','start')])
    return svg(g,'Distance between two independently drawn reference maps decreases. Drug profile agreement rises over the first few reference labs, then levels off.')

def transform(t:str,k:int)->str:
    e=json.loads((R/'e20-alignment-by-labs.json').read_text())
    ref=json.loads((R/'e13-baseline-density.json').read_text())['field_reference_by_labs']
    chart,n=clouds(e)
    score=e['named']['balanced_accuracy']
    old=score['as measured']['balanced_accuracy']
    new=score["field's frame"]['balanced_accuracy']
    fall=1-ref['5']['mean']/ref['1']['mean']
    def rewrite(no,title,sub,graphic,caption):
        nonlocal t
        h=f'<h2 class="s s{no}"'
        a=t.index('>',t.index(h))+1
        b=t.index('</h2>',a)
        t=t[:a]+title+'<br><span style="color:#3fe0a0;">'+sub+'</span>'+t[b:]
        begin=t.index(f'<div class="s s{no}">')
        stop=t.index(f'<div class="s s{no} cap pdfv"',begin)
        card=t[begin:t.index('>',t.index('<div class="r fig"',begin))+1]
        card=re.sub('padding:10px 18px 12px; display:flex; flex-direction:column;', 'padding:10px 18px; display:flex; align-items:center;',card)
        t=t[:begin]+card+graphic+'</div></div>\n  '+t[stop:]
        start=t.index('>',t.index('font-weight:500;">fig 5',begin))+1
        m=t.index('</span>',start)+len('</span>')
        end=t.index('</span></div>',m)
        t=t[:m]+' '+caption+t[end:]
    rewrite(0,'Aligned on DMSO controls, the labs fall together',f'Lab identification fell from {old:.1%} to {new:.1%} (chance {e["named"]["chance"]:.1%})',chart,
            f'Same {n} wells on two principal components. Lab 2 oversampled for display (e22). Logistic regression on 38,063 held-out wells from 11 labs, five folds by plate. Both methods share a PCA basis. Squared features raise aligned accuracy to 44.3% (e20). JUMP [7].')
    rewrite(2,f'From one lab to five, maps differ {fall:.0%} less','Drug response agreement then levels off',curves(ref,e['curve']),
            'Left, distance between disjoint lab sets falls from 6.22 to 2.80 over 400 draws per size (e13). Right, similarity to other labs’ drug responses rises from 0.756 to 0.782, up in 118 of 125 batches (e20). Shading spans draws of labs. One draw at ten. JUMP [7].')
    return t
