"""Two figures, drawn from the results files of e20 and e21: nothing on them is typed by hand.

  results/e20-alignment-by-labs.svg   can the lab still be named; agreement and margin against
                                      the number of labs in the reference
  results/e21-auc-lift.svg            AUC by arm and its lift against the number of training labs

One column, 480 units wide, so the type stays readable at phone width. Grey is as measured,
pink is the lab on its own controls, green is the field's frame, in both figures.

Usage:  python analysis/lift_figures.py
Needs:  results/e20-alignment-by-labs.json, results/e21-auc-lift.json
"""
import json
from pathlib import Path

R = Path('results')
INK, MUTED, HAIR, GREEN, PINK = '#14171a', '#666e72', '#dfe3e5', '#0f8f6c', '#be1e74'
CONTROL = '#b3b9bc'      # a step of the grey between muted and hairline, for control rows
FONT = "Archivo, 'Helvetica Neue', Helvetica, Arial, sans-serif"
W, LEFT, RIGHT = 480, 58, 14          # one column; the plot area sits between LEFT and W - RIGHT
FRAME = "field's frame"


def text(x, y, s, size=13, fill=INK, anchor='start', weight=400, rotate=None):
    turn = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ''
    s = s.replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{turn}>{s}</text>'


def nice_ticks(low, high, about=4):
    """Round tick values (1, 2 or 5 times a power of ten) covering low to high."""
    span = (high - low) or 1.0
    raw = span / about
    power = 10 ** len(str(int(1 / raw))) if raw < 1 else 1
    step = min((s for s in (1, 2, 5, 10, 20, 50) if s / power >= raw), default=50) / power
    first = int(low / step) * step
    if first > low:
        first -= step
    ticks = [round(first + i * step, 10) for i in range(int((high - first) / step) + 2)]
    return [t for t in ticks if t <= high + step * 0.999], step


class Panel:
    """A plot area with a y axis on round numbers and an x axis of whole numbers of labs."""

    def __init__(self, top, height, xs, y_low, y_high, y_title, y_note, x_title=None):
        self.top, self.h, self.xs = top, height, xs
        self.ticks, step = nice_ticks(y_low, y_high)
        self.y0, self.y1 = self.ticks[0], self.ticks[-1]
        self.digits = max(0, len(str(step).rstrip('0').split('.')[-1])) if step < 1 else 0
        self.out = [text(LEFT - 44, top - 32, y_title, 13, INK, weight=600), text(LEFT - 44, top - 16, y_note, 12, MUTED)]
        for t in self.ticks:
            self.out.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{self.y(t):.1f}" y2="{self.y(t):.1f}" stroke="{HAIR}" stroke-width="1"/>')
            self.out.append(text(LEFT - 8, self.y(t) + 4, f'{t:.{self.digits}f}', 12, MUTED, 'end'))
        self.out.append(f'<line x1="{LEFT}" x2="{LEFT}" y1="{top}" y2="{top + height}" stroke="{INK}" stroke-width="1.4"/>')
        self.out.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{top + height}" y2="{top + height}" stroke="{INK}" stroke-width="1.4"/>')
        for x in xs:
            self.out.append(f'<line x1="{self.x(x):.1f}" x2="{self.x(x):.1f}" y1="{top + height}" y2="{top + height + 5}" stroke="{INK}" stroke-width="1.4"/>')
            self.out.append(text(self.x(x), top + height + 19, str(x), 12, MUTED, 'middle'))
        if x_title:
            self.out.append(text((LEFT + W - RIGHT) / 2, top + height + 38, x_title, 13, INK, 'middle'))

    def x(self, v):
        return LEFT + 16 + (v - self.xs[0]) / (self.xs[-1] - self.xs[0]) * (W - RIGHT - LEFT - 32)

    def y(self, v):
        return self.top + self.h - (v - self.y0) / (self.y1 - self.y0) * self.h

    def band(self, xs, low, high, colour):
        pts = [f'{self.x(a):.1f},{self.y(b):.1f}' for a, b in zip(xs, high)] + [f'{self.x(a):.1f},{self.y(b):.1f}' for a, b in zip(xs[::-1], low[::-1])]
        self.out.append(f'<polygon points="{" ".join(pts)}" fill="{colour}" fill-opacity="0.16"/>')

    def line(self, xs, ys, colour, width=2.2, dash=None, dots=True):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        pts = ' '.join(f'{self.x(a):.1f},{self.y(b):.1f}' for a, b in zip(xs, ys))
        self.out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{d}/>')
        if dots:
            self.out += [f'<circle cx="{self.x(a):.1f}" cy="{self.y(b):.1f}" r="3.2" fill="{colour}"/>' for a, b in zip(xs, ys)]

    def flat(self, value, colour, dash=None):
        self.line([self.xs[0], self.xs[-1]], [value, value], colour, 1.8, dash, dots=False)

    def marks(self, xs, ys, shape):
        for a, b in zip(xs, ys):
            cx, cy = self.x(a), self.y(b)
            self.out.append(f'<rect x="{cx - 4:.1f}" y="{cy - 4:.1f}" width="8" height="8" fill="#fff" stroke="{MUTED}" stroke-width="1.4"/>' if shape == 'square' else
                            f'<path d="M{cx - 4:.1f} {cy - 4:.1f} l8 8 m0 -8 l-8 8" stroke="{MUTED}" stroke-width="1.6" fill="none" stroke-linecap="round"/>')


def key(y, entries):
    """One row of the key: each entry drawn as its mark, then a word or two."""
    out, x = [], LEFT - 44
    for kind, colour, label in entries:
        if kind == 'line':
            out.append(f'<line x1="{x}" x2="{x + 22}" y1="{y - 4}" y2="{y - 4}" stroke="{colour}" stroke-width="2.2" stroke-linecap="round"/>')
        elif kind == 'dash':
            out.append(f'<line x1="{x}" x2="{x + 22}" y1="{y - 4}" y2="{y - 4}" stroke="{colour}" stroke-width="1.8" stroke-dasharray="2 4" stroke-linecap="round"/>')
        elif kind == 'band':
            out.append(f'<rect x="{x}" y="{y - 10}" width="22" height="12" fill="{colour}" fill-opacity="0.16"/>')
        elif kind == 'square':
            out.append(f'<rect x="{x + 7}" y="{y - 8}" width="8" height="8" fill="#fff" stroke="{colour}" stroke-width="1.4"/>')
        elif kind == 'cross':
            out.append(f'<path d="M{x + 7} {y - 8} l8 8 m0 -8 l-8 8" stroke="{colour}" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
        elif kind == 'bar':
            out.append(f'<rect x="{x}" y="{y - 10}" width="22" height="12" rx="2" fill="{colour}"/>')
        out.append(text(x + 28, y, label, 12, INK))
        x += 28 + 6.3 * len(label) + 18
    return out


def head_height(lines):
    return 44 + 16 * len(lines)


def page(height, parts, title, lines):
    head = [text(LEFT - 44, 24, title, 15, INK, weight=600)] + [text(LEFT - 44, 44 + 16 * i, l, 12, MUTED) for i, l in enumerate(lines)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" font-family="{FONT}" role="img">'
            f'<title>{title}</title><rect width="{W}" height="{height}" fill="#fff"/>' + ''.join(head + parts) + '</svg>')


def wrap(s, width=74):
    out, line = [], ''
    for word in s.split():
        if len(line) + len(word) + 1 > width:
            out.append(line); line = word
        else:
            line = f'{line} {word}'.strip()
    return out + [line]


# ---------------------------------------------------------------- e20

def e20_figure(r):
    N, C, S = r['named'], r['curve'], r['settings']
    acc = N['balanced_accuracy']
    rows = [('as measured', MUTED), ("plate's DMSO mean removed", MUTED), ('own controls', PINK), (FRAME, GREEN),
            ("control: field's frame, squares added", CONTROL), ('control: training labels shuffled', CONTROL)]
    by = C['by_reference_labs']
    ms = [int(m) for m in by]
    g = C['gain_from_one_lab_to_all']
    a1, a10 = by[str(ms[0])][FRAME]['agree']['mean'], by[str(ms[-1])][FRAME]['agree']['mean']
    title = f"Aligned on DMSO wells alone: lab named {acc['as measured']['balanced_accuracy']:.1%} to {acc[FRAME]['balanced_accuracy']:.1%}"
    lines = wrap(f"Agreement between labs on positive controls goes from {a1:.3f} with one lab in the reference to {a10:.3f} with all "
                 f"{ms[-1]} ({g['agree']:+.3f}; margin {g['margin']:+.3f}). {N['n_wells']:,} DMSO wells, {N['n_labs']} labs; {C['n_batches']} batches, "
                 f"{len(S['compounds'])} compounds; {S['draws_per_m']} sets of reference labs per judged lab. JUMP cpg0016.")
    parts, top = [], head_height(lines) + 52
    parts += [text(LEFT - 44, top - 26, 'Lab named from DMSO wells (balanced accuracy)', 13, INK, weight=600),
              text(LEFT - 44, top - 10, f"lower = the lab is harder to name; chance = {N['chance']:.0%}", 12, MUTED)]
    x0, x1 = 196, W - RIGHT - 52
    for i, (name, colour) in enumerate(rows):
        y, v = top + 8 + i * 24, acc[name]['balanced_accuracy']
        parts += [text(x0 - 8, y + 12, name.replace('control: ', '').replace("plate's DMSO mean removed", 'plate mean removed'), 12, INK, 'end'),
                  f'<path d="M{x0} {y} h{max((x1 - x0) * v - 3, 0):.1f} a3 3 0 0 1 3 3 v10 a3 3 0 0 1 -3 3 h-{max((x1 - x0) * v - 3, 0):.1f} z" fill="{colour}"/>',
                  text(W - RIGHT, y + 12, f'{v:.1%}', 12, INK, 'end')]
    foot = top + 8 + len(rows) * 24
    chance = x0 + (x1 - x0) * N['chance']
    parts += [f'<line x1="{x0}" x2="{x0}" y1="{top}" y2="{foot}" stroke="{INK}" stroke-width="1.4"/>',
              f'<line x1="{chance:.1f}" x2="{chance:.1f}" y1="{top}" y2="{foot}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 3"/>',
              text(chance, foot + 14, 'chance', 12, MUTED, 'middle')]

    flat = C['flat_lines_in_the_ten_lab_space']
    top = foot + 92
    for measure, y_title in (('agree', 'Agreement with other labs (cosine)'), ('margin', 'Margin over the wrong compound')):
        f = [by[str(m)][FRAME][measure] for m in ms]
        same = [by[str(m)]['as measured, same space'][measure]['mean'] for m in ms]
        mixed = [(m, by[str(m)]['control: labs dissolved'][measure]['mean']) for m in ms if 'control: labs dissolved' in by[str(m)]]
        wrong = C['control_wrong_controls'][measure]['mean']
        values = [v['p10'] for v in f] + [v['p90'] for v in f] + same + [v for _, v in mixed] + [wrong, flat['as measured'][measure], flat['own controls'][measure]]
        p = Panel(top, 190, ms, min(values), max(values), y_title, 'higher = better; 1 = the same answer', 'labs in the reference')
        p.band(ms, [v['p10'] for v in f], [v['p90'] for v in f], GREEN)
        p.flat(flat['as measured'][measure], MUTED)
        p.flat(flat['own controls'][measure], PINK)
        p.line(ms, same, MUTED, 1.8, '2 4', dots=False)
        p.marks([m for m, _ in mixed], [v for _, v in mixed], 'square')
        p.marks([ms[-1]], [wrong], 'cross')
        p.line(ms, [v['mean'] for v in f], GREEN)
        parts += p.out
        top += 190 + 104
    y = top - 104 + 62
    parts += key(y, [('line', GREEN, FRAME), ('band', GREEN, '10th to 90th percentile')])
    parts += key(y + 20, [('line', PINK, 'own controls'), ('line', MUTED, 'as measured'), ('dash', MUTED, 'as measured, m-lab space')])
    parts += key(y + 40, [('square', MUTED, 'control: labs dissolved'), ('cross', MUTED, "control: another lab's DMSO")])
    return page(y + 56, parts, title, lines)


# ---------------------------------------------------------------- e21

def e21_figure(r, form, model):
    S = r['settings']
    curve = r[form]['name the compound'][model]['by_training_labs']
    pairs = r[form]['same or different']['cosine of two wells']
    ms = [int(m) for m in curve]
    top_m = curve[str(ms[-1])]
    a, o, b = top_m['lift_over_as_measured'], top_m['lift_over_own_controls'], pairs['lift_over_as_measured']
    other = r[form]['name the compound']['nearest centroid']['lift_over_as_measured']
    reads = lambda v: 'a lift' if v['ci95'][0] > 0 else 'a loss' if v['ci95'][1] < 0 else 'no difference'
    span = lambda v: f"{v['mean']:+.4f} ({v['ci95'][0]:+.4f} to {v['ci95'][1]:+.4f})"
    title = f"Field's frame on a lab the model never saw: {reads(a)}"
    lines = wrap(f"{form[0].upper() + form[1:]}; {r['n_labs']} labs, each held out in turn; {r['n_wells']:,} wells. With {ms[-1]} training labs the frame "
                 f"gives {span(a)} AUC over as measured and {span(o)} over own controls. Nearest centroid: {span(other)}. "
                 f"Same or different compound for two wells: {span(b)}. "
                 f"{S['draws_per_m']} sets of training labs per held-out lab. JUMP cpg0016.")
    colours = {'as measured': MUTED, 'own controls': PINK, FRAME: GREEN}
    auc = {arm: [curve[str(m)]['auc'][arm] for m in ms] for arm in colours}
    parts, top = [], head_height(lines) + 58
    p = Panel(top, 180, ms, min(min(v) for v in auc.values()), max(max(v) for v in auc.values()),
              f'Naming the compound from one well ({model}, ROC AUC)', 'higher = better; 0.5 = chance, 1 = always right', 'labs the model trains on')
    for arm, colour in colours.items():
        p.line(ms, auc[arm], colour)
    parts += p.out + key(top + 180 + 62, [('line', MUTED, 'as measured'), ('line', PINK, 'own controls'), ('line', GREEN, FRAME)])
    top += 180 + 62 + 76
    lift = {k: [curve[str(m)][k] for m in ms] for k in ('lift_over_as_measured', 'lift_over_own_controls')}
    values = [v for k in lift for point in lift[k] for v in point['ci95']] + [0.0]
    p = Panel(top, 180, ms, min(values), max(values), "Lift from the field's frame (delta AUC)", 'above 0 = the frame helps; band = 95% over held-out labs',
              'labs the model trains on')
    p.flat(0.0, INK)
    for k, colour in (('lift_over_as_measured', MUTED), ('lift_over_own_controls', PINK)):
        p.band(ms, [point['ci95'][0] for point in lift[k]], [point['ci95'][1] for point in lift[k]], colour)
        p.line(ms, [point['mean'] for point in lift[k]], colour)
    y = top + 180 + 62
    parts += p.out + key(y, [('line', MUTED, 'frame minus as measured'), ('line', PINK, 'frame minus own controls')])
    return page(y + 20, parts, title, lines)


def main():
    e20 = json.load(open(R / 'e20-alignment-by-labs.json'))
    (R / 'e20-alignment-by-labs.svg').write_text(e20_figure(e20))
    e21 = json.load(open(R / 'e21-auc-lift.json'))
    (R / 'e21-auc-lift.svg').write_text(e21_figure(e21, 'all compounds', 'logistic regression'))      # the task as first stated


if __name__ == '__main__':
    main()
