"""Cross-links between the research, proposal and supporting documents."""
import re
from . import science, product, landscape, roadmap


def brand(s):
    s=re.sub(r"<p>Nothing on a slide.*?</p>", "<p>Use 44 px headlines, 22 px figure labels and 17 px sources on a 1280 × 720 slide. Use green to highlight the key phrase in a title.</p>", s)
    s=s.replace('<span class="acc">Control</span> is an illusion.', 'Can we <span class="grn">pool this batch?</span>')
    s=s.replace('<span class="acc">Yours,</span> and <span class="grn">the field.</span>','Confidence <span class="grn">with Controls</span>')
    s=re.sub(r'<p><strong>The line, in these words.*?</p>',
        '<p><strong>Confidence with Controls</strong></p><p>Lead with the decision a person faces. Use the controls to show what changed. Include the simplest comparison that might explain the result and say what remains unknown.</p>',s)
    s=re.sub(r'<p>Headlines are claims.*?</p>',
        '<p>Use a short title without a final period. Center the key below the panel it describes. Place sources at the lower right and link to the underlying records. Reserve points for observations. Use space between labels.</p>',s)
    for a,b in [('What the map gives back','What the comparison shows'),('Do my cells look normal?','Can I pool this batch with the last one?'),('a check on every batch, beside every lab&#8217;s normal','what shifted, how large the change was and which plates merit review'),('a dataset</td>','a data buyer</td>'),('Does this data convert?','What does this dataset add?'),('a signed, dated record that travels with it','the change in model performance at a fixed cost'),('a nonprofit holds the map','an independent nonprofit maintains the benchmark')]:
        s=s.replace(a,b)
    return s


def prepare(s,stem):
    if stem=="whitepaper":
        s=science.transform(s)
    elif stem in ("data-fit","product-vision"):
        s=product.transform(s,stem)
    elif stem=="landscape":
        s=landscape.transform(s)
    elif stem=="roadmap":
        s=roadmap._roadmap(s)
    elif stem=="brand":
        s=brand(s)
    s=s.replace("AI &#215; Bio","Confidence with Controls")
    s=re.sub(r'(?<!\S)(?:&#183;|·)(?!\S)', '&nbsp;',s)
    s=s.replace('../analysis/control-drift/README.md','https://github.com/kat-titter/datum-line/tree/main/analysis/control-drift')
    s=s.replace('../analysis/control-drift/','https://github.com/kat-titter/datum-line/blob/main/analysis/control-drift/')
    s=s.replace('https://github.com/kat-titter/datum-line/blob/main/analysis/control-drift/README.md','https://github.com/kat-titter/datum-line/tree/main/analysis/control-drift')
    extra='''<style>
    .docnav{display:flex;gap:.55em 1.65em;flex-wrap:wrap;margin:34px 0 0;padding:18px 0 0;border-top:1px solid var(--rule);font:13px/1.45 'IBM Plex Mono',monospace}
    .docnav a{color:inherit;text-decoration:underline;text-underline-offset:3px}
    @media(prefers-color-scheme:light){:root{--grn:#0c7559}}
    @media print{.docnav{display:none}:root{--grn:#0c7559}h1,h2,h3{break-after:avoid}p,li{orphans:3;widows:3}a{overflow-wrap:anywhere}}
    </style>'''
    links=[('./','All documents'),('../','Deck'),('whitepaper.html','Science'),('product-vision.html','Product'),('patents.html','Patent record')]
    if stem not in ('data-fit','patents'):
        links.append((stem+'.pdf','PDF'))
    nav='<nav class="docnav" aria-label="Related documents">' + ''.join(f'<a href="{url}">{label}</a>' for url,label in links if url!=stem+'.html') + '</nav>'
    return s.replace('</head>',extra+'</head>').replace('</main>',nav+'</main>')
