"""Show only the selected two batches. The full series is in the white paper."""
from . import decision as d

def add(t):
    g,x=d.axis(1,'DMSO wells flagged',True)
    for b,y in zip((d.early,d.late),d.ROWS):
        r=b.metric
        median,lo,hi=[float(r[key]) for key in ('median','p10','p90')]
        g.append(d.bar(x,y,median,lo,hi))
        g.append(d.text(d.LEFT+8,y-31,f'{median:.1%} flagged' if b==d.early else f'{median:.0%} flagged',21,d.PINK,600))
        if b==d.late:
            g.extend([f'<path d="M{d.LEFT+145} {y-49}l15 10-15 10Z" fill="{d.PINK}"/>',
                      d.text(d.LEFT+170,y-31,'Review before pooling',21,d.INK,600)])
        g.append(d.text(d.LEFT+8,y+46,f"{int(r['test_wells'])} wells tested per split",22,d.GRAY))
    caption='Median share of unusual DMSO wells in Lab 2. Batch 7, 8.3% of 72 scored wells. Batch 11, 60% of 20. Whiskers show the 10th to 90th percentiles over 100 splits. Review is proposed for Batch 11.'
    heading=d.title(f"The control check flags {float(d.late.metric['median']):.0%} of Batch 11 wells", 'Cell count alone misses this change in the controls')
    i=t.index('<h2 class="s s1"')
    return t[:i]+'<div class="s s2">'+heading+d.card(g,caption)+'</div>'+t[i:]
