"""Jump to any supporting view or its underlying evidence without advancing the talk."""


def index(t,link,web,analysis,last_talk):
    slides=[
        'Lab 2 images from Batches 7 and 11','Why review Batch 11?','From a plate to a DMSO image',
        'Can a classifier identify the lab?', 'Drift and drug reproducibility',
        'How many labs make a reference?','Calibrating alerts at equal plate counts',
        'Similar cell count, different cells','The control check on Batch 11','DMSO controls in 11 labs',
    ]
    refs=[
        ('All 25 evidence boards',web+'archive.html#A0'),
        ('Public JUMP data','https://github.com/jump-cellpainting/datasets'),
        ('Control drift analysis',analysis),('Methods and white paper',web+'docs/whitepaper.html'),
        ('Product and pilot',web+'docs/product-vision.html'),('Comparison with existing tools',web+'docs/landscape.html'),
        ('Patent summaries',web+'docs/patents.html'),('Funding options',web+'docs/funders.html'),
        ('Budget and assumptions',web+'archive.html#A21'),
    ]
    cols=[]
    for title,items in [('Supporting figures',[(v,f'#A{i}') for i,v in enumerate(slides,1)]),('Data and documents',refs)]:
        rows=[]
        for name,url in items:
            if url.startswith('#'):
                rows.append(f'<a class="item" href="{url}"><strong>{url[1:]}</strong>{name}</a>')
            else:
                rows.append('<div class="item">'+link((name,url))+'</div>')
        cols.append(f'<div><h3>{title}</h3>{"".join(rows)}</div>')
    return t[:t.index('</style>')+8]+'''<style>
    .contents{box-sizing:border-box;background:#f6f7f7;color:#14171a;height:720px;padding:86px 56px;font:400 22px/1.15 Archivo,Helvetica,sans-serif}
    .contents h2{margin:0;font-size:44px;font-weight:600;letter-spacing:-.028em}
    .contents nav{position:absolute;right:56px;top:100px;display:flex;gap:36px}
    .contents a{color:#0c7559;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px}
    .contents .cols{display:grid;grid-template-columns:1fr 1fr;gap:64px;margin-top:35px}
    .contents h3{margin:0;line-height:44px;border-bottom:2px solid #14171a;font-size:24px;font-weight:600}
    .contents .item{display:flex;align-items:center;height:44px;border-bottom:1px solid #d3d8da;color:#14171a;text-decoration:none}
    .contents a.item:hover,.contents a.item:focus-visible{color:#0c7559;text-decoration:underline}
    .contents strong{display:inline-block;width:54px;font:500 20px 'IBM Plex Mono',monospace;color:#0c7559}
    </style><div class="contents"><h2>Figures and supporting documents</h2><nav><a href="#''' + last_talk + '''">Back to talk</a>''' + link(('All documents',web+'docs/')) + '</nav><div class="cols">'+''.join(cols)+'</div></div></template>'
