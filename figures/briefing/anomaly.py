from pathlib import Path
import csv,re,html
def make():
    with (Path(__file__).resolve().parents[2]/'analysis/control-drift/by_batch.csv').open()as f:
        L={int(x['run']):x for x in csv.DictReader(f)if x['lab']=='2'}
    assert len(L)==12
    ink='#14171a'; gray='#454c50'; pink='#b71c6c'; green='#0c7559'
    S=['<svg width="1132" height="406" viewBox="0 0 1132 406" style="font:22px Archivo,sans-serif;font-variant-numeric:tabular-nums" role="img" aria-label="Lab 2 in the public JUMP dataset. Runs 6 and 11 had nearly the same cell count but different rates of unusual control wells. Whiskers show variation over 100 repeated splits.">']
    def txt(x,y,s,c=gray,wt=400,anc='start',size=22):
        S.append(f'<text x="{x}" y="{y}" fill="{c}" font-weight="{wt}" text-anchor="{anc}" font-size="{size}">{html.escape(str(s))}</text>')
    def line(x,y,u,v,c='#d5dbdc',w=1.5):
        S.append(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" stroke="{c}" stroke-width="{w}"/>')
    txt(16,36,'DMSO wells flagged as unusual in lab 2',ink,700)
    Y=lambda a:285-float(a)*263
    for i in range(5):
        y=Y(i/5)
        line(67,y,652,y,gray if i==0 else '#d6dcdc')
        txt(54,y+7,str(20*i)+'%',gray,400,'end')
    def whisk(x,y,r):
        line(x,y,x,r,ink,2);line(x-6,y,x+6,y,ink,2);line(x-6,r,x+6,r,ink,2)
    for n,r in L.items():
        special=n in [6,11];x=93+(n-2)*48.5;y=Y(r['median'])
        S.append(f'<rect x="{x-15}" y="{y}" width="30" height="{285-y}" fill="{pink if special else "#99afb0"}"/>')
        whisk(x,Y(r['p90']),Y(r['p10']))
        txt(x,313,n,pink if special else gray,700 if special else 400,'middle')
    txt(355,346,'Run number',ink,500,'middle')
    S.append('<rect x="86" y="371" width="19" height="18" fill="#99afb0"/>')
    txt(116,388,'Median flag rate')
    whisk(313,366,391)
    txt(335,388,'10th–90th percentile across splits')
    line(681,18,681,393)
    for x,info in [(990,'Run 6'),(1100,'Run 11')]:txt(x,48,info,pink,700,'end',24)
    txt(704,48,'Lab 2',ink,700,'start',24)
    for i,(label,field,form) in enumerate([('Cells per well','count','.1f'),('Plates','test_plates','.0f'),('Test DMSO wells','test_wells','.0f'),('Flagged','median','.1%'),('Drug agreement','agreement','.3f')]):
        y=107+49*i
        line(705,y-33,1100,y-33)
        txt(704,y,label,ink,700 if i==3 else 400)
        for x,j in [(990,6),(1100,11)]:
            txt(x,y,format(float(L[j][field]),form),pink if i==3 else ink,700 if i==3 else 400,'end',24 if i==3 else 22)
    txt(704,351,'Drug agreement is cosine similarity')
    txt(704,379,'to the first run (higher = closer)')
    return ''.join(S)+'</svg>'
def add(t):
    h=re.search('<h2 class="s s1"[^>]+>',t)[0].replace('s s1','s s2')
    card=re.search('<div class="s s1 fig"[^>]+>',t)[0].replace('s s1','s s2')
    i=t.index('<h2 class="s s1"')
    return t[:i]+h+'At nearly identical cell counts,<br><span style="color:#3fe0a0;">the model flagged 8% vs 60% of DMSO wells</span></h2>'+card+make()+'</div>'+t[i:]
