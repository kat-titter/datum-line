"""Write a print page for the deck: one 1280x720 page per slide state, animations settled.
Chrome then prints it to datum-line-deck.pdf. Slides with click states get one page each.
Use the web route for the short talk and appendix, and the original order for the archive.

Usage:  python figures/build_deck_pdf.py index.html OUT.html
        chrome --headless --print-to-pdf=datum-line-deck.pdf --no-pdf-header-footer OUT.html
"""
import json
import re
import sys

src, out = sys.argv[1], sys.argv[2]
t = open(src).read()
links = '\n'.join(re.findall(r'<link[^>]*>', re.search(r'<head>(.*?)</head>', t, flags=re.S).group(1)))
meta = json.loads(re.search(r'const META=(\[.*?\]);', t, flags=re.S).group(1))
templates = re.findall(r'<template id="t\d+">.*?</template>', t, flags=re.S)
assert len(templates) == len(meta)
# Populate reused micrographs in the templates before cloning slide states.
fields = ''.join(re.findall(r'<script id="dl-fields">.*?</script>', t, re.S))

pages = []
for i, m in enumerate(meta):
    states = len(next(iter(m['steps'].values()))) if m['steps'] else 1
    pages += [(i, s) for s in range(states)]

route = re.search(r'const ROUTE=(\[.*?\]);', t, flags=re.S)
names = {}
if route:
    ordered = json.loads(route[1])
    names = {f'{i}.{step}': key for i,step,key in ordered}
    assert len(names) == len(ordered) == len(pages)
    assert {(i,s) for i,s,_ in ordered} == set(pages)
    pages = [(i,s) for i,s,_ in ordered]

page = f'''<!doctype html><html><head><meta charset="utf-8"><title>Datum Line</title>{links}
<style>@page {{ size: 1280px 720px; margin: 0; }} html, body {{ margin: 0; background: #fff; }}
.pg {{ width: 1280px; height: 720px; overflow: hidden; page-break-after: always; break-after: page; }}</style></head><body>
{''.join(templates)}
{fields}
<script>
const META = {json.dumps(meta)};
const PAGES = {json.dumps(pages)};
const NAMES = {json.dumps(names)};
// settle every animation and transition at its end state; keep shadows and gradients as on screen
const SETTLE = '*{{animation-delay:0s!important;animation-duration:.001s!important;animation-iteration-count:1!important;transition:none!important}}';      // .talk shows: the PDF prints the stage
// slides carry the lowest essential text: the PDF prints what the room sees; legends and sources are notes
const STAGE = '.pdf{{display:none!important}}.pdfv{{visibility:hidden!important}}';
for (const [i, s] of PAGES) {{
  const host = document.createElement('div'); host.className = 'pg in';
  // links reach each slide: each page takes its slide's address (04, 04b, A7), as the web deck's
  // sections do, so an in-page link (#A7) prints as a jump to that page of the PDF
  host.id = NAMES[i + '.' + s] || (i < 10 ? String(i + 1).padStart(2, '0') : 'A' + (i - 10)) + (s ? String.fromCharCode(97 + s) : '');
  // Chrome lists a PDF's jump targets from links in the page itself and never looks inside a slide's shadow tree, so each page
  // also holds an unseen link to its own address; without it the slides' links print, and go nowhere
  const self = document.createElement('a'); self.href = '#' + host.id; host.appendChild(self);
  const root = host.attachShadow({{mode: 'open'}});
  root.appendChild(document.getElementById('t' + i).content.cloneNode(true));
  const st = document.createElement('style'); st.textContent = SETTLE + STAGE; root.appendChild(st);
  const steps = META[i].steps;
  if (steps) {{
    const el = root.querySelector('[class*="step-"]');
    el.className = el.className.replace(/step-\\d/, 'step-' + s);
    for (const k in steps) root.querySelectorAll('[data-h="' + k + '"]').forEach(e => e.textContent = steps[k][s]);
  }}
  document.body.appendChild(host);
}}
</script></body></html>'''
open(out, 'w').write(page)
print(len(pages), 'pages:', ' '.join(f'{i + 1}.{s}' if meta[i]['steps'] else str(i + 1) for i, s in pages))
