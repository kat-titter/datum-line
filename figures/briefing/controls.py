"""Views 06a and 06c from E13, E20 and E22. View 06b belongs to the parent build."""
import csv, json, re
from pathlib import Path
from html import escape

R = Path(__file__).resolve().parents[2]/'results'
INK, SOFT, PINK, GREEN, DARK, GRID='#14171a','#454c50','#be1e74','#0f8f6c','#0c7559','#d3d8da'
# The method as run (analysis/e12_field_normalization.py: K, SHRINK, batch_move), named in the figure legend and spelled out in the D note.
E12=json.loads((R/'e12-field-normalization.json').read_text())
assert (E12['k'],E12['shrink'])==(200,0.2)
caption="601 of 38,063 held-out DMSO wells. Method: covariance alignment on controls (CORAL-style)"
NAMED=json.loads((R/'e20-alignment-by-labs.json').read_text())['named']['balanced_accuracy']
CENTRED=NAMED["plate's DMSO mean removed"]['balanced_accuracy']
assert NAMED["field's frame"]['balanced_accuracy']<CENTRED<NAMED['as measured']['balanced_accuracy']
# Centre on the plate, covariance from the batch, reference from every lab (e20 and e22 call e12.frame with no lab left out).
method=(f"Per well, x′ = C_all^½ C_batch^−½ (x − m_plate): m_plate is the mean of the plate’s DMSO wells, C_batch the covariance of the batch’s, shrunk {E12['shrink']} toward C_all, that of all 11 labs’, in {E12['k']} principal components "
        f'of features z-scored on all labs’ DMSO wells. Half the DMSO wells set the alignment; the other half are shown and classified. Removing the plate mean alone brings lab identification to {CENTRED:.1%}. Whole plates were held out for the linear classifier. Both panels share two components; their variance shares are not stored. Squared features raise aligned accuracy to 44.3%.')
def label(x,y,t,anchor='middle',weight=400,fill=SOFT,px=22):
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{px}" fill="{fill}" font-weight="{weight}">{escape(str(t))}</text>'
def line(x,y,X,Y,c=GRID,w=1.5,dash=''):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x:g}" y1="{y:g}" x2="{X:g}" y2="{Y:g}" stroke="{c}" stroke-width="{w}"{d}/>'
def svg(parts,desc):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1132 406" role="img" aria-label="{escape(desc)}" style="display:block;width:100%;height:100%;font-family:Archivo,Helvetica,sans-serif">{"".join(parts)}</svg>'
def gloss(y,term,words):
    """One row of the two-row glossary above the figure: the term, then its plain-word meaning."""
    return label(0,y,term,'start',700,INK)+label(190,y,words,'start')

def clouds(E):
    """Talk view 06. Two terms defined, the same DMSO wells before and after alignment, and how often a classifier names the lab.

    Both panels share one scale and the first two components of the frame (results/e22-points.csv); no variance share is stored
    for them, so the axis titles carry none."""
    with (R/'e22-points.csv').open() as f:
        wells=sorted((r for r in csv.DictReader(f) if r['drug']=='DMSO'),key=lambda r:r['lab']=='source_2')
    h=E['named']
    B=h['balanced_accuracy']
    n=h['n_labs']
    assert len({v['lab'] for v in wells})==n
    g=[gloss(24,'Vehicle control','the liquid that carries the compound, with no bioactive molecule in it. DMSO here'),
       gloss(56,'Alignment','match each batch’s DMSO wells to a shared reference, then move its drug wells the same way'),
       line(0,76,1132,76)]
    top,bottom,wide,s=112,302,253,1.32
    mid=(top+bottom)/2
    AXIS='#666e72'
    for i,(mode,head) in enumerate([('measured','As measured'),('field','Aligned on DMSO')]):
        x=78+294*i
        cx=x+wide/2
        def X(a):return cx+s*a
        def Y(a):return mid-s*a
        g.append(label(cx,100,head,weight=700,fill=INK))
        g.append(f'<rect x="{x}" y="{top}" width="{wide}" height="{bottom-top}" fill="#eceeef"/>')
        g.extend([line(x,mid,x+wide,mid),line(cx,top,cx,bottom)])
        g.append(f'<path d="M{x} {top}V{bottom}H{x+wide}" fill="none" stroke="{AXIS}" stroke-width="2"/>')
        for k in (-80,0,80):
            g.append(line(X(k),bottom,X(k),bottom+7,AXIS,2)+label(X(k),bottom+30,str(k).replace('-','−')))
        for k in (-50,0,50):
            g.append(line(x,Y(k),x-7,Y(k),AXIS,2))
            if not i:g.append(label(x-12,Y(k)+7,str(k).replace('-','−'),'end'))
        if not i:g.append(label(0,0,'PC2',weight=600,fill=INK).replace('<text ', f'<text transform="translate(19 {mid}) rotate(-90)" '))
        g.append(label(cx,bottom+58,'PC1',weight=600,fill=INK))
        for r in wells:
            px,py=X(float(r[mode+'_pc1'])),Y(float(r[mode+'_pc2']))
            assert x<px<x+wide and top<py<bottom
            c=PINK if r['lab']=='source_2' else GREEN
            g.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{c}" opacity=".67"/>')
    g.append(f'<path d="M339 {mid}h17" stroke="{INK}" stroke-width="2.4"/><path d="M365 {mid}l-11 -7v14Z" fill="{INK}"/>')
    # The key, under the x title at the plot block's left edge: the two colours, then what one dot is.
    for x,c,t in [(8,PINK,'Lab 2'),(104,GREEN,f'{n-1} other labs'),(300,SOFT,'DMSO well')]:
        g.append(f'<circle cx="{x}" cy="385" r="6" fill="{c}"/>'+label(x+14,392,t,'start'))
    # How often a classifier names the lab from a control well: three bars on one axis, chance drawn across them.
    x0,per=848,2.0
    g.append(label(690,100,'Lab named from a DMSO well',weight=700,fill=INK,anchor='start'))
    rows=[('As measured','as measured'),('Own controls','own controls'),('Aligned',"field's frame")]
    for i,(t,key) in enumerate(rows):
        y=124+i*54
        a=B[key]['balanced_accuracy']
        last=i==len(rows)-1
        col=DARK if last else INK
        g.append(label(x0-12,y+22,t,'end',600 if last else 400,col))
        g.append(f'<rect x="{x0}" y="{y}" width="{per*100*a:.1f}" height="30" fill="{GREEN if last else "#818c90"}"/>')
        g.append(label(x0+per*100*a+8,y+22,f'{a:.1%}','start',700,col))
    base=276
    chance=x0+per*100*h['chance']
    g.append(f'<path d="M{x0} {top}V{base}H{x0+per*100}" fill="none" stroke="{AXIS}" stroke-width="2"/>')
    for k in (0,50,100):
        g.append(line(x0+per*k,base,x0+per*k,base+7,AXIS,2)+label(x0+per*k,base+30,k))
    g.append(label(x0+per*50,base+58,'Balanced accuracy (%)',weight=600,fill=INK))
    g.append(line(chance,top,chance,base,INK,2,'5 3'))
    g.append(line(692,385,722,385,INK,2,'5 3')+label(732,392,f'Chance, {h["chance"]:.1%}','start'))
    assert B["field's frame"]['balanced_accuracy']<B['own controls']['balanced_accuracy']<B['as measured']['balanced_accuracy']
    aligned=B["field's frame"]["balanced_accuracy"]
    desc=(f'Vehicle control: the liquid that carries the compound, with no bioactive molecule in it; DMSO here. {len(wells)} DMSO wells from {n} labs on two principal components, '
          f'as measured and after alignment on DMSO wells. A classifier names the lab from a DMSO well {B["as measured"]["balanced_accuracy"]:.1%} of the time as measured, '
          f'{B["own controls"]["balanced_accuracy"]:.1%} with each batch scaled to its own controls and {aligned:.1%} after alignment. Chance is {h["chance"]:.1%}.')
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
    rewrite(0,'Solution: align every batch on its vehicle control',f'Lab identification fell from {old:.1%} to {new:.1%} (chance {e["named"]["chance"]:.1%})',chart,
            f'Same {n} wells on two principal components. Lab 2 oversampled for display (e22). Logistic regression on 38,063 held-out wells from 11 labs, five folds by plate. Both methods share a PCA basis. '
            'Method (e12): covariance alignment on controls, CORAL-style. Features are z-scored on all labs’ DMSO wells and projected on their first 200 principal components; each well is centred on its plate’s DMSO mean, then the batch’s DMSO covariance, shrunk 0.2 toward that of all labs, is moved onto it, and the same move is applied to its drug wells. Squared features raise aligned accuracy to 44.3% (e20). JUMP [7].')
    rewrite(2,f'From one lab to five, maps differ {fall:.0%} less','Drug response agreement then levels off',curves(ref,e['curve']),
            'Left, distance between disjoint lab sets falls from 6.22 to 2.80 over 400 draws per size (e13). Right, similarity to other labs’ drug responses rises from 0.756 to 0.782, up in 118 of 125 batches (e20). Shading spans draws of labs. One draw at ten. JUMP [7].')
    return t
