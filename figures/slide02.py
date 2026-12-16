"""Slide 02, the founder, the question and the gap (three views): a builder of its own since 26 Oct 2026. The slide is written in
figures/templates/slide02.html, edited there directly, and its images are filled from figures/assets on every build. Until then
it was hand-built HTML changed only by string and regex passes (coherence.py, refine.py); build_evidence keeps it out of them."""
from parts import inline_assets, drop_view, MONO, INK, MUTE
from patents import GRANTS, GRANTED_PATENTS


def patent_refs():
    """One link to the evidence page keeps all four records readable in the archive."""
    return (f'<a class="pdf" style="{MONO} font-size:14px;color:{INK};margin-top:8px" '
            'href="https://kat-titter.github.io/datum-line/docs/patents.html" target="_blank" rel="noopener">'
            f'{len(GRANTS)} U.S. grants across {len(set(g.title for g in GRANTS))} titles ↗</a>')


def build(talk=False):
    """Since 17 Nov 2026 the pitch stays a pitch: the talk ends on 02c. The fourth view (eleven cells, "Each lab judges normal
    alone") stays in the archive, where the template is used whole; the same cells are on 03 and 05."""
    t = open('figures/templates/slide02.html').read()
    assert t.count('{{patents_granted}}') == 2 and t.count('{{patent_refs}}') == 1, 'slide 02: the record tiles and the reference list'
    t = t.replace('{{patents_granted}}', str(len(GRANTED_PATENTS))).replace('{{patent_refs}}', patent_refs())
    if talk:
        dots = '<i></i><i></i><i></i><i></i></div>'
        assert t.count(dots) == 1, 'slide 02: four view dots expected'
        t = drop_view(t, 3).replace(dots, dots.replace('<i></i>', '', 1), 1)      # three dots for three views
    return inline_assets(t)
