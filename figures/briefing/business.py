"""The screening comparison and proposed 18-month timeline, slides 08 and 09."""
import ast
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
INK, TEXT, GREEN, PINK = '#14171a', '#454c50', '#0c7559', '#be1e74'
SANS = "font-family:Archivo,'Helvetica Neue',Helvetica,sans-serif;"
MONO = "font-family:'IBM Plex Mono',Menlo,monospace;"


def _constants(filename, *names):
    """Read the native matrix and budget without importing the slide builders."""
    module = ast.parse((ROOT / 'figures' / filename).read_text())
    return {s.targets[0].id: ast.literal_eval(s.value) for s in module.body if isinstance(s, ast.Assign)
            and getattr(s.targets[0], 'id', None) in names}


def _matrix():
    rows = _constants('slide08.py', 'SCREEN')['SCREEN']
    columns = ('Cell line<br>identity', 'Mycoplasma<br>status', 'Plate<br>controls',
               'Image<br>analysis', 'Reference<br>data', 'Cross-lab<br>drift over time')
    check = (f'<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="{GREEN}" '
             'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" role="img" '
             'aria-label="Yes" style="vertical-align:middle;"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')
    matrix = [f'<table aria-label="Selected uses of screening tools and reference data" '
              f'style="position:absolute;left:56px;top:162px;width:1168px;text-align:center;'
              f'table-layout:fixed;border-spacing:0;{SANS}font-size:22px;color:{INK};"><colgroup>',
              ''.join(f'<col style="width:{w}px">' for w in (398, 111, 150, 109, 112, 125, 163)),
              '</colgroup><thead><tr>']
    for i, label in enumerate(('Method or resource', *columns)):
        align = 'left' if not i else 'center'
        weight, color = (700, GREEN) if i == len(columns) else (400, TEXT)
        matrix.append(f'<th scope="col" style="padding:0 {16 if not i else 0}px 13px;vertical-align:bottom;'
                      f'text-align:{align};line-height:1.15;border-bottom:2px solid {INK};'
                      f'color:{color};font-weight:{weight};">{label}</th>')
    matrix.append('</tr></thead><tbody>')
    for i, (name, _, _, features) in enumerate(rows):
        proposed = name == 'Datum Line'
        style = 'height:46px;padding:0;'
        if proposed:
            name += ' (proposed)'
            style += 'background:#e2f1eb;'
        else:
            style += 'border-bottom:1px solid #d6dedc;'
        matrix.append(f'<tr class="f" style="animation-delay:{i * .09:.2f}s">'
                      f'<th scope="row" style="{style}text-align:left;padding-left:16px;font-weight:600;'
                      f'color:{GREEN if proposed else INK};">{name}</th>')
        for j in range(len(columns)):
            mark = check if j in features else ''
            if proposed and j < 2:
                mark += (f'<sup aria-label="Provided by the lab" style="position:absolute;'
                         f'color:{PINK};font-weight:700;">*</sup>')
            matrix.append(f'<td style="{style}">{mark}</td>')
        matrix.append('</tr>')
    matrix.append('</tbody></table>')
    matrix.append(f'<div style="position:absolute;top:579px;left:72px;{SANS}font-size:22px;color:{TEXT};">'
                  f'<b style="color:{PINK};">*</b> The lab supplies the cell line identity and mycoplasma test results</div>')
    title = f'Datum Line would track <span style="color:{GREEN};">control drift across labs</span>'
    return title, ''.join(matrix)


def _milestones():
    data = _constants('appendix_business.py', 'PRESEED', 'MULTIPLIER')
    budget = data['PRESEED']
    total = sum(v for _, _, v in budget) * data['MULTIPLIER'] / 1000
    partners = next(int(v.split()[0]) for name, v, _ in budget if name == 'partner-lab bench time')
    labs = json.loads((ROOT / 'results/e9-replay.json').read_text())['labs']
    batches = sum(len(s['batches']) for s in labs.values())
    steps = (f'Recruit {partners} partner labs', 'First paid pilot', 'Pool more data sources',
             'Verify alerts in repeat runs', 'Compare two assays on the same cells')
    title = (f'Raising ${total:.1f}M for 18 months<br><span style="color:{GREEN};">'
             'to test the benchmark with partner labs</span>')
    cap = f'position:absolute;top:22px;{MONO}font-size:22px;letter-spacing:.08em;color:{TEXT};'
    label = f'position:absolute;top:166px;{SANS}font-size:22px;line-height:1.2;text-wrap:balance;'
    timeline = ['<div style="position:absolute;top:220px;left:56px;width:1168px;height:274px;">',
                '<div style="position:absolute;left:230px;top:0;width:938px;height:100%;'
                'background:white;border-radius:16px;"></div>',
                f'<span style="{cap}left:0;">TODAY</span>',
                f'<span style="{cap}left:252px;">BY MONTH 18</span>',
                '<svg aria-hidden="true" width="1168" height="142" style="position:absolute;left:0;top:0;">'
                f'<path d="M14 116H1158" stroke="{GREEN}" stroke-width="3" opacity=".5"/>'
                f'<path d="M1148 107L1160 116L1148 125" fill="none" stroke="{GREEN}" stroke-width="3" '
                f'stroke-linecap="round" stroke-linejoin="round"/><circle cx="14" cy="116" r="14" fill="{GREEN}"/></svg>',
                f'<div class="r" style="{label}left:0;width:219px;color:{INK};font-weight:600;">'
                f'Proof of concept with public JUMP data<span style="display:block;font-weight:400;'
                f'color:{TEXT};margin-top:5px;">{len(labs)} labs, {batches} batches</span></div>']
    for i, label_text in enumerate(steps):
        x = 252 + 178 * i
        bg, fg, color = (PINK, 'white', PINK) if i == 1 else ('white', GREEN, INK)
        timeline.append(f'<div class="r" style="position:absolute;left:{x}px;top:0;animation-delay:{.15 + i * .18:.2f}s;">'
                        f'<span style="position:absolute;top:92px;width:48px;height:48px;border-radius:50%;'
                        f'box-sizing:border-box;display:flex;align-items:center;justify-content:center;'
                        f'background:{bg};border:2px solid {PINK if i == 1 else GREEN};{SANS}'
                        f'font-size:22px;font-weight:700;color:{fg};">{i+1}</span>'
                        f'<span style="{label}left:0;width:{182 if i == 4 else 150}px;'
                        f'font-weight:600;color:{color};">{label_text}</span></div>')
    timeline.append(
        f'</div><div class="r" style="position:absolute;left:56px;top:550px;width:1168px;'
        f'display:grid;grid-template-columns:252px 1fr;align-items:baseline;animation-delay:1.05s;">'
        f'<span style="{MONO}font-size:22px;letter-spacing:.08em;color:{TEXT};">NEXT ASK</span>'
        f'<span style="{SANS}font-size:27px;font-weight:600;color:{GREEN};">'
        'Five years of FRO funding to expand the {benchmark_link}</span></div>'
        '<style>.r a,.r a:visited{color:inherit;font:inherit;letter-spacing:inherit;'
        'text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:5px;'
        'pointer-events:auto}.r a:hover,.r a:focus-visible{color:#be1e74}</style>')
    return title, ''.join(timeline)


def transform(t: str, k: int) -> str:
    assert k in (7, 8) and f'<template id="t{k}">' in t
    title, graphic = _matrix() if k == 7 else _milestones()
    opening = re.search(r'</style>\s*<div[^>]*>', t)
    assert opening
    heading = (f'<h2 style="position:absolute;left:56px;top:86px;width:1168px;margin:0;{SANS}'
               f'font-size:44px;font-weight:600;letter-spacing:-0.028em;line-height:1.05;color:{INK};">'
               f'{title}</h2>')
    return t[:opening.end()] + heading + graphic + '</div></template>'
