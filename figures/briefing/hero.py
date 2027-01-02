"""Talk view 07, the case study: AMG 900 and nuclear area in 11 labs, as one figure that stands alone.

The archive keeps its own drawing of this card (slide07.value); the talk redraws it so that the bar chart reads as a
plot: the value axis has a line, ticks and a rotated title with its unit, each bar has its lab under it, the stain key
has a row to itself under the images it keys, and the mechanism is a three-step chain whose steps are the ones the
explainer at explainers/amg900/ states (Figure 1b: Aurora B is inhibited, chromosomes misalign, one undivided cell;
"both sets can end up inside one nuclear envelope"). Crops are each lab's cell nearest the median nuclear area (results/e18); bars are each
lab's released profile over every plate (results/e19), so headline, bars and README give one range."""
import base64
import math
import re

from parts import *

CARD = re.compile(r'<div class="r fig"[^>]*><svg viewBox="-6 -4 1180 418"[\s\S]*?</svg></div>')
STEPS = ('AMG 900 inhibits Aurora B', 'Chromosomes misalign', 'One cell can keep both DNA sets')
# Widths of the three steps as Chrome sets them in Archivo at this card's label size, in viewBox units, read from the
# printed page. The arrows between steps are drawn, since the web font has no arrow glyph, so they need positions.
STEP_W = (272, 244, 334)


def figure():
    e18, e19 = results('e18-median-cell.json'), results('e19-rank-order.json')
    labs = sorted(e18['labs'], key=lab_number)
    ratio = {s: e19['fold_change_by_lab'][s]['AMG900'] for s in labs}
    lo, hi = min(ratio.values()), max(ratio.values())
    assert sorted(ratio) == sorted(e19['fold_change_by_lab']) and len(labs) == 11
    assert round(lo, 2) == e19['amg900']['fold_change_min'] and f'{lo:.1f}–{hi:.1f}' == '1.3–2.1'      # the headline's range
    uri = lambda src, c: 'data:image/png;base64,' + base64.b64encode(open(f'figures/assets/median-cell/{src}-{c}.png', 'rb').read()).decode()
    W, H = 1168, 410
    S = min((1168 - 44) / (W + 12), (FIG_H - 31) / (H + 8))      # px per unit, as in the archive's card
    T = round(T_TEXT / S, 1)
    cx0, P, cs = 132, 93, 74
    X = lambda k: cx0 + k * P
    mid = lambda k: X(k) + cs / 2
    ink = lambda s: PINK if s == 'source_2' else INK2
    bold = lambda s: 700 if s == 'source_2' else 400
    y1, y2 = 34, 114
    bar20 = 20 / e18['window_um'] * cs
    g = [text(cx0 - 14, y1 - 10, 'Lab', T, INK, 'end', 700),
         text(cx0 - 14, y1 + cs / 2 + 8, 'DMSO', T, INK2, 'end'),
         text(cx0 - 14, y2 + cs / 2 - 4, 'AMG 900', T, INK2, 'end') + text(cx0 - 14, y2 + cs / 2 + 22, f'{e18["dose_um"]} &#181;M', T, INK2, 'end')]
    for k, s in enumerate(labs):
        g.append(text(mid(k), y1 - 10, str(lab_number(s)), T, ink(s), 'middle', bold(s)))
        scale = ''
        if k == len(labs) - 1:      # twelve crops at one scale share one labelled bar, on the last crop
            scale = (f'<path d="M {X(k) + cs - 6 - bar20:.1f} {y2 + cs - 7} h {bar20:.1f}" stroke="#f6f7f7" stroke-width="2" stroke-linecap="round"/>'
                     + text(X(k) + cs - 6, y2 + cs - 12, '20 &#181;m', round(13 / S, 1), '#f6f7f7', 'end', extra='style="font-family:\'IBM Plex Mono\', Menlo, monospace;"'))
        g.append(f'<g class="f" style="animation-delay:{0.3 + 0.05 * k:.2f}s"><image href="{uri(s, "dmso")}" x="{X(k)}" y="{y1}" width="{cs}" height="{cs}"/></g>'
                 f'<g class="pop" style="animation-delay:{1.0 + 0.06 * k:.2f}s"><image href="{uri(s, "amg900")}" x="{X(k)}" y="{y2}" width="{cs}" height="{cs}"/>{scale}</g>')
    # the stain key: its own row, directly under the images, at their left edge
    ky = y2 + cs + 11
    g.append(f'<g class="f" style="animation-delay:1.65s" data-stage="key">'
             f'<rect x="{cx0}" y="{ky}" width="18" height="18" rx="4" fill="#ef74ad"/>' + text(cx0 + 26, ky + 17, 'Nuclei', T, INK2)
             + f'<rect x="{cx0 + 134}" y="{ky}" width="18" height="18" rx="4" fill="#3fe0a0"/>' + text(cx0 + 160, ky + 17, 'Cell body', T, INK2) + '</g>')
    # the plot: nuclear area as a multiple of the lab's own DMSO wells, one bar per lab on its images' column
    top, by, bh = 2.5, 338, 100
    Y = lambda v: by - v / top * bh
    ax, x_end = cx0 - 8, X(len(labs) - 1) + cs + 8
    for v in (1, 2):
        g.append(f'<path d="M {ax} {Y(v):.1f} H {x_end}" stroke="{GRID}" stroke-width="1.5"/>')
    for k, s in enumerate(labs):
        g.append(f'<rect class="bar" style="animation-delay:{1.8 + 0.05 * k:.2f}s; transform-origin:50% {by}px" x="{mid(k) - 20:.1f}" y="{Y(ratio[s]):.1f}" width="40" '
                 f'height="{by - Y(ratio[s]):.1f}" fill="{PINK if s == "source_2" else "#6cc3a3"}"/>')
        g.append(text(mid(k), by + 28, str(lab_number(s)), T, ink(s), 'middle', bold(s)))
    g.append(f'<path d="M {ax} {Y(top):.1f} V {by} H {x_end}" fill="none" stroke="{MUTE}" stroke-width="2"/>')
    for v in (0, 1, 2):
        g.append(f'<path d="M {ax - 6} {Y(v):.1f} h 6" stroke="{MUTE}" stroke-width="2"/>' + text(ax - 11, Y(v) + 8, str(v), T, INK2, 'end'))
    yc = (Y(top) + by) / 2
    g.append(text(0, 0, 'Nuclear area', T, INK, 'middle', 700, f'transform="translate(26 {yc:.1f}) rotate(-90)"')
             + text(0, 0, '(&#215; DMSO)', T, INK2, 'middle', 400, f'transform="translate(52 {yc:.1f}) rotate(-90)"'))
    g.append(text(ax - 11, by + 28, 'Lab', T, INK, 'end', 700))
    # why: the mechanism as three steps, the whole row a link to the explainer that backs each step
    my, x = by + 64, cx0
    row = [text(cx0 - 14, my, 'Why', T, INK, 'end', 700)]
    for i, (step, w) in enumerate(zip(STEPS, STEP_W)):
        if i:
            row.append(f'<path d="M {x + 14} {my - 8} h 26 m -8 -7 l 8 7 l -8 7" fill="none" stroke="{INK2}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>')
            x += 54
        row.append(text(x, my, step, T, INK2))
        x += w
    row.append(f'<g transform="translate({x + 6:.1f},{my - 19:.1f}) scale(0.85)" fill="none" stroke="{INK2}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></g>')
    g.append(f'<a class="f" style="animation-delay:2.4s" href="explainers/amg900/" target="_blank" rel="noopener">{"".join(row)}</a>')
    aria = (f'AMG 900 in {len(labs)} labs. Top: each lab&#8217;s cell nearest the median nuclear area in DMSO and in AMG 900, nuclei pink and cell body green. '
            f'Bottom: nuclear area in AMG 900 as a multiple of the lab&#8217;s own DMSO wells, {lo:.1f} to {hi:.1f}, median {e19["amg900"]["fold_change_median"]:.1f}. '
            f'Why: {STEPS[0]}, {STEPS[1].lower()}, {STEPS[2].lower()}; the row links to the mechanism explainer.')
    return (f'<div class="r fig" style="animation-delay:0.1s; position:absolute; left:56px; top:{FIG_TOP}px; width:1168px; height:{FIG_H}px; {CARD_ON_DARK} padding:14px 22px; display:flex; align-items:center;">'
            f'<svg viewBox="-6 -4 {W + 12} {H + 8}" width="100%" height="100%" role="img" aria-label="{aria}" style="display:block;">{"".join(g)}</svg></div>')


def caption():
    n = results('e19-rank-order.json')['settings']
    assert (n['n_labs'], n['dose_um']) == (11, 5)
    return (f'<b>Nuclear area after AMG 900 ({n["dose_um"]} &#181;M).</b> Top, cells nearest median area; DNA, pink; actin, Golgi and membrane, green. '
            f'Bottom, median relative to same-plate DMSO (n = {n["n_plates"]:,} plates)')


def crop_gap():
    """The largest distance of a pictured cell's nuclear area from its lab's median, as a percent of the median."""
    labs = results('e18-median-cell.json')['labs'].values()
    gap = max(abs(v['shown_nuclear_area_um2'][c] / v['median_area_um2'][c] - 1) for v in labs for c in ('dmso', 'amg900'))
    return math.ceil(100 * gap)      # rounded up, so "within" holds


def detail():
    n, a = results('e19-rank-order.json')['settings'], results('e19-rank-order.json')['amg900']
    return (f'AMG 900 at {n["dose_um"]} &#181;M against each plate&#8217;s own DMSO wells, {n["n_plates"]:,} plates. '
            f'Bars are the released nuclear area feature, each lab&#8217;s median over its plates: {a["fold_change_min"]}&#215; to {a["fold_change_max"]}&#215;, median {a["fold_change_median"]}&#215;. '
            f'Each crop is the whole cell nearest the median nuclear area of three plates per lab, within {crop_gap()}% of it. '
            'The chain is a summary: a treated cell can also form several nuclei.')


def transform(t):
    assert len(CARD.findall(t)) == 1
    return CARD.sub(lambda m: figure(), t)
