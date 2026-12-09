"""Slide 03, the game and the reveal (two views): a builder of its own since 26 Oct 2026. The slide is written in
figures/templates/slide03.html, edited there directly, and its images are filled from figures/assets on every build. Until then
it was hand-built HTML changed only by string and regex passes (coherence.py, refine.py); build_evidence keeps it out of them.
The confusion matrix is drawn here from results/e1 on every build."""
import json
import re

from parts import inline_assets, icon

MONO = 'font-family="IBM Plex Mono, Menlo, monospace"'
SANS = 'font-family="Archivo, Helvetica Neue, Helvetica, sans-serif"'      # row numbers: a shorter line box than the mono, so 22 px fits a 28-unit row


def matrix():
    """03b: which lab the classifier named for every well (results/e1, 93,228 wells), true lab down, named lab across; each
    square's shade is its share of the row, light grey for none, so the diagonal is the 99.9%. Talk scale, 22 px:
    22-unit squares on a 28-unit pitch and 22-unit titles; every row named, lab 2's in pink, its square the
    one pink point. The diagonal carries the reading on stage, so the shade key is in the reader's line under it."""
    e1 = json.load(open('results/e1.json'))['all_sources']['confusion_matrix']
    num = lambda l: int(l.split('_')[1])
    order = sorted(range(len(e1['labels'])), key=lambda i: num(e1['labels'][i]))
    M = [[e1['rows_true_cols_pred'][i][j] for j in order] for i in order]
    labs = [num(e1['labels'][i]) for i in order]
    shades = ['#e4e8e9', '#a3dcc6', '#6cc3a3', '#0f8f6c', '#0a5c46']
    level = lambda share: 0 if share == 0 else 1 if share < 0.01 else 2 if share < 0.5 else 3 if share < 0.99 else 4
    C, P, x0, y0 = 20, 24, 76, 38      # 17 Nov: a 24-unit pitch, the column now starts under its why-now title (26 on 26 Oct)
    n = len(M)
    g = [f'<text x="{x0}" y="22" {SANS} font-size="22" fill="#454c50">named lab</text>',
         f'<text transform="translate(14,{y0}) rotate(90)" {SANS} font-size="22" fill="#454c50">true lab</text>']
    for i, row in enumerate(M):
        total = sum(row)
        pink = labs[i] == 2                                  # every row named, not lab 2 alone; lab 2's in pink
        g.append(f'<text x="{x0 - 10}" y="{y0 + i * P + 18}" {SANS} font-size="22" font-weight="{700 if pink else 400}" fill="{"#be1e74" if pink else "#454c50"}" text-anchor="end">{labs[i]}</text>')
        for j, c in enumerate(row):
            fill = '#be1e74' if i == j and labs[i] == 2 else shades[level(c / total)]      # lab 2 named right: the one pink point
            g.append(f'<rect class="f" style="animation-delay:{0.3 + 0.025 * (i + j):.2f}s" x="{x0 + j * P}" y="{y0 + i * P}" width="{C}" height="{C}" rx="4" fill="{fill}"/>')
    W, H = x0 + n * P, y0 + n * P
    # the shades' key in the reader's line: on stage the dark diagonal against light grey reads without it, and the row it
    # took leaves the matrix ending level with the tiles
    key = ('<span class="pdf" style="display:block; margin-top:4px; font-family: \'IBM Plex Mono\', Menlo, monospace; font-size:12px; color:#666e72;">'
           'shade: the share of a row&#8217;s wells, light grey none to dark all; 93,228 wells, results/e1</span>')
    return (f'<div class="cm" style="grid-column:1/-1; margin-top:-2px;"><svg viewBox="-4 -8 {W + 8} {H + 8}" width="{W + 8:.0f}" height="{H + 8:.0f}" role="img" '
            f'aria-label="Confusion matrix of true lab against the lab the classifier named, for 93,228 wells: nearly every well on the diagonal." style="display:block;">'
            + ''.join(g) + f'</svg>{key}</div>')


TXT = "font-family: 'Archivo', 'Helvetica Neue', Helvetica, sans-serif; font-size:22px; line-height:30px;"
CELLS_PUBLIC = '1.8B'      # README [25]: 1,810,840,525 cells in cpg0016 (JUMP Hub, Dataset overview)


def n_labs():
    return len(json.load(open('results/e1.json'))['all_sources']['confusion_matrix']['labels'])


def stat():
    """03b's number block: the classifier's balanced accuracy and chance for this many labs, both read from results/e1, the
    two short lines beside the number ending on its baseline."""
    a = json.load(open('results/e1.json'))['all_sources']
    acc, chance = a['balanced_accuracy'], a['chance']
    assert abs(chance - 1 / n_labs()) < 1e-9, 'chance is one lab in n'
    return ('<div style="grid-column:1/-1; display:flex; align-items:last baseline; gap:18px;">'
            "<span style=\"font-family: 'Archivo', 'Helvetica Neue', Helvetica, sans-serif; font-size:72px; font-weight:700; letter-spacing:-0.045em; "
            f'line-height:.9; color:#14171a;">{100 * acc:.1f}%</span>'
            f"<span style=\"{TXT} color:#454c50;\">names the lab<br>chance {100 * chance:.0f}%</span></div>")


def source():
    """03a, where the eleven labs' images come from: one line above the controls row, so the source reads before the subset
    the checks pick out of it (U2OS, Cell Painting, DMSO). The repository names JUMP cpg0016 [7]; the same icon marks the public
    images on 05's repository view."""
    return (f'<div class="src03" style="position:absolute; left:56px; top:196px; white-space:nowrap; display:flex; align-items:center; gap:8px; {TXT} color:#454c50;">'
            # the count waited for the guess, so the first view names the source only; "11 labs" arrives on the click
            f'{icon("cells", "#14171a", 24)}<span><b style="font-weight:700; color:#14171a;">public</b> JUMP data</span></div>')


def whynow():
    """03b, why now: AI's thirst for large pools of data, and more public biology repositories (until 17 Nov a dated strip under
    02d). Two forces, each the title of the evidence it explains: the tiles are the public pool (supply), the classifier is the AI
    trained on it (demand), and the two arrows meet between them. What the model learns first is the lab: the 99.9% below."""
    head = 'display:flex; align-items:center; gap:8px; font-weight:700; color:#14171a; white-space:nowrap;'
    tip = lambda d: (f'<svg viewBox="0 0 12 16" width="12" height="16" fill="none" stroke="#454c50" stroke-width="2.2" stroke-linecap="round" '
                     f'stroke-linejoin="round" style="flex-shrink:0; margin:0 -1px;" aria-hidden="true"><path d="{d}"/></svg>')
    line = '<i style="flex:1; height:2.2px; border-radius:2px; background:#454c50;"></i>'
    meet = (f'<span class="wn wn-m" style="flex:1; display:flex; align-items:center; margin-left:8px;">{line}{tip("M4 3l6 5-6 5")}'
            f'<i style="width:14px; height:14px; border-radius:50%; background:#0f8f6c; flex-shrink:0; margin:0 5px;"></i>{tip("M8 3L2 8l6 5")}{line}</span>')
    # no kicker: the two forces meeting say why now. The pool's size goes to the reader's line, above the title, since the
    # numbered tiles and the matrix rows already count the labs on stage
    return (f'<div class="wn wn-l" style="position:absolute; left:56px; top:196px; width:650px; {TXT}">'
            "<div class=\"pdf\" style=\"position:absolute; left:0; bottom:100%; font-family: 'IBM Plex Mono', Menlo, monospace; font-size:12px; "
            f'line-height:16px; color:#666e72; white-space:nowrap;">JUMP Cell Painting: {n_labs()} labs, {CELLS_PUBLIC} cells</div>'
            f'<div style="{head}">{icon("cells", "#14171a", 24)}More public cell data{meet}</div></div>'
            f'<div class="wn wn-r" style="position:absolute; left:720px; top:196px; {TXT}">'
            f'<div style="{head}">{icon("ai-reads", "#14171a", 24)}AI thirsty for large data pools</div></div>')


FIELD = re.compile(r'(class="bar" style="[^"]*width:calc\(100% \* 100 / )([\d.]+)(\))')
TILE_IMG = 'style="width:100%; height:100%; object-fit:cover; display:block;"'


def same_scale(html):
    """17 Nov (pitch minimum, eleven scale bars become one): the labs' cameras see fields 627 to 832 micrometres wide, so one bar is
    true only if every tile shows the same field. Each image is zoomed about its centre to the narrowest field, and the one bar
    (the last tile's; the template hides the rest) is 100 micrometres of that. Returns the page and the scale's words for the notes."""
    head, *tiles = re.split(r'(?=<div class="tile")', html)
    fields = [float(FIELD.search(t).group(2)) for t in tiles]
    assert len(tiles) == 11 and all(t.count(TILE_IMG) == 1 for t in tiles), 'eleven tiles, one image each'
    common = min(fields)
    assert max(fields) / common < 1.4, 'a zoom past 1.4 would soften the 320 px tiles'
    tiles = [FIELD.sub(lambda m: f'{m.group(1)}{common}{m.group(3)}', t.replace(TILE_IMG, f'{TILE_IMG[:-1]} transform:scale({f / common:.3f});"'))
             for t, f in zip(tiles, fields)]
    return head + ''.join(tiles), f'one bar, 100 &#181;m: every tile shows the same field, {common:.0f} &#181;m wide (the cameras see {common:.0f} to {max(fields):.0f})'


def build():
    html, scale = same_scale(open('figures/templates/slide03.html').read())
    html = inline_assets(html)
    for mark, piece in (('{{stat}}', stat()), ('{{matrix}}', matrix()), ('{{source}}', source()), ('{{whynow}}', whynow()), ('{{scale}}', scale)):
        assert html.count(mark) == 1, mark
        html = html.replace(mark, piece)
    return html
