"""Slide 02, the founder, the question and the gap (three views): a builder of its own since 26 Oct 2026. The slide is written in
figures/templates/slide02.html, edited there directly, and its images are filled from figures/assets on every build. Until then
it was hand-built HTML changed only by string and regex passes (coherence.py, refine.py); build_evidence keeps it out of them."""
from parts import inline_assets, drop_view
from coherence import PATENTS, PATENTS_GRANTED

SANS = "font-family: 'Archivo', 'Helvetica Neue', Helvetica, sans-serif;"
MONO = "font-family: 'IBM Plex Mono', Menlo, monospace;"


def patent_refs():
    """The reader's layer under the publications: a heading and one row of the granted patents' numbers, each linked to its Google
    Patents page, the titles in each link's hover; one row, since the publications fill the column to its foot."""
    head = (f'<span class="pdf" style="{MONO} font-size: 13px; letter-spacing: 0.1em; text-transform: uppercase; color:#666e72; '
            f'margin-top:6px;">Patents, co-inventor, AxiomBio, Inc.</span>')
    links = ''.join(f'<a href="https://patents.google.com/patent/{gid}/en" target="_blank" rel="noopener" title="{title} ({year})" '
                    f'style="color:#14171a; text-decoration:none;">{num[:-3]}</a>' for num, title, year, gid in PATENTS)
    return head + f'<div class="pdf" style="display:flex; gap:21px; {MONO} font-size:14px; white-space:nowrap;">{links}</div>'


def build(talk=False):
    """Since 17 Nov 2026 the pitch stays a pitch: the talk ends on 02c. The fourth view (eleven cells, "Each lab judges normal
    alone") stays in the archive, where the template is used whole; the same cells are on 03 and 05."""
    t = open('figures/templates/slide02.html').read()
    assert t.count('{{patents_granted}}') == 2 and t.count('{{patent_refs}}') == 1, 'slide 02: the record tiles and the reference list'
    t = t.replace('{{patents_granted}}', str(PATENTS_GRANTED)).replace('{{patent_refs}}', patent_refs())
    if talk:
        dots = '<i></i><i></i><i></i><i></i></div>'
        assert t.count(dots) == 1, 'slide 02: four view dots expected'
        t = drop_view(t, 3).replace(dots, dots.replace('<i></i>', '', 1), 1)      # three dots for three views
    return inline_assets(t)
