"""Show only the selected two batches. The full series is in the white paper."""
from . import decision as d

def add(t):
    g,x=d.axis(1,'DMSO wells flagged',True)
    for b,y,c in zip((d.early,d.late),d.ROWS,('#53b99b','#e55d9f')):
        r=b.metric
        median,lo,hi=[float(r[key]) for key in ('median','p10','p90')]
        g.append(d.bar(x,y,median,lo,hi,c))
        xpos=x(hi)+23
        g.append(d.text(xpos,y+11,f'{median:.1%}' if b==d.early else f'{median:.0%}',34,d.GREEN if b==d.early else d.PINK,600))
        if b==d.late:
            g.extend([f'<path d="M{xpos+102} {y-15}l23 15-23 15Z" fill="{d.PINK}"/>',
                      d.text(xpos+145,y+10,'Review before pooling',29,d.INK,600)])
    caption='Median share of unusual DMSO wells in Lab 2. Batch 7, 8.3% of 72 scored wells. Batch 11, 60% of 20. Whiskers show the 10th to 90th percentiles over 100 splits. Review is proposed for Batch 11.'
    heading=d.title('The counts were similar','More solvent-only wells fell outside the lab’s baseline')
    i=t.index('<h2 class="s s1"')
    return t[:i]+'<div class="s s2">'+heading+d.card(g,caption)+'</div>'+t[i:]
