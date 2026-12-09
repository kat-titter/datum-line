"""The stage text lint: on every talk view, every text run the room sees has a job, and the view stays inside a word budget.

A run passes when it is a headline (h1 to h3), a key number (40 px or more, a figure with at most three words), a label on a mark or
axis (SVG text, text inside a figure (role img or table) or drawn over one, or the unit under a key number), a legend or key entry
(text on the same row as its swatch or icon), or an index link (inside an <a>). A label or key entry is six words at most: a longer
run is a sentence. A builder can say a run's job with data-stage="headline | number | label | key | link" on the run itself where
the page structure cannot show it. Anything else is floating text: it fails with its view, text and position, and goes to the notes
(.pdf, .pdfv) or is cut. The budget counts every stage word but the values on a figure (lab numbers, axis ticks, prices); a talk
view over STAGE_WORDS fails. Runs the deck's author shaped and decides on are in HELD: printed on every run, not counted.

The views are mounted once, by the PDF's own print page (figures/build_deck_pdf.py: stage layer, motion settled, each page's host
named by its view), so the lint sees exactly what prints.

Usage:  PYTHONPATH=figures python figures/stage_lint.py [index.html] [--json OUT]        (from the repository root; exits 1 on a failure)
"""
import html as H
import json
import os
import re
import subprocess
import sys
import tempfile

CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
STAGE_WORDS = 50
LINT_JS = r'''const probe = r => {
const O = r.host.getBoundingClientRect();      // the page's own origin: positions are read on the slide
const vis = e => { for (let n = e; n && n !== r.host; n = n.parentNode || n.host) { if (n.nodeType !== 1) continue; const c = getComputedStyle(n);
  if (c.display === 'none' || c.visibility === 'hidden' || parseFloat(c.opacity) < 0.05) return false; } const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0; };
const box = e => e.getBoundingClientRect();
const overlapY = (a, b) => Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.3 * Math.min(a.height, b.height);
const inside = (a, b) => a.left >= b.left - 2 && a.right <= b.right + 2 && a.top >= b.top - 2 && a.bottom <= b.bottom + 2;
const figures = [...r.querySelectorAll('img, canvas, svg')].filter(f => vis(f) && !(f.parentElement && f.parentElement.closest('svg'))
  && (f.getAttribute('viewBox') || '').trim() !== '0 0 24 24').map(box).filter(b => b.width * b.height > 12000);
const swatch = n => { if (!(n instanceof Element) || !vis(n)) return false; const b = box(n); if (b.width > 34 || b.height > 34 || b.width < 4) return false;
  if (n.tagName.toLowerCase() === 'svg') return true; const c = getComputedStyle(n);
  return (c.backgroundColor !== 'rgba(0, 0, 0, 0)' && c.backgroundColor !== 'transparent') || parseFloat(c.borderTopWidth) > 0 || !!n.querySelector('svg'); };
const marks = [...r.querySelectorAll('img, canvas, svg, [style*="border-radius:50%"]')].filter(m => vis(m) && !(m.parentElement && m.parentElement.closest('svg')));
const runs = [];
const walker = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let n;
while ((n = walker.nextNode())) {
  const t = n.textContent.replace(/\s+/g, ' ').trim(); if (!t) continue; const e = n.parentElement; if (!e || !vis(e)) continue;
  if (e.closest('style, script, title, desc')) continue;
  let px; if (e instanceof SVGElement) { const fs = parseFloat(getComputedStyle(e).fontSize); const m = e.getScreenCTM(); px = fs * (m ? Math.hypot(m.a, m.b) : 1); }
  else px = parseFloat(getComputedStyle(e).fontSize);
  const b = box(e); const words = t.split(' ').filter(w => /[A-Za-z0-9\u00C0-\u024F]/.test(w)).length; let role = null;
  const near = m => { const q = box(m); const gapX = Math.max(q.left - b.right, b.left - q.right, 0), gapY = Math.max(q.top - b.bottom, b.top - q.bottom, 0);
    return (gapY === 0 && gapX <= 20) || (gapX === 0 && gapY <= 14); };
  if (e.closest('h1, h2, h3') || (px >= 40 && b.top - O.top < 200)) role = 'headline';
  else if (e.closest('a')) role = 'link';
  else if (e.closest('[data-stage]')) role = e.closest('[data-stage]').getAttribute('data-stage');
  else if (px >= 40 && /\d/.test(t) && words <= 3) role = 'number';
  else if (e instanceof SVGElement || e.closest('[role="img"], [role="table"], table') || figures.some(f => inside(b, f))) role = 'label';
  else {
    for (let p = e, k = 0; p && p !== r && k < 3 && !role; p = p.parentElement, k++) {
      const sibs = p.parentElement ? [...p.parentElement.children].filter(s => s !== p) : [];
      if (sibs.some(s => swatch(s) && overlapY(box(s), b))) role = 'key';
      const prev = p.previousElementSibling;
      if (!role && prev && vis(prev) && parseFloat(getComputedStyle(prev).fontSize) >= 40 && /\d/.test(prev.textContent)) role = 'label';
    }
    if (!role && marks.some(near)) role = 'label';
  }
  if ((role === 'label' || role === 'key') && words > 6) role = null;      // a sentence is not a label, whatever sits beside it
  const data = t.split(' ').every(w => /^[−\-+~$×]?[\d.,]+(k|M|B|%|×|µm)?(\/[a-z]+)*[,;.]?$/.test(w)) && px < 40;      // a value that names the data: a lab, a tick, a price
  runs.push({t, role, px: Math.round(px), x: Math.round(b.left - O.left), y: Math.round(b.top - O.top), words, data});
}
return runs;
};
'''


# (view, the run's first words), or (view, None) for its word budget
HELD = {
    ('02a', 'co-inventor, Axiom Bio'),                # the founder's record (02a tiles): what each number counts
    ('04b', 'why now'), ('04b', 'JUMP Cell Painting'), ('04b', None),      # 04b (03b in the archive) kept as is: the why-now pair and its sources
    ('03a', 'Pick the data'), ('03a', None),          # the data-fit card stays one card; 03a's member rows (05b in the archive)
    ('08', 'Datum Line hosts'), ('08', None),         # the product fact beside other tools; the six solid checks
    ('10', 'Have control images'), ('10', 'to start a nonprofit FRO'),      # the close's ask, and what the raise starts
    ('09', None),                                     # the milestones as approved; cuts proposed in the PR
    ('A0', 'Appendix'), ('A0', 'Supporting science'),
    ('06c', 'how far apart two maps'), ('06c', 'Labs own their data'), ('06c', None),      # 53 words before the e20 panel added 10      # the y axis explained (06c's left third); decentralization on stage
}


def held(f):
    if f['kind'] == 'budget':
        return (f['view'], None) in HELD
    return any(f['view'] == c and w and f['text'].startswith(w) for c, w in HELD)


def views(deck_path='index.html'):
    """{view code: [text runs with their job]}, from the print page with the probe run on every page's shadow root."""
    tmp = tempfile.mkdtemp()
    page = os.path.join(tmp, 'print.html')
    subprocess.run([sys.executable, 'figures/build_deck_pdf.py', deck_path, page], check=True, capture_output=True)
    probe = ('<script>setTimeout(()=>{const out={};document.querySelectorAll(".pg").forEach(h=>{'
             'out[h.id]=probe(h.shadowRoot);});'
             'document.body.setAttribute("data-out",JSON.stringify(out));},2500);</script>')
    s = open(page).read()
    assert s.count('</body>') == 1, 'the print page changed shape'
    open(page, 'w').write(s.replace('</body>', f'<script>{LINT_JS}</script>{probe}</body>', 1))
    run = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--window-size=1280,720', '--virtual-time-budget=12000', '--dump-dom',
                          'file://' + page], capture_output=True, text=True)
    m = re.search(r'data-out="([^"]*)"', run.stdout)
    assert run.returncode == 0 and m, f'Chrome gave no result (exit {run.returncode}): {run.stderr[-400:]}'
    out = json.loads(H.unescape(m.group(1)))
    # the print page names a slide's first view by the slide alone (06, then 06b): the lint names it 06a when it has more
    return {(k + 'a' if k + 'b' in out else k): v for k, v in out.items()}


def lint(deck_path='index.html'):
    """Floating text and the word budget on every view; returns (failures, words per view)."""
    fails, words = [], {}
    for code, runs in views(deck_path).items():
        assert runs, f'{code}: the probe found no text'
        words[code] = sum(r['words'] for r in runs if not r['data'])
        fails += [{'view': code, 'kind': 'run', 'text': r['t'], 'x': r['x'], 'y': r['y']} for r in runs if not r['role']]
        if code != 'A0' and words[code] > STAGE_WORDS:
            fails.append({'view': code, 'kind': 'budget', 'text': f'{words[code]} stage words, over {STAGE_WORDS}', 'x': 0, 'y': 0})
    return fails, words


if __name__ == '__main__':
    path = next((a for a in sys.argv[1:] if a.endswith('.html')), 'index.html')
    fails, words = lint(path)
    print('stage words:', ', '.join(f'{k} {v}' for k, v in words.items()))
    for f in fails:
        print(f"  {f['view']}  ({f['x']}, {f['y']})  {f['text']}" + ('   [held for the author]' if held(f) else ''))
    n_held = sum(map(held, fails))
    if '--json' in sys.argv:
        json.dump({'fails': fails, 'words': words}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    print(f'{len(fails) - n_held} failures, {n_held} held for the author')
    sys.exit(1 if len(fails) > n_held else 0)
