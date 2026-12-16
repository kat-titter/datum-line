"""Tighten slide 03 after the talk and reader layers have been separated."""
import re


def _once(html, before, after):
    if html.count(before) != 1:
        raise ValueError(f'Unexpected slide 03 markup near {before[:60]}')
    return html.replace(before, after, 1)


def transform(t):
    """Keep the original measurements, point positions, channel images and links."""
    marker = '<!--delivery-workflow-->'
    if marker in t:
        return t
    assert t.startswith('<template id="t2">') and '<!--micro-view-->' in t

    # The two internal transitions align with the centres of the plate and map.
    # Keep the diagonal external-link arrow in the mechanism link unchanged.
    for old_x, centre in ((326, 338), (790, 804)):
        t = _once(t, f'd="M {old_x} 144 h 30 m -10 -9 l 10 9 l -10 9" fill="none" stroke="#666e72" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"',
                  f'd="M {centre-12} 126 L {centre+15} 144 L {centre-12} 162 Z" fill="#454c50" aria-hidden="true"')
    # Align the plate to the map, retaining all 384 positions and their overlays.
    a = t.index('<rect x="0" y="38" width="304" height="204"')
    b = t.index('<g class="f"', t.index('class="pop"', a))
    assert t[a:b].count('r="4.8"') == 64
    plate = t.rindex('<g class="f"',0,a)
    t = t[:plate] + '<g transform="translate(0 4)">' + t[plate:b].replace('y="24.0"','y="20.0"',1) + '</g>' + t[b:]
    t = _once(t, '>64 controls shared</text>', '>64 control wells</text>')
    t = _once(t, '>320 wells stay private</text>', '>320 test wells stay local</text>')
    t = _once(t, '>Reference map<tspan fill="#be1e74"> with your batch</tspan></text>',
              '>DMSO controls across 11 labs</text>')
    t = _once(t, '>Distance from batch</text>', '>Distance to each baseline</text>')
    t = _once(t, '>Control drugs responded</text>', '>Expected drug response</text>')
    t = _once(t, '>new batch</text>', '>New batch</text>')
    # The two groups of keys should sit the same distance below the two panels.
    t = _once(t, '<circle cx="443" cy="283"', '<circle cx="437" cy="282"')
    t = _once(t, '<text x="458" y="290">DMSO well', '<text x="452" y="290">DMSO well')
    t = _once(t, '<circle cx="603" cy="283"', '<circle cx="597" cy="282"')
    t = _once(t, '<text x="622" y="290">Lab mean', '<text x="616" y="290">Lab mean')
    # The end labels carry the distances. The equal-width divisions show units.
    t = re.sub(r'(<rect x="932" y="(?:52|92)" width="[\d.]+" height="24") rx="5"',r'\1',t)
    t = _once(t, 'x="978" y="157" text-anchor="middle">1&#215; = within-plate spread',
              'x="836" y="157" text-anchor="start">1&#215; = within-plate spread')
    t = re.sub(r'aria-label="The workflow, on lab 2[^"]+"',
               'aria-label="Lab 2, a public JUMP example. A plate has 64 controls and 320 other wells. The lab can run this check locally. The batch is 2.8 within-plate spreads from its own baseline and 4.4 from lab 6. Cell counts and drug controls are in range."',t,count=1)
    t = re.sub(r'(<div class="s s0 cap"[^>]*><span class="pdf">).*?(</span></div>)',
               r'\1Lab 2, 16 August 2021. The 25-plate batch includes plate 1086292266, with 32 DMSO wells and 32 drug controls. Points show a sample of vehicle wells. Distances use 3,773 features. The local check requires no transfer of private images. JUMP, E9 and E11.\2',t,count=1,flags=re.S)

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
    # Fade in each complete bar. A horizontal growth animation distorts area ratios.
    t, bars = re.subn(r'<rect class="bar" style="(animation-delay:[^;]+); transform-origin:50% 402px" ([^>]+?) rx="6"',
                      r'<rect class="f" style="\1" \2', t)
    assert bars == 11
    return _once(t, '</template>',marker+'</template>')
