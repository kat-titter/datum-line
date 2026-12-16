"""Question-led comparison and source index for the deck."""
import re
from collections import Counter
from html import escape, unescape

SANS = "font-family:'Archivo','Helvetica Neue',Helvetica,sans-serif;"
MONO = "font-family:'IBM Plex Mono',Menlo,monospace;"
INK = '#14171a'
SOFT = '#454c50'
GREEN = '#0c7559'


def anchor(href, label, style):
    return (f'<a href="{escape(href)}" target="_blank" rel="noopener" style="{style}">'
            f'{escape(label)}</a>')


def title(text):
    return (f'<h2 style="position:absolute;left:56px;top:86px;margin:0;{SANS}font-size:44px;'
            f'font-weight:600;letter-spacing:-0.028em;line-height:1.05;color:{INK};">{text}</h2>')


def comparison(t):
    url=re.search(r'href="([^"]*docs/landscape.html)"',t)[1]
    items=[
        ('STR profiling','Does the DNA match the cell line?'),
        ('Mycoplasma test','Is the culture contaminated with mycoplasma?'),
        ('Certificate of analysis','What did the supplier verify for this lot?'),
        ('Z′-factor','Did the positive and negative controls separate?'),
        ('CellProfiler, Harmony, pycytominer','How do we measure and normalize cell features?'),
        ('JUMP, Recursion','How do other cells respond to a perturbation?'),
        ('Datum Line','Can we combine these batches across labs?'),
    ]
    body=title(f'Datum Line proposes <span style="color:{GREEN};">a cross-lab check for drift</span>')
    body+=('<table style="position:absolute;top:165px;left:56px;width:1168px;table-layout:fixed;'
           f'border-spacing:0;text-align:left;{SANS}font-size:24px;color:{INK};">'
           '<colgroup><col style="width:485px"><col></colgroup><thead><tr>')
    for label in ['Method or resource','Question it addresses']:
        body+=f'<th style="padding:0 16px;height:46px;border-bottom:2px solid {INK};font-size:22px;font-weight:500;color:{SOFT};">{label}</th>'
    body+='</tr></thead><tbody>'
    for i,(what,q) in enumerate(items):
        last=i==len(items)-1
        color=GREEN if last else INK
        side='background:#e3f1eb;' if last else 'border-bottom:1px solid #d3d8da;'
        style=f'padding:0 16px;height:59px;{side}'
        w=anchor(url,what,f'color:{GREEN};text-decoration:underline;text-underline-offset:4px;') if last else what
        if last:w+=f'<span style="font-weight:400; color:{SOFT};">&nbsp; (proposed)</span>'
        body+=(f'<tr><th scope="row" style="{style}font-weight:600;color:{color};">{w}</th>'
               f'<td style="{style}font-weight:{600 if last else 400};color:{GREEN if last else SOFT};">{q}</td></tr>')
    return body+'</tbody></table>'


# The label and the code each retain a separate link to the original destination.
TOPICS=[
    'Batch correction','Drug responses across labs','Drug ranking','Local quality checks',
    'Monitoring and false alarms','Failed controls','Cell line identity','Brightfield imaging',
    'Data ownership','Biosecurity and access','Reproducibility','Choosing training data',
    'How the check works','Budget and market',
]


def appendix(t):
    links=[(unescape(url),unescape(re.sub('<[^>]*>','',name)).strip()) for url,name in re.findall(
        r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>',t,re.S)]
    body=title('Evidence and supporting documents')
    body+='<div style="position:absolute;right:56px;top:99px;display:flex;gap:32px;">'
    for (url,_),label in zip(links[:2],['All 25 boards','All documents']):
        body+=anchor(url,label,SANS+f'font-size:22px;font-weight:500;color:{GREEN};text-underline-offset:4px;')
    body+='</div>'
    groups=[]
    at=2
    for count in (2,4,1,2,2,2,1,2,2,1,3,1,3,3):
        groups.append(links[at:at+count+1])
        at+=count+1
    assert at==len(links), (at,len(links))
    for i,(section,rows) in enumerate([('Methods and evidence',[0,1,2,3,4,5,6]),('Applications and governance',[7,8,9,10,11,12,13])]):
        body+=(f'<section style="position:absolute;top:178px;left:{56+610*i}px;width:558px;{SANS}color:{INK};">'
               f'<h3 style="font-size:24px;font-weight:600;line-height:40px;margin:0;border-bottom:2px solid {INK};">{section}</h3>')
        for n in rows:
            refs=groups[n]
            body+=('<div style="height:57px;display:flex;align-items:center;justify-content:space-between;'
                   'border-bottom:1px solid #d3d8da;">')
            body+=anchor(refs[0][0],TOPICS[n],f'font-weight:500;font-size:22px;letter-spacing:-.015em;text-decoration:none;color:{INK};')
            body+=f'<span style="display:flex;gap:13px;align-items:center;{MONO}font-size:22px;">'
            for url,name in refs[1:]:
                body+=anchor(url,name,f'color:{GREEN};text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px;')
            body+='</span></div>'
        body+='</section>'
    return body


def transform(t:str,k:int)->str:
    if k not in (7,10) or 'data-comparison-rev=' in t:return t
    prefix=t[:t.index('</style>')+len('</style>')]
    body=comparison(t) if k==7 else appendix(t)
    output=(prefix+f'<div data-comparison-rev="1" style="position:relative;width:1280px;height:720px;'
            f'box-sizing:border-box;background:#f6f7f7;overflow:hidden;{SANS}">{body}</div></template>')
    hrefs=lambda s:Counter(re.findall(r'href="([^"]+)"',s))
    assert hrefs(output)==hrefs(t)
    return output
