"""Slides 06 and 07 since 26 Oct 2026 (one slide of two views before): 06 the bridge and the network effect (three views since 5 Dec
2026: the labs aligned on controls, their actives read more clearly, every lab that joins), then 07 the market. First: data is the new currency, and cell data does not convert between labs: one public price
(figures/worth.py) beside EU-OPENSCREEN's four sites [13]. Then: the map sharpens with every lab that joins (results/e13),
and the route it opens, drawn by parts.path_strip: map, certificate, subscriptions, and an open end."""
from parts import *
import math
import random

from slide04 import density_chart, embedding, NUMBERS
from worth import PRICES, SITES


def sites_chart(tall=False, halo='#f6f7f7'):
    """EU-OPENSCREEN as reported: compounds replicate inside a site far more often than they pair across sites.
    tall is the 06a card; halo is the card colour behind the range labels, so gridlines break around them."""
    W, x0, x1 = 600, 170, 560
    H, rows, bh, g1, tick = (236, (56, 136), 28, 176, 202) if tall else (188, (42, 102), 22, 132, 156)
    X = lambda v: x0 + (x1 - x0) * v / 100
    g = []
    for v in (0, 50, 100):
        g.append(f'<path d="M {X(v):.1f} 18 L {X(v):.1f} {g1}" stroke="{GRID}" stroke-width="1.5"/>')
        g.append(text(X(v), tick, f'{v}%', 17, MUTE, 'middle'))
    g.append(text(X(50), H - 6, '% of compounds', 17, INK2, 'middle'))
    flask = lambda x, y: (f'<g transform="translate({x},{y - 13})" fill="none" stroke="{INK2}" stroke-width="1.7" stroke-linecap="round" '
                          f'stroke-linejoin="round" aria-hidden="true">{ICONS["lab"]}</g>')
    for k, (y, name, (lo, hi), fill, ink, verb, n) in enumerate(((rows[0], 'same lab', SITES['within'], '#c3c9cb', INK2, 'replicate', 1),
                                                                  (rows[1], 'other labs', SITES['across'], INK2, INK2, 'agree', 2))):
        g += [flask(28 * (2 - n + i), y) for i in range(n)]                    # one flask, then two: the same picture as 05b's rows
        g.append(text(62, y + 6, name, 19, INK2))
        g.append(f'<rect class="bar" style="animation-delay:{0.5 + 0.3 * k:.1f}s" x="{X(lo):.1f}" y="{y - bh / 2:.0f}" width="{X(hi) - X(lo):.1f}" '
                 f'height="{bh}" rx="{bh / 2:.0f}" fill="{fill}"/>')
        g.append(text(X(lo) - 10, y + 6, f'{lo}&#8211;{hi}% {verb}', 17, ink, 'end', 600,
                      f'stroke="{halo}" stroke-width="6" stroke-linejoin="round" paint-order="stroke"'))
    return svg(W, H, g, aria=f'Inside one lab {SITES["within"][0]} to {SITES["within"][1]} percent of compounds replicate; between labs '
                            f'{SITES["across"][0]} to {SITES["across"][1]} percent agree.')


# why now, in three short lines; each one is a board or a numbered reference in the PDF
WHY_NOW = (f'<div style="display:flex; flex-direction:column; gap:8px;">'
           f'<span style="{SANS} font-size:18px; font-weight:700; color:{D_TEXT};">Why now</span>'
           + ''.join(f'<div class="r" style="animation-delay:{0.9 + 0.18 * k:.2f}s; display:grid; grid-template-columns:24px 50px minmax(0,1fr); align-items:center; gap:12px; padding:9px 14px; '
                     f'border-radius:10px; background:rgba(246,247,247,.06);">{icon(ico, D_SOFT, 24)}'
                     f'<span style="{MONO} font-size:18px; color:{D_SOFT};">{when}</span>'
                     f'<span style="{SANS} font-size:18px; line-height:1.25; color:{D_TEXT};">{what}{pdf(src)}</span></div>'
                     for k, (ico, when, what, src) in enumerate((('map', '2023', '1.8B cells, public', ' (JUMP) [7, 25]'),
                                                  ('animal', '2025', 'FDA: fewer animal tests', ' [9]'),
                                                  ('certificate', '2025', '$30M per cell map', ': Roche to Recursion, Q3 2025 results [11]'),
                                                  ('ai-reads', 'now', 'AI reads cells', ', A10'))))
           + pdf(f'<span style="{MONO} font-size:12px; line-height:1.45; color:{D_DIM};">JUMP went public from 2023 [7] and counts 1,810,840,525 cells today; source_15 is not counted, '
                 f'so these are not this map&#8217;s eleven labs [25]</span>')
           + '</div>')


QREF = '<span style="{MONO} font-size:13px; font-weight:400; color:{MUTE};"> [{ref}]</span>'


def economy():
    """06a: the four sites in the figure card on the left; one price, the hero number, on the dark side to the right."""
    big, what, ref = PRICES[1]
    n = SITES['n_sites']
    chip = lambda ico, word: f'<span style="display:flex; align-items:center; gap:6px;">{icon(ico, INK2, 24)}{word}</span>'
    labs = f'<span style="display:flex; gap:2px;">{"".join(icon("lab", INK2, 24) for _ in range(n))}</span>'      # four labs, one flask each
    row = (f'<div style="display:flex; align-items:center; gap:18px; {SANS} font-size:18px; color:{INK};">{labs}<span>Same</span>'
           + ''.join(chip(i, w) for i, w in (('cells', 'cells'), ('serum', 'serum'), ('dyes', 'dyes'), ('protocol', 'protocol')))
           + pdf(f'<span style="color:{INK2};">supplied centrally [{SITES["ref"]}]</span>') + '</div>')
    card = (f'<div class="r" style="animation-delay:0.2s; position:absolute; left:56px; top:{FIG_TOP}px; width:748px; height:{FIG_H}px; {CARD_ON_DARK} '
            f'padding:18px 24px 16px; display:flex; flex-direction:column; gap:10px;">{row}'
            f'<div style="flex:1; display:flex; align-items:center;">{sites_chart(tall=True)}</div>'
            f'<div style="display:flex; flex-direction:column; gap:3px;">'
            f'<span style="{SANS} font-size:20px; font-weight:600; line-height:1.3; color:{INK};">&#8220;{SITES["quote"]}&#8221;</span>'
            f'<span style="{SANS} font-size:18px; color:{INK2};">EU-OPENSCREEN, 2025{pdf(", " + NUMBERS[n] + " sites" + QREF.format(MONO=MONO, MUTE=MUTE, ref=SITES["ref"]))}</span></div></div>')
    side = (f'<div class="r" style="animation-delay:0.6s; position:absolute; left:836px; top:{FIG_TOP}px; width:388px; height:{FIG_H}px; '
            f'display:flex; flex-direction:column; gap:12px;">'
            + WHY_NOW + '</div>')      # 26 Oct, simpler figures: the $30M joins Why now as one row
    return card + side


CSS = BASE_CSS + '''
    .flow .s { opacity: 0; pointer-events: none; transition: opacity .5s ease; }
    .step-0 .s0 { opacity: 1; pointer-events: auto; }
    ''' + view_motion(1) + '''
'''
H = f'position:absolute; left:56px; top:86px; width:1100px; margin:0; {SANS} font-size:44px; font-weight:600; letter-spacing:-0.028em; line-height:1.05; color:{D_TEXT};'
FOOT = f'position:absolute; left:56px; bottom:44px; width:1168px; {MONO} font-size:13px; line-height:1.5; color:{D_DIM};'
fig = lambda n: f'<span style="color:{D_TEXT}; font-weight:500;">fig {n}</span>'


def one_view(num, tag, h2, inner, foot, foot_w=1168, stage=''):
    """A dark talk slide with one view: since 26 Oct the network effect (06) and the market (07) are slides of their own."""
    right = f'<span data-h="tag" style="{MONO} font-size:14px; letter-spacing:0.1em; text-transform:uppercase; color:{D_GREEN};">{tag}</span>'
    return f'''<div class="flow step-0" style="width:1280px; height:720px; box-sizing:border-box; padding:52px 56px 48px; {DARK_BG} position:relative; overflow:hidden;">
  {dots(int(num), dark=True)}
  {header(num, '', dark=True, right_html=right)}
  <h2 class="s s0" style="{H}">{h2}</h2>
  <div class="s s0">{inner}</div>
  <div class="s s0 cap{'' if stage else ' pdfv'}" style="{FOOT} width:{foot_w}px;">{source(stage, foot) if stage else foot}</div>
</div>'''


def flywheel():
    """06, stage only: the growth loop in four steps (26 Oct 2026). Labs share controls free; each lab sharpens the map (this slide's
    curve); subscribers pay for the sharper data; labs get a share (the proposed terms, A15, A24), so the next lab joins."""
    step = lambda ico, words, d: (f'<div class="pop" style="animation-delay:{d}s; display:flex; flex-direction:column; align-items:center; gap:6px; text-align:center;">{icon(ico, D_GREEN, 30)}'
                               f'<span style="{SANS} font-size:18px; line-height:1.2; color:{D_TEXT};">{words}</span></div>')
    ARROW = {'&#8594;': 0, '&#8595;': 90, '&#8592;': 180, '&#8593;': 270}
    arrow = lambda a: (f'<span class="f" aria-hidden="true" style="animation-delay:2.3s; display:flex; justify-content:center; align-items:center;">'
                       + (f'<svg viewBox="0 0 24 24" width="22" height="22" style="transform:rotate({ARROW[a]}deg);"><path d="M4 12h15M14 7l5 5-5 5" fill="none" stroke="{D_SOFT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
                          if a in ARROW else f'<svg viewBox="0 0 24 24" width="22" height="22"><path d="M19 12a7 7 0 1 1-2.1-5" fill="none" stroke="{D_SOFT}" stroke-width="2" stroke-linecap="round"/><path d="M17 3v4h-4" fill="none" stroke="{D_SOFT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
                       + '</span>')
    return (f'<div class="talk" style="{PANEL_DARK} padding:20px 16px 16px;">'      # 26 Oct: in the one number panel, top-aligned like 04 and 07
            f'<div style="display:grid; grid-template-columns:1fr 34px 1fr; grid-template-rows:auto 30px auto; align-items:center; row-gap:4px;">'
            + step('lab', 'labs upload', 1.5) + arrow('&#8594;') + step('map', 'map sharpens', 1.7)
            + arrow('&#8593;') + arrow('&#8635;') + arrow('&#8595;')
            + step('subscriptions', 'labs earn', 2.1) + arrow('&#8592;') + step('certificate', 'AI teams pay', 1.9)
            + '</div>'
            + f'<div class="r" style="animation-delay:2.5s; display:flex; align-items:center; gap:10px; margin-top:16px; {SANS} font-size:18px; line-height:1.3; color:{D_TEXT};">{icon("lock", D_GREEN, 26)}'
              f'<span>Labs own their data.</span></div>'      # 26 Oct (Kat): decentralization, on stage (the loop is stage-only; A24 has the terms)
            + f'<div class="r pdf" style="animation-delay:2.7s; display:flex; align-items:center; gap:10px; margin-top:10px; {SANS} font-size:18px; line-height:1.3; color:{D_TEXT};">{icon("model", D_GREEN, 26)}'
              f'<span>AI teams return better models, opt-in.</span></div>'      # 26 Oct: the map learns from its AI customers; opt-in, they keep their models
            + '</div>')


def views(num, tags, heads, inners, feet):
    """A dark talk slide with click views (06 since 5 Dec 2026): each view has its own headline, figure and reader's legend; the
    section tag follows the view."""
    n = len(heads)
    right = f'<span data-h="tag" style="{MONO} font-size:14px; letter-spacing:0.1em; text-transform:uppercase; color:{D_GREEN};">{tags[0]}</span>'
    body = ''.join(f'<h2 class="s s{k}" style="{H}">{heads[k]}</h2>\n  <div class="s s{k}">{inners[k]}</div>\n  '
                   f'<div class="s s{k} cap pdfv" style="{FOOT}">{source("", feet[k])}</div>\n  ' for k in range(n))
    page = (f'<div class="flow step-0" style="width:1280px; height:720px; box-sizing:border-box; padding:52px 56px 48px; {DARK_BG} position:relative; overflow:hidden;">\n'
            f'  {dots(int(num), dark=True)}\n  {header(num, "", dark=True, right_html=right)}\n  {body}{cue(n, dark=True)}\n</div>')
    return page, {'tag': list(tags)}


N_VIEWS = 3
CSS3 = (BASE_CSS + '\n    .flow .s { opacity: 0; pointer-events: none; transition: opacity .5s ease; }\n    '
        + ', '.join(f'.step-{k} .s{k}' for k in range(N_VIEWS)) + ' { opacity: 1; pointer-events: auto; }\n    ' + view_motion(N_VIEWS) + '\n'
        '    .flow { cursor: pointer; }\n'
        # 06a: each lab's controls travel onto the shared normal; 06b: its drug wells make the same move, and the arrow turns into the
        # shared frame. Each element's own style is the end state, so print and reduced motion show the aligned picture.
        '    @keyframes dl-home { from { transform: translate(var(--dx), var(--dy)); } }\n'
        '    @keyframes dl-turn { from { transform: rotate(var(--a0)); } }\n'
        '    .dl-home { animation: dl-home 1.5s cubic-bezier(.45,0,.2,1) 1.6s both; }\n'
        '    .dl-turn { animation: dl-turn 1.1s cubic-bezier(.45,0,.2,1) 3.2s both; }\n')

GAIN = lambda a: percent_change(a['raw'], a['field'])      # how much more labs agree once aligned, in percent (06b's legend)
FRAME, PLATE = "field's frame", "plate's DMSO mean removed"
GREY_BAR = '#c3c9cb'      # the light grey of 07a's 'same lab' bar: ink reads on it


def pct(v):
    """A share as the room reads it: 99.9 above 99%, else whole percents (12, 9)."""
    return f'{v * 100:.1f}' if v > 0.99 else f'{v * 100:.0f}'


def bridge(e12, view, e20, e21):
    """06a and 06b, the step between "each lab has its own normal" (04) and "every lab that joins sharpens normal" (06c), drawn as
    the mechanism, 1:1 in px. Left, as measured: each lab's control wells sit in their own place (the lab centres of 04's map, for
    the eye). Right, aligned on controls: every lab's controls are moved onto one normal.

    view 0 (results/e20, named): the controls move, and the lab can no longer be told: the classifier that names the lab from
    held-out DMSO wells, as measured and in the field's frame, against chance, drawn as two bars and a chance line.
    view 1 (results/e12, e21): the same move applied to each lab's drug wells; its answer to the same known drugs is an arrow from
    its controls. The arrows are drawn to scale, not to flatter: the fan's mean angle between two arrows is the angle whose cosine
    is the measured agreement, as measured and then aligned, so the fan narrows by a few degrees; faint lines keep where each arrow
    was. The number is e21's: a model trained on ten labs names the compound in the eleventh, as measured and aligned; one dot per
    held-out lab on a line from no change."""
    by = e12['by_lab']; labs = sorted(by, key=lab_number); me = 'source_2'
    a = e12['every_batch']['agree_field']
    assert all(by[l]['agree_field']['field'] > by[l]['agree_field']['raw'] for l in labs), 'every arrow turns toward the others'
    assert a['field'] > a['own'] > a['raw'], 'the frame beats own controls, which beat as measured'
    W, HH, y0, h, pw = 1132, 406, 74, 258, 370
    others = [l for l in labs if l != me]; colour = dict(zip(others, greens(len(others)))); colour[me] = PINK
    ink = lambda l: PINK if l == me else GREEN
    AXIS, L = -40.0, 58      # the shared direction of the drug's answer on the page, and an arrow's length
    # One even fan, to scale: n arrows spaced evenly over a width W sit (n + 1) / (3 (n - 1)) W apart on average, so W is set to
    # make that average the angle whose cosine is the measured agreement. The labs that agree most sit in the middle of the fan.
    n = len(labs); mean_angle = lambda key: math.degrees(math.acos(a[key]))
    width = lambda key: mean_angle(key) * 3 * (n - 1) / (n + 1)
    ranked = sorted(labs, key=lambda l: -by[l]['agree_field']['raw'])
    slot_of = {l: ((k + 1) // 2) * (1 if k % 2 else -1) for k, l in enumerate(ranked)}      # 0, +1, -1, +2, -2 ... out from the middle
    angle = lambda l, key: AXIS + slot_of[l] * width(key) / (n - 1)

    def arrow(c, width=2.6, length=L):      # along +x from the origin; its group places and turns it
        return (f'<path d="M 0 0 H {length - 9}" stroke="{c}" stroke-width="{width}" stroke-linecap="round"/>'
                f'<path d="M {length} 0 L {length - 10} -5 L {length - 10} 5 z" fill="{c}"/>')

    def cloud(l, r=13, k=9):      # a lab's control wells: a few dots around its centre, the same dots in both panels
        rng = random.Random(lab_number(l))
        pts = [(rng.gauss(0, r * 0.55), rng.gauss(0, r * 0.55)) for _ in range(k)]
        return ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{colour[l]}"/>' for x, y in pts)

    # where each lab's controls sit as measured: its centre on 04's map (first two principal components), fitted into the panel
    rows = embedding(); cen = {}
    for l in labs:
        pts = [r for r in rows if r['lab'] == l]
        cen[l] = (sum(float(r['pc1']) for r in pts) / len(pts), sum(float(r['pc2']) for r in pts) / len(pts))
    xs, ys = [c[0] for c in cen.values()], [c[1] for c in cen.values()]
    fit = lambda v, lo, hi, a_, b_: a_ + (v - lo) / (hi - lo) * (b_ - a_)
    place = {l: (fit(cen[l][0], min(xs), max(xs), 44, pw - 92), fit(cen[l][1], min(ys), max(ys), y0 + h - 40, y0 + 78)) for l in labs}
    for _ in range(60):      # two labs that share a spot step apart, as the badges do on 04
        for i, l in enumerate(labs):
            for m in labs[i + 1:]:
                dx, dy = place[m][0] - place[l][0], place[m][1] - place[l][1]; d = max((dx * dx + dy * dy) ** 0.5, 0.1)
                if d < 40:
                    s_ = (40 - d) / 2
                    place[l] = (place[l][0] - dx / d * s_, place[l][1] - dy / d * s_); place[m] = (place[m][0] + dx / d * s_, place[m][1] + dy / d * s_)
    g = []
    head = lambda x, title: text(x, y0 - 16, title, T_TEXT, INK, weight=700)
    order = [l for l in labs if l != me] + [me]      # the one pink lab on top
    x2 = pw + 58; ox, oy = x2 + 150, y0 + 200; L2 = 150
    # left: as measured
    g.append(f'<rect x="0" y="{y0}" width="{pw}" height="{h}" fill="{PANEL}"/>' + head(0, 'as measured'))
    for k, l in enumerate(order):
        x, y = place[l]
        tip = (f'<g class="f" style="animation-delay:{0.9 + 0.04 * k:.2f}s" transform="rotate({angle(l, "raw"):.1f})">{arrow(ink(l))}</g>' if view else '')
        g.append(f'<g class="f" style="animation-delay:{0.4 + 0.05 * k:.2f}s" transform="translate({x:.1f},{y:.1f})">{cloud(l)}{tip}</g>')
    g.append(f'<path class="f" style="animation-delay:1.2s" d="M {pw + 14} {y0 + h / 2} h 30 m -10 -9 l 10 9 l -10 9" fill="none" stroke="{MUTE}" '
             f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    # right: aligned on controls
    g.append(f'<rect x="{x2}" y="{y0}" width="{pw}" height="{h}" fill="{PANEL}"/>' + head(x2, 'aligned on controls'))
    home = lambda l: (place[l][0] - (ox - x2), place[l][1] - oy)      # from its place in the left panel, drawn in this one
    if view == 0:      # each lab's controls slide from where they sat onto the one normal
        for l in order:
            dx, dy = home(l)
            # the wrapper holds the place (the normal); the group inside animates from its offset to no transform. A CSS transform
            # replaces an SVG transform attribute on the same element, so the two must not share one
            g.append(f'<g class="f" style="animation-delay:1.3s" transform="translate({ox},{oy})"><g class="dl-home" style="--dx:{dx:.0f}px; --dy:{dy:.0f}px;">{cloud(l)}</g></g>')
    else:              # the controls are home already; each lab's drug wells make the same move, then the arrow turns
        for l in order:
            g.append(f'<g transform="translate({ox},{oy})">{cloud(l)}</g>')
            g.append(f'<g class="f" style="animation-delay:3.2s" transform="translate({ox},{oy}) rotate({angle(l, "raw"):.1f})">'
                     f'<path d="M 34 0 H {L2 + 14}" stroke="{ink(l)}" stroke-width="1.6" stroke-dasharray="3 5" opacity=".6"/></g>')
        for l in order:
            dx, dy = home(l)
            g.append(f'<g class="f" style="animation-delay:1.3s" transform="translate({ox},{oy})"><g class="dl-home" style="--dx:{dx:.0f}px; --dy:{dy:.0f}px;">'
                     f'<g class="dl-turn" style="--a0:{angle(l, "raw"):.1f}deg; transform:rotate({angle(l, "field"):.1f}deg);">{arrow(ink(l), length=L2)}</g></g></g>')
    ring = 2.9 if view == 0 else 0.3
    g.append(f'<g class="pop" style="animation-delay:{ring}s"><circle cx="{ox}" cy="{oy}" r="26" fill="none" stroke="{GREEN}" stroke-width="4"/></g>'
             f'<g class="f" style="animation-delay:{ring}s">' + text(ox - 36, oy + 44, '&#8220;normal&#8221;', T_TEXT, INK2, 'end') + '</g>')
    # under the panels: what the marks are
    ly = y0 + h + 62
    shades = [colour[others[i]] for i in (0, len(others) // 2, len(others) - 1)]
    answer = (f'<g transform="translate(262,{ly - 8})">{arrow(GREEN, length=44)}</g>' + text(318, ly, 'its answer to a known drug', T_TEXT, INK2)) if view else ''
    g.append(f'<g class="f" style="animation-delay:0.8s">' + ''.join(f'<circle cx="{6 + 13 * j}" cy="{ly - 8}" r="5" fill="{c}"/>' for j, c in enumerate(shades))
             + text(48, ly, 'one lab&#8217;s controls', T_TEXT, INK2) + answer + '</g>')
    rx = 2 * pw + 58 + 34; rw = W - rx
    if view == 0:      # can a model still name the lab from its controls? two bars against chance
        named = e20['named']; chance = named['chance']; acc = named['balanced_accuracy']
        before, after = acc['as measured']['balanced_accuracy'], acc[FRAME]['balanced_accuracy']
        assert after < 0.15 and before > 0.99 and acc['control: training labels shuffled']['balanced_accuracy'] < chance + 0.01, 'e20: the lab named, then barely'
        X = lambda v: rx + v * (rw - 8)
        g.append(f'<g class="f" style="animation-delay:3.4s">' + text(rx, y0 - 16, 'a model names the lab', T_TEXT, INK, weight=700) + '</g>')
        for k, (word, v, fill, d) in enumerate((('as measured', before, GREY_BAR, 3.6), ('aligned', after, GREEN, 3.9))):
            yb = y0 + 40 + k * 100
            inside = v > 0.5
            g.append(f'<g class="f" style="animation-delay:{d}s">' + text(rx, yb, word, T_TEXT, INK2)
                     + f'<rect x="{rx}" y="{yb + 14}" width="{X(v) - rx:.1f}" height="34" rx="6" fill="{fill}"/>'
                     + text(X(v) - 10 if inside else X(v) + 10, yb + 40, f'{pct(v)}%', T_TEXT, INK, 'end' if inside else 'start', 700) + '</g>')
        # chance, as a tick through each bar and its label under the last: no line crosses the row labels
        cy = y0 + 40 + 100 + 82
        g.append(f'<g class="f" style="animation-delay:4.2s">' + ''.join(f'<path d="M {X(chance):.1f} {y0 + 46 + k * 100} V {y0 + 96 + k * 100}" stroke="{PINK}" stroke-width="3" stroke-dasharray="5 4"/>' for k in range(2))
                 + text(X(chance) - 4, cy, f'chance {pct(chance)}%', T_TEXT, PINK, 'start', 700) + '</g>')
        aria = (f'Left, as measured: {n} labs&#8217; control wells sit in {n} places. Right, aligned on controls alone: every lab&#8217;s controls are moved onto one normal. '
                f'A model that names the lab from its control wells is right {pct(before)}% of the time as measured and {pct(after)}% aligned, against {pct(chance)}% by chance.')
    else:              # the lift on a lab the model never saw, then one dot per held-out lab
        lr = e21['all compounds']['name the compound']['logistic regression']
        lift = lr['lift_over_as_measured']; per = lr['by_held_out_lab']
        d = {l: v[FRAME] - v['as measured'] for l, v in per.items()}
        assert lift['ci95'][0] > 0 and all(v > 0 for v in d.values()) and lift['labs_higher'] == f'{len(d)} of {len(d)}', 'e21: higher in every held-out lab'
        assert e21['all compounds']['name the compound']['control: training labels shuffled']['auc'] < 0.51, 'e21: the shuffled control sits at chance'
        g.append(f'<g class="pop" style="animation-delay:4.4s">' + text(rx, y0 + 46, f'+{lift["mean"] * 100:.1f}', T_HERO, G_TEXT, weight=700, extra='letter-spacing="-3"') + '</g>')
        g.append(f'<g class="f" style="animation-delay:4.6s">' + text(rx, y0 + 86, 'AUC points, naming the drug', T_TEXT, INK) + text(rx, y0 + 114, 'in a lab it never saw', T_TEXT, INK2) + '</g>')
        # one dot per held-out lab on a line from no change: every dot sits right of it
        sy = y0 + 196; top = max(d.values()); X = lambda v: rx + 8 + v / top * (rw - 30)
        dots_ = ''.join(f'<circle cx="{X(v):.1f}" cy="{sy + (9 if k % 2 else -9)}" r="{7 if l == me else 6}" fill="{PINK if l == me else GREEN}"/>'
                        for k, (l, v) in enumerate(sorted(d.items(), key=lambda kv: kv[1])))
        g.append(f'<g class="f" style="animation-delay:4.9s"><path d="M {rx + 8} {sy - 26} V {sy + 26}" stroke="{MUTE}" stroke-width="2.5"/>' + dots_
                 + text(rx + 8, sy + 56, '0', T_TEXT, MUTE, 'middle') + text(rx + 30, sy + 56, 'each lab, one dot', T_TEXT, INK2) + '</g>')
        aria = (f'The same move applied to each lab&#8217;s drug wells: the labs&#8217; answers to the same known drugs line up a little more. '
                f'A model trained on ten labs names the drug in the eleventh with an AUC of {lr["auc"]["as measured"]:.3f} as measured and {lr["auc"][FRAME]:.3f} aligned, '
                f'{lift["mean"] * 100:.1f} points higher, higher in {lift["labs_higher"]} labs held out.')
    return svg(W, HH, g, fit=True, aria=aria)


def curve(e20, ax):
    """06c's second panel (results/e20, curve): agreement on the same known drugs in the field's frame, against the number of labs
    the frame is learned from, as a gain over as measured (the flat line, in the same ten-lab space). Mean and 10th to 90th
    percentile over draws of which labs: it rises over the first few labs and is flat after, and the band narrows."""
    c = e20['curve']; flat = c['flat_lines_in_the_ten_lab_space']['as measured']['agree']
    by = c['by_reference_labs']; ms = sorted(int(k) for k in by)
    gain = lambda v: (v / flat - 1) * 100
    f = {m: by[str(m)][FRAME]['agree'] for m in ms}
    assert gain(f[ms[-1]]['mean']) > gain(f[ms[0]]['mean']) > 0, 'e20: aligned beats as measured from one lab, and more labs help'
    g = ax.frame(range(0, 7, 2), [(1, '1'), (5, '5'), (10, '10')], '', 'labs on the map', fmt=lambda v: f'{v:g}%', room=True)
    band = [(ax.X(m), ax.Y(gain(f[m]['p90']))) for m in ms] + [(ax.X(m), ax.Y(gain(f[m]['p10']))) for m in reversed(ms)]
    line = ' L '.join(f'{ax.X(m):.1f} {ax.Y(gain(f[m]["mean"])):.1f}' for m in ms)
    g.append(f'<g class="f" style="animation-delay:5.6s"><path d="M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in band) + f' z" fill="{GREEN}" opacity=".2"/>'
             f'<path d="M {line}" fill="none" stroke="{GREEN}" stroke-width="3"/>'
             + ''.join(f'<circle cx="{ax.X(m):.1f}" cy="{ax.Y(gain(f[m]["mean"])):.1f}" r="5" fill="{GREEN}"/>' for m in ms) + '</g>')
    g.append(f'<path d="M {ax.x0} {ax.Y(0):.1f} H {ax.x0 + ax.w}" stroke="{INK2}" stroke-width="2.5" stroke-dasharray="6 6"/>'
             + text(ax.x0 + ax.w - 6, ax.Y(0) - 10, 'as measured', T_TEXT, INK2, 'end'))
    g.append(text(ax.x0 - 66, ax.y0 - 40, 'same drug, agreement gained', T_TEXT, INK, weight=700))
    return g


def build_density():
    """06, three views since 5 Dec 2026. 06a: controls alone align the labs, and the lab can no longer be told (results/e20). 06b:
    the same move lets every lab read its known drugs more clearly, in a lab a model never saw (results/e12, e21). 06c: every lab
    that joins sharpens "normal" for everyone (results/e13), and the gain on the same drugs sets in over the first few labs (e20)."""
    e13 = results('e13-baseline-density.json'); e20 = results('e20-alignment-by-labs.json'); e21 = results('e21-auc-lift.json')
    ref = e13['field_reference_by_labs']; ms = sorted(int(k) for k in ref)
    a, b = ref[str(ms[0])]['mean'], ref[str(ms[-1])]['mean']
    from slide09 import PARTNERS
    gtm = [('lab', f'{PARTNERS} partner labs join', '(A21)'), ('certificate', 'screening labs subscribe', '(A22)'),
           ('ai-reads', 'AI teams subscribe by API', '(A15)')]
    go = f'<span aria-hidden="true" style="{SANS} font-size:{T_TEXT}px; color:{INK2};">{arrow("e")}</span>'
    q = chr(34)
    strip = (f'<div class="r pdf" style="animation-delay:3.4s; display:flex; align-items:center; justify-content:space-between; gap:10px; padding:10px 0 2px; border-top:1px solid #e4e8e9; white-space:nowrap;">'
             f'<span style="{MONO} font-size:{T_TEXT}px; letter-spacing:0.08em; text-transform:uppercase; color:{INK2};">go-to-market</span>'
             + go.join(f'<span style="display:inline-flex; align-items:center; gap:8px;">{icon(ic, INK2, 26)}<span style="{SANS} font-size:22px; color:{INK};">{what}</span>'
                          f'{pdf(f"<span style={q}{MONO} font-size:12px; color:{MUTE};{q}>{ref}</span>")}</span>' for ic, what, ref in gtm)
             + '</div>')
    chart = density_chart(e13, wide=True, beside=lambda ax: curve(e20, ax))
    # decentralization stays on stage: the line that sat in the plot's corner, now on the card under both panels
    own = (f'<div class="f" style="animation-delay:2.6s; display:flex; justify-content:flex-end; align-items:center; gap:10px; padding-top:4px; {SANS} font-size:{T_TEXT}px; '
           f'font-weight:700; color:{INK};">{icon("lock", INK, 26)}<span>Labs own their data, earn a share.</span></div>')
    inner = (f'<div class="r fig" style="animation-delay:0.2s; position:absolute; left:56px; top:{FIG_TOP}px; width:1168px; height:{FIG_H}px; {CARD_ON_DARK} '
             f'padding:10px 18px 12px; display:flex; flex-direction:column; overflow:hidden;"><div style="flex:1; min-height:0; display:flex; align-items:center;">{chart}</div>{own}{strip}</div>')
    rsl3 = results('e16-same-perturbation.json')['RSL3']['same_dose_only']      # 5 Nov: the payoff's number, from the deck's own A9
    c20 = e20['curve']; f1, f10 = (c20['by_reference_labs'][k][FRAME]['agree'] for k in ('1', '10')); flat20 = c20['flat_lines_in_the_ten_lab_space']
    foot = (f'{fig("5c")} left, error: distance between two maps from different labs, in within-plate spreads; dot: mean of 400 draws, bar: 10th to 90th percentile, ring: as wide as the error; '
            f'measured to five labs ({a:.1f} with one, {b:.1f} with five), dashed beyond; {e13["n_plates"]:,} plates; results/e13. Right: agreement on the same known drugs in the field&#8217;s frame '
            f'learned from 1 to 10 labs, as a gain over as measured ({flat20["as measured"]["agree"]:.3f}; own controls {flat20["own controls"]["agree"]:.3f}): {f1["mean"]:.3f} with one lab, '
            f'{f10["mean"]:.3f} with ten, higher in {c20["batches_higher_with_all_labs_than_with_one"]["agree"]} batches; line: mean, band: 10th to 90th percentile over which labs, '
            f'{c20["n_batches"]} batches; it rises over the first few labs and is flat after; margin over the wrong compound is no higher past two labs; results/e20. JUMP [7]; '
            f'why: RSL3 at {rsl3["dose_um"]:g} &#181;M agrees {rsl3["compared"]["own_lab"]["RSL3"]:.2f} inside a lab, {rsl3["compared"]["other_labs"]["RSL3"]:.2f} across (A9, e16)')
    five = ['zero', 'one', 'two', 'three', 'four', 'five', 'six'][ms[-1]]      # the most labs a reference was built from
    # the comparison as a percent, not two raw values: each mean has a wide 10th-to-90th range (in the legend), and a fall reads at once
    title = (f'Every lab that joins sharpens &#8220;normal&#8221;:<br><span style="color:{D_GREEN};">error falls {-percent_change(a, b)}% from one lab to {five}.</span>')
    # 06a and 06b, the bridge: the finding with its number in the headline, the mechanism in the card, the rest in the legend
    e12 = results('e12-field-normalization.json'); a12 = e12['every_batch']['agree_field']
    named = e20['named']; acc = {k: v['balanced_accuracy'] for k, v in named['balanced_accuracy'].items()}
    nm = e21['all compounds']['name the compound']
    lr, nc, shuf = nm['logistic regression'], nm['nearest centroid'], nm['control: training labels shuffled']
    pairs = e21['all compounds']['same or different']['cosine of two wells']
    n_labs = e21['n_labs']
    title0 = (f'Aligned on controls alone, labs look alike:<br><span style="color:{D_GREEN};">a model names the lab {pct(acc[FRAME])}% of the time, '
              f'not {pct(acc["as measured"])}%.</span>')
    title1 = f'So every lab reads its actives more clearly:<br><span style="color:{D_GREEN};">a model names each drug better in all {n_labs} labs.</span>'
    card = lambda body: (f'<div class="r fig" style="animation-delay:0.2s; position:absolute; left:56px; top:{FIG_TOP}px; width:1168px; height:{FIG_H}px; {CARD_ON_DARK} '
                         f'padding:10px 18px; display:flex; align-items:center; overflow:hidden;">{body}</div>')
    ci = lambda x: f'{x["mean"] * 100:+.1f} ({x["ci95"][0] * 100:+.1f} to {x["ci95"][1] * 100:+.1f})'
    foot0 = (f'{fig("5a")} the move is learned on DMSO control wells only: a batch&#8217;s controls are moved onto the controls of the other ten labs (mean and covariance, '
             f'{e12["k"]} components, shrinkage {e12["shrink"]:g}). Bars: e1&#8217;s classifier names the lab from {named["n_wells"]:,} DMSO wells the move never saw '
             f'({named["n_plates"]:,} plates, whole plates held out {named["folds"]} ways, balanced accuracy): as measured {acc["as measured"] * 100:.1f}%, '
             f'plate&#8217;s DMSO mean removed {acc[PLATE] * 100:.1f}%, own controls {acc["own controls"] * 100:.1f}%, aligned {acc[FRAME] * 100:.1f}%; '
             f'chance {named["chance"] * 100:.1f}%, shuffled labels {acc["control: training labels shuffled"] * 100:.1f}%. The centre aligns, the spread does not: given each component&#8217;s '
             f'square too, the same classifier names the lab {acc["control: " + FRAME + ", squares added"] * 100:.1f}% of the time. Places: lab centres on 04&#8217;s map, for the eye. '
             f'JUMP [7]; results/e20, e1')
    foot1 = (f'{fig("5b")} the same move, applied to each batch&#8217;s treated wells; actives here are the {len(e12["compounds"])} known positive controls. Number: a model trained on '
             f'{n_labs - 1} labs names the compound in the held-out lab, one-vs-rest ROC AUC, logistic regression: {lr["auc"]["as measured"]:.3f} as measured, '
             f'{lr["auc"]["own controls"]:.3f} own controls, {lr["auc"][FRAME]:.3f} aligned; lift {ci(lr["lift_over_as_measured"])} points (95%, bootstrap over labs), higher in '
             f'{lr["lift_over_as_measured"]["labs_higher"]} labs; over own controls {ci(lr["lift_over_own_controls"])}; nearest centroid {ci(nc["lift_over_as_measured"])}; '
             f'same or different, two wells {ci(pairs["lift_over_as_measured"])}; shuffled labels {shuf["auc"]:.3f}; {lr["labs_at_0.99_or_more_in_every_arm"]} labs at 0.99 or more in every arm; '
             f'the lift does not grow with more training labs. Dots: the lift in each held-out lab. Arrows: one per lab, in one even fan whose mean angle between two arrows is the angle whose '
             f'cosine is the agreement, {a12["raw"]:.3f} as measured, {a12["field"]:.3f} aligned (+{GAIN(a12)}%), higher in {ratio(a12["field_better_in"], "batches")}; '
             f'faint lines: before. JUMP [7]; results/e21, e12')
    body, steps = views('06', ('The alignment', 'The actives', 'The standard'), (title0, title1, title),
                        (card(bridge(e12, 0, e20, e21)), card(bridge(e12, 1, e20, e21)), inner), (foot0, foot1, foot))
    return CSS3, body, steps


def revenue():
    """07 (17 Nov, pitch minimum: "use minimum necessary compelling science and figures"): one panel, who pays. Every likely buyer
    (A22's base case) as one bar split by stream, a tenth bracketed in pink as the five-year target, the labs that give data above the
    payers, then each stream's price and total. The five-year path (26 Oct's left panel) is drawn on board A22 from the same helper,
    appendix.plan(). Sized 1:1 in px."""
    from appendix import plan
    streams, total, tenth, path, rate, money = plan()
    W, H = 1120, 392
    g = []
    rx, rw, by, bh = 0, W, 48, 44
    mid = 520                                                       # the price column
    g.append(text(rx, 24, 'who pays, every likely buyer', T_TEXT, INK, weight=700))      # 17 Nov night (review fix 4, Kat: "Yes, both"): "base case" (of three: low $9.7M, high $523M, A22) is in the headline, said once
    g.append(text(rx + rw, 24, 'revenue a year', T_TEXT, INK2, 'end'))      # 17 Nov (Kat: "'about x million' what?"): the totals column says what it counts
    x = rx
    for k, (who, v, price, c) in enumerate(streams):
        w = v / 1000 / total * rw
        g.append(f'<rect class="f" style="animation-delay:{0.3 + 0.2 * k:.2f}s" x="{x:.1f}" y="{by}" width="{w:.1f}" height="{bh}" fill="{c}"/>')
        x += w
    tw = rw / 10
    g.append(f'<g class="f" style="animation-delay:1.6s"><path d="M {rx + 1.5} {by + bh + 8} V {by + bh + 16} H {rx + tw:.1f} V {by + bh + 8}" fill="none" stroke="{PINK}" stroke-width="3"/>'
             + text(rx, by + bh + 46, f'a tenth, the five-year target: {money(tenth)}/year', T_TEXT, PINK, weight=700) + '</g>')
    # 5 Nov (Kat: "include early partners, data contributors get free access?"): the labs that give data, a row above the payers with
    # an open swatch, outside the bar, so the $84M and the bar stay the buyers'; a hairline parts givers from payers
    gy = 176
    g.append(f'<g class="f" style="animation-delay:0.4s"><rect x="{rx + 1.5}" y="{gy - 15.5}" width="13" height="17" rx="3" fill="none" stroke="{GREEN}" stroke-width="3"/>'
             + text(rx + 26, gy, 'data contributors', T_TEXT, INK) + text(rx + mid, gy, 'free access', T_TEXT, INK2)
             + text(rx + rw, gy, '$0', T_TEXT, INK, 'end') + f'<path d="M {rx} {gy + 20} H {rx + rw}" stroke="{GRID}" stroke-width="1.5"/></g>')
    for k, (who, v, price, c) in enumerate(streams):
        y = 228 + k * 38      # 9 Nov (Kat: "odd drift in the structure"): one row step; 17 Nov night: five payer rows, the last on the card's baseline, 380
        g.append(f'<g class="f" style="animation-delay:{0.5 + 0.2 * k:.2f}s"><rect x="{rx}" y="{y - 17}" width="16" height="20" rx="3" fill="{c}"/>'
                 + text(rx + 26, y, who, T_TEXT, INK) + text(rx + mid, y, price, T_TEXT, INK2)
                 + text(rx + rw, y, f'${v / 1000:g}M', T_TEXT, INK, 'end') + '</g>')      # the market's own figures: $3.75M, $1M
    # 17 Nov night (review fix 4, Kat: "Yes, both"): the talk says AI teams pay the most, by API (A15); the base case prices no API use, so their row
    # says so: a dashed swatch, no share of the bar, "not priced yet"
    y = 228 + len(streams) * 38
    g.append(f'<g class="f" style="animation-delay:{0.5 + 0.2 * len(streams):.2f}s"><rect x="{rx + 1.5}" y="{y - 15.5}" width="13" height="17" rx="3" fill="none" stroke="{MUTE}" stroke-width="2.5" stroke-dasharray="4 3"/>'
             + text(rx + 26, y, 'AI teams', T_TEXT, INK) + text(rx + mid, y, 'by API', T_TEXT, INK2) + text(rx + rw, y, 'not priced yet', T_TEXT, INK2, 'end') + '</g>')
    aria = (f'Every likely buyer, the base case, ${total:.0f}M a year in revenue: ' + ', '.join(f'{w} ${v / 1000:g}M at {p}' for w, v, p, _ in streams)
            + f'; data contributors join free; a tenth, {money(tenth)} a year, is the five-year target.')
    chart = svg(W, H, g, fit=True, aria=aria)
    return (f'<div class="r fig" style="animation-delay:0.2s; position:absolute; left:56px; top:{FIG_TOP}px; width:1168px; height:{FIG_H}px; {CARD_ON_DARK} '
            f'padding:16px 24px 12px; display:flex; align-items:center;">{chart}</div>')


def build_economy():
    """07: what cell data is worth, and why it does not pool across labs today (figures/worth.py, EU-OPENSCREEN [13]); why now."""
    from appendix import MARKET
    lo = (MARKET['organisations screening a few lines deep'][0] * MARKET['lines each runs per quarter'][0] * MARKET['price per line per quarter, $k'][0] * 4
          + MARKET['organisations screening panels of hundreds to thousands of lines'][0] * MARKET['site licence per year, $k'][0]
          + MARKET['companies buying cell data they did not make'][0] * MARKET['purchased datasets each places on the map per year'][0] * MARKET['price per dataset membership, $k'][0]
          + MARKET['benchmark partners'][0] * MARKET['membership per partner per year, $k'][0])
    foot = (f'{fig(6)} base case of A22: every count and price an assumption; low case ${lo / 1000:.1f}M/year; self-sustaining is the five-year target, a tenth of the base case, running costs at that size not costed yet; data contributors join free and are the map, not the revenue; '
            f'AI usage by API not priced; beyond the base case, AI cell data is a $1.8B push [12] and irreproducible research costs $28B/year [6]')      # 5 Nov: two lines, clear of the card (the pointers to 02 and 06 went)
    from appendix import plan
    _, total, tenth, _, _, money = plan()
    # 17 Nov (Kat: "'about x million' what? should be clear in title. revenue"): a money title says what its number is; both figures from plan()
    h2 = f'Every likely buyer, base case: {money(total)}/year in revenue.<br><span style="color:{D_GREEN};">Self-sustaining at a tenth: {money(tenth)}/year.</span>'      # 26 Oct: the market, then the goal, with its number; 17 Nov (Kat: "Nonprofit FRO"): the goal is to pay its own way
    stage = ''
    return CSS, one_view('07', 'The market', h2, revenue(), foot, 1168, stage=stage), None      # 26 Oct: no side column


def build():
    """Kept for reference: the two views as one slide, as it ran until 26 Oct."""
    return build_density()
