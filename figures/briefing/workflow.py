"""Show the location and actual field of one JUMP vehicle well on slide 04."""
import base64
import json
from pathlib import Path
import re


def _once(html, before, after):
    if html.count(before) != 1:
        raise ValueError(f'Unexpected slide markup near {before[:60]}')
    return html.replace(before, after, 1)


def _field():
    assets = Path(__file__).resolve().parents[1] / 'assets' / 'tile-composite'
    field = json.loads((assets / 'fields.json').read_text())['source_2']
    assert field['plate'] == '1053597806' and field['well'] == 'A02'
    image = base64.b64encode((assets / 'source_2.jpg').read_bytes()).decode('ascii')
    # Place the complete square field at its native size. Convert the scale bar
    # using this field's recorded width, independent of any other lab's image.
    bar = 320 * 100 / field['field_um']
    return f'''<g class="f" style="animation-delay:1.45s">
      <text x="909" y="34" text-anchor="middle" font-size="24" font-weight="600">DMSO well {field['well']}</text>
      <image x="749" y="53" width="320" height="320" href="data:image/jpeg;base64,{image}"/>
      <g fill="white">
        <text x="1053" y="339" text-anchor="end" font-size="20" stroke="#080b0b" stroke-width="3" paint-order="stroke">100 µm</text>
        <rect x="{1053-bar:.3f}" y="349" width="{bar:.3f}" height="5"/>
      </g>
      <g fill="#454c50">
        <rect x="749" y="392" width="18" height="18" rx="4" fill="#ef74ad"/><text x="775" y="409">Nuclei</text>
        <rect x="877" y="392" width="18" height="18" rx="4" fill="#3fe0a0"/><text x="903" y="409">Cell body</text>
      </g>
    </g>'''


def _plate():
    # The plate gives up 26 px of height to a row of column numbers, so a well's name can be read off its row and column.
    # Rows step by three and columns by six from 1, so both ends of each are named at the 22 px floor.
    pitch, r, rim = 17, 6.2, 19.5
    left, top, bottom = 130, 79, 373
    right = left + 23 * pitch + 2 * rim
    assert top + 15 * pitch + 2 * rim == bottom
    X = lambda col: left + rim + pitch * (col - 1)
    Y = lambda row: top + rim + pitch * row
    controls, others = [], []
    for row in range(16):
        for col in range(1, 25):
            wells = controls if col in (2, 23) else others
            wells.append(f'<circle cx="{X(col):g}" cy="{Y(row):g}" r="{r}"/>')
    assert len(controls) == 32 and len(others) == 352
    letters = 'ABCDEFGHIJKLMNOP'
    rows = ''.join(f'<text x="{left - 10}" y="{Y(row) + 7.5:g}" text-anchor="end">{letters[row]}</text>' for row in range(0, 16, 3))
    cols = ''.join(f'<text x="{X(col):g}" y="{top - 8}" text-anchor="middle">{col}</text>' for col in (1, 6, 12, 18, 24))
    ax, ay = X(2), Y(0)
    return f'''<svg viewBox="0 0 1168 430" width="1168" height="430" role="img"
      aria-label="Plate 1053597806 has 32 DMSO wells in columns 2 and 23, rows A through P. The field shows well A02, with pink nuclei and green cell bodies. Scale bar 100 micrometres."
      style="display:block" font-family="Archivo, Helvetica, sans-serif" font-size="22" fill="#14171a">
      <text x="{(left + right) / 2:g}" y="34" text-anchor="middle" font-size="24" font-weight="600">384-well plate</text>
      <path d="M{left} {top + 17} L{left + 17} {top} H{right - 11} Q{right} {top} {right} {top + 11} V{bottom - 11} Q{right} {bottom} {right - 11} {bottom} H{left + 11} Q{left} {bottom} {left} {bottom - 11} Z"
            stroke="#bac4c3" stroke-width="2" fill="white"/>
      <g fill="#666e72">{rows}{cols}</g>
      <g fill="#dce2e3">{''.join(others)}</g>
      <g fill="#be1e74" class="f" style="animation-delay:0.4s">{''.join(controls)}</g>
      <g class="f" style="animation-delay:0.8s" fill="#be1e74">
        <circle cx="{ax:g}" cy="{ay:g}" r="10" fill="none" stroke="#be1e74" stroke-width="2.5"/>
        <text x="{ax:g}" y="34" text-anchor="middle" font-weight="700">A02</text>
        <path d="M{ax:g} 42 V{top - 12}" stroke="#be1e74" stroke-width="2" fill="none"/>
        <path d="M{ax - 7:g} {top - 12} h14 l-7 11 Z"/>
      </g>
      <g fill="#454c50">
        <circle cx="{left + 8.5}" cy="401" r="8.5" fill="#be1e74"/><text x="{left + 27.5}" y="409">{len(controls)} DMSO wells</text>
        <circle cx="{left + 221.5}" cy="401" r="8.5" fill="#dce2e3"/><text x="{left + 240.5}" y="409">{len(others)} other wells</text>
      </g>
      <path class="f" style="animation-delay:1.1s" d="M650 193 L680 213 L650 233 Z" fill="#454c50"/>
      {_field()}
    </svg>'''


def transform(t):
    """Replace the first view only. Retain the appendix figure and its typography."""
    marker = '<!--delivery-workflow-->'
    if marker in t:
        return t
    assert t.startswith('<template id="t2">') and '<!--micro-view-->' in t
    heading = re.search(r'<h2 class="s s0"[^>]*>', t)
    end = t.index('</span></div>', t.index('<div class="s s0 cap"')) + len('</span></div>')
    t = t[:heading.end()] + (
        'Start with the wells that received no drug<br>'
        '<span style="color:#3fe0a0;">Compare their cells with the lab’s baseline</span></h2>'
        '<div class="s s0"><div class="r fig" style="animation-delay:0.1s;position:absolute;left:56px;top:204px;'
        'width:1168px;height:430px;background:#f6f7f7;border-radius:16px;'
        'box-shadow:0 2px 4px rgba(0,0,0,.30),0 24px 60px rgba(0,0,0,.45);">'
        + _plate() + '</div></div>') + t[end:]

    # Lab numbers identify columns common to the micrographs and the bars.
    lab = '<text x="118" y="28" text-anchor="end" font-family="Archivo, Helvetica, sans-serif" font-size="23.1" font-weight="700" fill="#14171a">Lab</text>'
    t = _once(t, '<text x="118.0" y="85.0"', lab+'<text x="118.0" y="85.0"')
    t = _once(t, '<rect x="452" y="211"', '<rect x="132" y="213"')
    t = _once(t, '<text x="478" y="228">Nuclei', '<text x="158" y="230">Nuclei')
    t = _once(t, '<rect x="586" y="211"', '<rect x="260" y="213"')
    t = _once(t, '<text x="612" y="228">Cell body', '<text x="286" y="230">Cell body')
    t = _once(t, '<text x="1120.0" y="272.0"', '<text x="1120.0" y="230.0"')
    t = _once(t, 'translate(1127.0,255.0)', 'translate(1127.0,213.0)')
    t = _once(t, '<text x="124.0" y="272.0"', '<text x="132.0" y="276.0"')
    zero = '<text x="118" y="409" text-anchor="end" font-family="Archivo, Helvetica, sans-serif" font-size="23.1" fill="#454c50">0×</text>'
    t = _once(t, '<path d="M 124 402 H 1144"', zero+'<path d="M 124 402 H 1144"')
    # Reveal the control row, drug row and measurements without resizing cells.
    t,n=re.subn(r'<g class="pop" style="animation-delay:[^"]+">(?=<image )',
                '<g class="f" style="animation-delay:1.75s">',t)
    assert n==11
    t,bars=re.subn(r'<rect class="bar" style="animation-delay:[^;]+; transform-origin:50% 402px" ([^>]+?) rx="6"',
                    r'<rect class="f" style="animation-delay:3.2s" \1', t)
    assert bars==11
    css="""<style>
      @media screen and (prefers-reduced-motion:no-preference){
        :host(:not(.in)) .step-1 .s1 .f {animation-play-state:paused!important}
        .step-1 .s1 .f {animation-duration:.27s!important}
      }
      @media(prefers-reduced-motion:reduce){
        .step-1 .s1 .f,.step-1 .s1 .r{opacity:1!important;transform:none!important;animation:none!important}
      }
    </style>"""
    return _once(t,'</template>',css+marker+'</template>')
