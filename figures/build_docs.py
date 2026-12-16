"""Write the public documents from results/*.json: whitepaper, brand, landscape, roadmap,
product vision and data fit. The documents as first published are kept in figures/assets/docs-original;
this reads those and writes docs/, so it can be run again after any analysis changes. Data fit has no
first-published original: data_fit() writes it whole.
Every analysis number is read from results/*.json; figures quoted from outside sources (the landscape's
pooled-data efforts) are typed with the date their pages were read. Run from the repository root.

Usage:  python figures/build_docs.py
"""
import json
import re

from parts import dmso_words, ratio, percent_change, text, bridge_numbers  # one wording for the control wells; one form for a count and for a change; SVG text
from appendix import MARKET, PRESEED, MULTIPLIER, market, preseed_total   # the proposed prices and the plan, one source with the deck

R = 'results'
e1 = json.load(open(f'{R}/e1.json')); full, no1536 = e1['all_sources'], e1['without_1536_well_sources']
rt = json.load(open(f'{R}/e1-redteam.json'))['tests']
replay = json.load(open(f'{R}/e9-replay.json'))['labs']
L2 = replay['source_2']; B2 = L2['batches']
e6 = json.load(open(f'{R}/e6-what-moved-source_2-first-flag.json'))
e10 = json.load(open(f'{R}/e10-certificate-predicts-answer.json'))
e11 = json.load(open(f'{R}/e11-known-answer.json'))
SRC = 'figures/assets/docs-original'
pos = json.load(open(f'{R}/e2-plate-position-1053600681.json'))
dr = json.load(open(f'{R}/e1b-drift-source_2.json'))
e8 = json.load(open(f'{R}/e8-redteam.json'))['all_features']
e12 = json.load(open(f'{R}/e12-field-normalization.json'))
# 5 Dec 2026, the bridge (deck 06a, 06b): the lab named from aligned controls (e20) and a model's lift on a lab it never saw (e21)
B = bridge_numbers(); LIFT = B['lift']; TEN, ELEVEN = (['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven'][k]
                                                 for k in (B['n_labs'] - 1, B['n_labs']))
# the lift said once, for the white paper and the data-fit page
LIFT_LINE = (f'A model trained on {TEN} labs names the compound in the {ELEVEN}th {LIFT["mean"] * 100:.1f} AUC points better aligned '
             f'({B["auc"]["as measured"]:.3f} to {B["auc"]["aligned"]:.3f}; 95% interval {LIFT["ci95"][0] * 100:.1f} to {LIFT["ci95"][1] * 100:.1f}), '
             f'higher in {LIFT["labs_higher"]} labs')
BRIDGE = (f'Aligned this way, labs look alike: a classifier names the lab from held-out DMSO wells {B["named"]["aligned"] * 100:.1f}% of the time, against '
          f'{B["named"]["as measured"] * 100:.1f}% as measured and {B["named"]["chance"] * 100:.1f}% chance; given each component&#8217;s square too it reaches '
          f'{B["named"]["squares added"] * 100:.1f}%, so the centre aligns and the spread does not (results/e20). {LIFT_LINE} (results/e21).')
e13 = json.load(open(f'{R}/e13-baseline-density.json'))
GRID = [json.load(open(f)) for f in sorted(__import__('glob').glob(f'{R}/e12-field-normalization-*.json'))]
LB = json.load(open(f'{R}/e14-leaderboard.json'))

pc = lambda x, d=0: f'{100 * x:.{d}f}%'
price_range = lambda key: f'${MARKET[key][0]}&#8211;{MARKET[key][2]}k'     # a proposed price, low to high, as board A15 shows it
ACC, CHANCE = pc(full['balanced_accuracy'], 1), pc(full['chance'], 1)
WELLS, PLATES, LABS, FEAT = f"{full['n_wells']:,}", f"{full['n_plates']:,}", full['n_labs'], f"{full['n_features']:,}"
PERM, CENTRED, SCALED = pc(rt['permuted']['balanced_accuracy'], 1), pc(rt['plate_centred']['balanced_accuracy']), pc(rt['plate_scaled']['balanced_accuracy'])
BATCH, SCOPE = pc(rt['batch_held_out']['balanced_accuracy'], 1), pc(rt['same_microscope']['balanced_accuracy'], 2)
N_SCOPE, N_RT = len(rt['same_microscope']['labs']), f"{rt['baseline']['n_wells']:,}"
NO1536, N_NO1536 = pc(no1536['balanced_accuracy'], 2), no1536['n_labs']
OCT = B2[-1]; NEAR = 'lab ' + OCT['nearest_other'].split('_')[1]
FLAG = next(b for b in B2 if b['verdict'] == 'outside')
FLAGGED = [b for b in B2 if b['verdict'] == 'outside']
N_BATCH, N_L2 = len(B2), sum(b['n_plates'] for b in B2)
N_ALL = sum(v['n_batches'] for v in replay.values()); N_OUT = sum(v['batches_outside'] for v in replay.values())
LABS_OUT = sum(v['batches_outside'] > 0 for v in replay.values())
OWN = e10['inside_labs']['drift_vs_agreement_with_own_baseline']
HALF = e10['sensitivity']['split half: drift and effect from different DMSO wells']['drift_vs_agreement_with_own_baseline']
TWO = e10['flagged_against_unflagged']['source_2']['with_own_baseline']
FAILED = e11['failed']; FAILED_PLATES = sum(f['n_plates'] for f in FAILED); FAILED_LAB = 'lab ' + FAILED[0]['lab'].split('_')[1]
FAILED_FLAGGED = sum(b['verdict'] == 'outside' for b in replay[FAILED[0]['lab']]['batches'] if b['batch'] in {f['batch'] for f in FAILED})
INT = sorted([g for g in e6['groups'] if g['measurement'] == 'Intensity'], key=lambda g: -abs(g['mean_shift']))
WEEKS = round((__import__('datetime').date.fromisoformat(OCT['date']) - __import__('datetime').date.fromisoformat(FLAG['date'])).days / 7)
BINS = {b['gap']: b for b in dr['bins']}; SAME, MID, FAR = BINS['same batch'], BINS['6 to 13 weeks'], dr['bins'][-1]
POOLED = e8['pooled_within_lab_and_compound']
WORDS = {4: 'four', 5: 'five', 6: 'six', 7: 'seven', 9: 'nine', 11: 'eleven'}


# ------------------------------------------------------------------ one line, three questions, one rule (14 Dec 2026)
# The documents described one object in five different lines: the README's question, the product vision's repository, the FRO
# page's ruler, the data-fit page's question and the benchmark's. Each document now opens from the same sentence, each question
# has its place, and the rule about who holds the map is said in the same words everywhere. The brand page keeps the wording.
LINE = ('Normal is a comparison no lab can make alone. Datum Line makes it together: every lab&#8217;s control wells on one open map, '
        'so a scientist, a model and a dataset are all measured from the same line.')
DOORS = [   # (who asks, the question, what the map gives back, what the asker brings)
    ('The scientist', 'Do my cells look normal?', 'a check on every batch, beside every lab&#8217;s normal', 'control wells already imaged'),
    ('The model team', 'Did it learn the cells, or the lab?', 'a benchmark with whole labs held out, and which data fits its model', 'membership, by use'),
    ('The dataset', 'Does this data convert?', 'a signed, dated record that travels with it', 'the norm: buyers, funders and journals ask for it'),
]
RULE = 'The holder of a reference must not profit from the answer.'


def swap(text, old, new):
    assert text.count(old) == 1, f'expected once: {old[:60]}'
    return text.replace(old, new)


def block(html, marker, new_inner, tags=('p', 'td', 'li', 'span', 'figcaption', 'th')):
    """Replace the inner HTML of the smallest listed element whose text contains marker."""
    i = html.find(marker)
    assert i >= 0, f'marker not found: {marker[:60]}'
    assert html.count(marker) == 1, f'marker not unique: {marker[:60]}'
    start = max(html.rfind(f'<{t}>', 0, i) for t in tags)
    start = max(start, max(html.rfind(f'<{t} ', 0, i) for t in tags))
    tag = re.match(r'<(\w+)', html[start:]).group(1)
    open_end = html.find('>', start) + 1
    close = html.find(f'</{tag}>', i)
    return html[:open_end] + new_inner + html[close:]


def drift_svg():
    F = 'font-family="Archivo, sans-serif"'; M = 'font-family="IBM Plex Mono, monospace"'
    W, H, x0, y0, w, h = 680, 260, 56, 14, 600, 170
    bins = dr['bins']; top = max(b['iqr'][1] for b in bins) * 1.1
    Y = lambda v: y0 + h - v / top * h
    X = lambda k: x0 + (k + 0.5) * w / len(bins)
    g = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Median distance between two plates of one lab against the time between their batches: it rises from {SAME["median"]} in the same batch to {FAR["median"]} {FAR["gap"]}, and does not level off." style="display:block;max-width:680px">',
         f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="currentColor" opacity="0.06"/>']
    for v in range(0, int(top) + 1, 2):
        g.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x0 + w}" y2="{Y(v):.1f}" stroke="currentColor" opacity="0.15"/><text x="{x0 - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" {M} font-size="13" fill="currentColor" opacity="0.7">{v}</text>')
    g.append('<path d="' + ' '.join(f'{"M" if k == 0 else "L"} {X(k):.1f} {Y(b["median"]):.1f}' for k, b in enumerate(bins)) + '" fill="none" stroke="#be1e74" stroke-width="2.4"/>')
    for k, b in enumerate(bins):
        g.append(f'<line x1="{X(k):.1f}" y1="{Y(b["iqr"][0]):.1f}" x2="{X(k):.1f}" y2="{Y(b["iqr"][1]):.1f}" stroke="#be1e74" stroke-width="2" opacity=".4"/>'
                 f'<circle cx="{X(k):.1f}" cy="{Y(b["median"]):.1f}" r="5" fill="#be1e74"/>'
                 f'<text x="{X(k) - 8:.1f}" y="{Y(b["median"]) - 10:.1f}" text-anchor="end" {F} font-weight="600" font-size="14" fill="#be1e74">{b["median"]}</text>'
                 f'<text x="{X(k):.1f}" y="{y0 + h + 18}" text-anchor="middle" {M} font-size="13" fill="currentColor">{b["gap"]}</text>'
                 f'<text x="{X(k):.1f}" y="{y0 + h + 35}" text-anchor="middle" {M} font-size="13" fill="currentColor" opacity="0.7">{b["n_pairs"]:,} pairs</text>')
    g.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + h}" stroke="currentColor" opacity="0.6" stroke-width="1.5"/><line x1="{x0}" y1="{y0 + h}" x2="{x0 + w}" y2="{y0 + h}" stroke="currentColor" opacity="0.6" stroke-width="1.5"/>'
             f'<text x="{x0 + w / 2}" y="{y0 + h + 58}" text-anchor="middle" {M} font-size="13" fill="currentColor">time between the two plates&#8217; batches</text>'
             f'<text transform="translate(14,{y0 + h / 2}) rotate(-90)" text-anchor="middle" {M} font-size="13" fill="currentColor">distance (spreads)</text></svg>')
    return ''.join(g)


def accuracy_svg():
    F = 'font-family="Archivo, sans-serif" font-weight="600" font-size="15"'; M = 'font-family="IBM Plex Mono, monospace" font-size="13"'
    rows = [('Raw, plates held out', full['balanced_accuracy'], '#be1e74', '#be1e74'),
            ('Permuted labels', rt['permuted']['balanced_accuracy'], '#b7bec1', 'currentColor'),
            ('Plate-centred', rt['plate_centred']['balanced_accuracy'], '#b7bec1', 'currentColor'),
            ('Plate-centred and scaled', rt['plate_scaled']['balanced_accuracy'], '#b7bec1', 'currentColor')]
    g = ['<svg viewBox="0 0 680 204" width="100%" role="img" aria-label="Lab identity accuracy under four conditions" style="display:block;max-width:680px">']
    for k, (name, v, fill, ink) in enumerate(rows):
        y = 18 + 40 * k; wd = 400 * v
        g.append(f'<text x="208" y="{y + 14}" text-anchor="end" {M} fill="currentColor">{name}</text><rect x="220" y="{y}" width="{wd:.1f}" height="20" rx="3" fill="{fill}"/>'
                 f'<text x="{228 + wd:.1f}" y="{y + 15}" {F} fill="{ink}">{pc(v, 1)}</text>')
    cx = 220 + 400 * full['chance']
    g.append(f'<line x1="{cx:.1f}" y1="10" x2="{cx:.1f}" y2="174" stroke="#0f8f6c" stroke-width="1.5" stroke-dasharray="4 3"/>'
             f'<text x="{cx:.1f}" y="192" text-anchor="middle" {M} fill="#0f8f6c">chance {CHANCE}</text></svg>')
    return ''.join(g)



E17 = json.load(open('results/e17-same-labs-every-input.json'))   # every input on the same labs, wells and split
# ------------------------------------------------------------------ whitepaper
w = open(f'{SRC}/whitepaper.src.html.txt').read()
w = block(w, 'a classifier names the institution from untreated wells alone', 'Every result in cell biology is a difference from a control, and nothing checks the control against anyone else&#8217;s. '
          f'On the public JUMP Cell Painting dataset, a classifier names the lab from untreated wells alone {ACC} of the time against {CHANCE} chance, so &#8220;normal&#8221; is a lab-specific coordinate, not a shared one. '
          f'The normalisations that make cross-lab discovery possible erase that coordinate (centring each plate on its own controls drops lab identity to {CENTRED}): right for discovery, wrong for quality control. '
          'Datum Line keeps the coordinate and uses it: one shared repository of every lab&#8217;s raw control images, placed on one map against the published field and every lab running the same line. '
          'A lab that shares its controls joins free and gets back, on every batch, its distance from the field and the direction of any shift; teams that use the data join as members, '
          'screening teams per cell line and AI teams by API, and each lab keeps a share. '
          f'The bet is label-free brightfield. On the same {E17["population"]["n_labs"]} labs, wells and held-out batches, one brightfield image names the lab {100 * E17["inputs"]["brightfield"]["median_over_splits"]:.1f}% of the time (median of {len(E17["paired_splits"]["deal_seeds"])} splits), '
          f'and the six-dye profile of those wells {100 * E17["inputs"]["profile"]["median_over_splits"]:.1f}% (results/e17); placing a picture on the map is not yet shown.')
i = w.find('<svg viewBox="0 0 680 204"'); j = w.find('</svg>', i) + 6
assert i >= 0
w = w[:i] + accuracy_svg() + w[j:]
w = block(w, 'Balanced accuracy naming one of 7 institutions', f'Balanced accuracy naming one of {LABS} labs from untreated JUMP wells; {WELLS} wells, {FEAT} features, plates held out. Normalisation and permutation tests on {N_RT} wells. results/e1, e1-redteam.')
i = w.find('<table><thead><tr><th>Plate 1053600681</th>'); j = w.find('</table>', i) + 8
assert i >= 0
w = w[:i] + ('<table><thead><tr><th>Lab 2, October 2021 batch</th><th>Result</th><th>File</th></tr></thead><tbody>'
             f'<tr><td>Cells per untreated well</td><td>{OCT["cells_per_well"]:.0f}; inside the lab&#8217;s range, no local QC rule fires</td><td>results/e2-timeline</td></tr>'
             f'<tr><td>Distance from the lab&#8217;s own June baseline</td><td><b class="acc">{OCT["from_baseline"]:.1f}</b> within-plate spreads</td><td>results/e2-timeline</td></tr>'
             f'<tr><td>Distance to the nearest other lab ({NEAR})</td><td>{OCT["to_nearest_other"]:.1f}</td><td>results/e2-timeline</td></tr>'
             f'<tr><td>Wells still named as their own lab</td><td>{pc(OCT["wells_named_own_lab"])}</td><td>results/e1</td></tr></tbody></table>') + w[j:]
w = block(w, 'yet every one of its 384 vehicle wells sits in another', '<b>Space.</b> The batch above passes the check its own lab runs, yet sits further from the lab&#8217;s own June baseline than from another lab&#8217;s centre. Local QC cannot see this by construction (section 1).')
i = w.find('<img src="data:image/svg+xml;base64,'); j = w.find('>', w.find('alt="Distance between two runs', i)) + 1
assert 0 <= i < j
w = w[:i] + drift_svg() + w[j:]
w = block(w, 'one institution, 31 plates, 8 runs, June to October', f'Median distance between plate centroids of one lab, in within-plate spreads, with the interquartile range; lab 2, {N_L2} plates, {N_BATCH} batches, June to October 2021. results/e1b-drift.')
w = block(w, 'grows from 0.74 for same-day pairs', f'<b>Time.</b> Within one lab, the distance between two plates grows from {SAME["median"]} in the same batch to {MID["median"]} at 6 to 13 weeks and {FAR["median"]} beyond. It had not levelled off in four months, so a lab&#8217;s own history stops being a valid comparison within weeks.')
w = w.replace('<sup>3781</sup>', f'<sup>{full["n_features"]}</sup>')
w = w.replace('does the lab leave a fingerprint (96.2%)', f'does the lab leave a fingerprint ({ACC})')
w = w.replace('the same 12,046 wells', f'the same {WELLS} wells')
w = w.replace('a permuted-label baseline at chance (15.2%)', f'a permuted-label baseline at chance ({PERM})')
w = w.replace('removal of the 1536-well source', 'removal of the 1536-well labs')
w = w.replace('seven institutions&#8217; U2OS controls', f'{WORDS[LABS]} labs&#8217; U2OS controls')
w = block(w, 'set by the drift plateau', '<b>Membership.</b> The product is a membership to the repository: access for a period, not ownership of the data. A lab that shares its control wells joins free '
          'and keeps a share of every membership for as long as its data is used. Screening teams pay first, '
          f'{price_range("price per line per quarter, $k")} per cell line per quarter, for a check on every batch; AI teams pay the most, by use, for aligned raw images from every lab '
          f'through an API; companies that buy cell data pay {price_range("price per dataset membership, $k")} per dataset placed on the map. Prices are proposals until the first '
          'partner labs and members set them. <b>What is shared:</b> untreated control-well images only; no compounds, targets or results. A company whose images cannot leave can run the check in-house '
          'instead: only summaries of its control wells leave, and the raw images stay (proposed). A company that also '
          'backs up its raw images with us, free, keeps them encrypted with its own key: the kind of backup one cyber insurer asks for, which nobody else can read (proposed).')
w = w.replace('Brightfield near 14% chance', f'Brightfield near {pc(full["chance"])} chance')

# ------------------------------------------------------------------ brand
b = open(f'{SRC}/brand.src.html.txt').read()
b = b.replace('96.2% &#183; CHANCE 14.3% &#183; n = 12,046', f'{ACC} &#183; CHANCE {CHANCE} &#183; n = {WELLS}').replace('96.2% · CHANCE 14.3% · n = 12,046', f'{ACC} · CHANCE {CHANCE} · n = {WELLS}')
b = b.replace('96% of untreated wells name their own lab; chance is 14%', f'{ACC} of untreated wells name their own lab; chance is {pc(full["chance"])}')
b = swap(b, 'Dark slides (05, 06) use ink', 'Dark slides (04, 05, 06, 07) use ink')
# What Datum Line is and what its name means: the name, in Essence. Wiktionary "datum": Latin, a thing given;
# singular of data; in surveying, the point, line or surface positions are measured from (mean sea level), read 17 Nov 2026
b = swap(b, 'one idea per surface.</p>', 'one idea per surface.</p>\n'
         '<p><strong>The name says the same thing.</strong> A datum line is the line a surveyor measures from: mean sea level on a map. '
         '<em>Datum</em> is Latin for &#8220;a thing given&#8221;, and the singular of data. The datum is yours, one lab&#8217;s point; '
         'the line is the field&#8217;s shared &#8220;normal&#8221; it is measured from, and also the cell line.</p>')
b = swap(b, 'eight dashes bottom left, 10 × 4', 'ten dashes bottom left, 9 × 4')
# 14 Dec 2026: the sentence every document opens from, the three questions and the rule, kept here so the wording has one home
b = swap(b, '<p>Precise, spare, a little dry. Say the number, say where it came from, stop.</p>',
         '<p>Precise, spare, a little dry. Say the number, say where it came from, stop.</p>\n'
         f'<p><strong>The line, in these words.</strong> {LINE}</p>\n'
         '<div class="tw"><table>\n<thead>\n<tr>\n<th>Who asks</th>\n<th>The question, in these words</th>\n<th>What the map gives back</th>\n</tr>\n</thead>\n<tbody>\n'
         + ''.join(f'<tr>\n<td>a {who[4:]}</td>\n<td>&#8220;{q}&#8221;</td>\n<td>{gets}</td>\n</tr>\n' for who, q, gets, _ in DOORS)
         + f'<tr>\n<td>the rule</td>\n<td>&#8220;{RULE}&#8221;</td>\n<td>a nonprofit holds the map</td>\n</tr>\n</tbody>\n</table></div>')
b = swap(b, '"It passed every check", not "Plate-level QC"', '"Eleven labs. Eleven normals.", not "Inter-laboratory variation"')
b = swap(b, 'a stamp for the certificate', 'a pin for a place on the map, a receipt for a membership')       # the path icons of slides 06 and 10 (parts.PATH_ICONS)
# ------------------------------------------------------------------ landscape, roadmap, product vision
l = open(f'{SRC}/landscape.src.html.txt').read()
l = swap(l, 'This is slide 07 as a table', 'This is slide 08 as a table')
l = swap(l, "slide 03's bug", "board A1's bug")
l = swap(l, "seven institutions' U2OS controls", f"{WORDS[LABS]} labs' U2OS controls")
l = swap(l, 'Slide 06 shows whitening drops lab identity from 96% to 12%', f'Appendix A3 shows that centring a plate on its own controls drops lab identity from {ACC} to {CENTRED}')
l = swap(l, "the 96% can't yet separate them", f'partly: every feature family names the lab, but labs on one microscope model are still told apart ({SCOPE})')
l = swap(l, 'one institution, 31 plates', f'one lab, {N_L2} plates, and drift still rising at four months')
_m = lambda k: f'${k / 1000:.1f}M'.replace('.0M', 'M') if k >= 1000 else f'${k}k'
_low, _base, _high = (market(i) for i in range(3))
_sub, _total = preseed_total()
_rows = ''.join(f'<tr><td>{k}</td><td>{r[0]:,}</td><td>{r[1]:,}</td><td>{r[2]:,}</td></tr>' for k, r in MARKET.items())
_out = (f'<tr><th>Per-line checks and site licences, per year</th><th>{_m(_low[0])}</th><th>{_m(_base[0])}</th><th>{_m(_high[0])}</th></tr>'
        f'<tr><th>Dataset memberships on purchased data, per year</th><th>{_m(_low[1])}</th><th>{_m(_base[1])}</th><th>{_m(_high[1])}</th></tr>'
        f'<tr><th>Benchmark membership, per year</th><th>{_m(_low[2])}</th><th>{_m(_base[2])}</th><th>{_m(_high[2])}</th></tr>'
        f'<tr><th>Serviceable, per year, at full adoption</th><th>{_m(sum(_low))}</th><th>{_m(sum(_base))}</th><th>{_m(sum(_high))}</th></tr>')
_cost = ''.join(f'<tr><td>{n.replace(" (me)", "")}</td><td>{w}</td><td>${k}k</td></tr>' for n, w, k in PRESEED)   # the doc is not in the first person
l = swap(l, '<h2>Risks and answers</h2>', f"""<h2>The market, bottom up</h2>
<p>No public count exists of organisations running high-content imaging on cell lines, so the model below starts from assumptions and says so. What the public record gives: the high-content screening market is reported at about US$1.8B in 2025 by one analyst and US$3.4B in 2024 by another, with instruments the largest segment [L1, L2]; the JUMP consortium that produced the public map was ten pharmaceutical companies, the Broad Institute and Ksilink, with six supporting technology companies [L3]; and a 2024 systematic review traces a decade of Cell Painting adoption across academia and industry without a count of sites [L4]. At a few hundred thousand dollars per system and a five-to-seven-year life, the instrument revenue alone implies an installed base in the thousands of systems. The first row below is therefore conservative: it counts organisations that screen continuously on cell lines, not every core that owns an instrument. Labs come in two kinds: some run a few lines deep (a primary line and a co-culture, say), some run panels of hundreds to thousands of genotypes wide. A price per line fits the first; a site licence fits the second; both are rows. Cores and academic labs are free in this model; they are the map, not the revenue.</p>
<div class="tw"><table><thead><tr><th>Assumption</th><th>Low</th><th>Base</th><th>High</th></tr></thead><tbody>{_rows}{_out}</tbody></table></div>
<p>A tenth of the base case is about {_m(sum(_base) // 10)} a year, the five-year bar. The anchor on the value side is one screen run on cells that had moved: about US$2.6M of work to redo. Prices are the proposal in the business model section; the two rows that matter most, organisations and lines per organisation, are replaced by counts from the first three partner labs and from the instrument installed base as soon as either exists. The same table is board A22 in the deck.</p>
<h2>What the plan costs</h2>
<p>Eighteen months, planned line by line and asked at {MULTIPLIER}&#215;, on the rule that most things take two to three times the time and money they should. Planned ${_sub / 1000:.1f}M; asked about ${_total / 1000:.1f}M. No lab of our own: partner labs image the controls they already take, and the benchmark runs where the cells already are or at a CRO. The benchmark playground is inside the plan as milestone three, not a later ask. Board A21 in the deck carries the same lines.</p>
<div class="tw"><table><thead><tr><th>Line</th><th>What</th><th>Planned</th></tr></thead><tbody>{_cost}<tr><th>As planned</th><th></th><th>${_sub / 1000:.2f}M</th></tr><tr><th>Asked, at {MULTIPLIER}&#215;</th><th></th><th>${_total / 1000:.2f}M</th></tr></tbody></table></div>
<h2>Partner labs</h2>
<p>No partner lab is named until an agreement is public. U2OS is the on-ramp to the public map; a lab on any other line starts that line's map from its first batch, and it becomes a cross-lab map when a second lab on the same line joins.</p>
<h2>Risks and answers</h2>""")
l = swap(l, '</ol></main></body></html>', """<li id="L1">High Content Screening Market Size, Share and Forecast 2034. Credence Research. credenceresearch.com/report/high-content-screenings-market</li>
<li id="L2">High Content Screening/Imaging: Technologies and Global Markets. BCC Research. bccresearch.com/market-research/biotechnology/high-content-screening-imaging-technologies-and-global-markets.html</li>
<li id="L3">Broad Institute launches academic-industry cell imaging consortium to speed drug discovery and development. Broad Institute press release. broadinstitute.org/node/631466</li>
<li id="L4">Seal S, et al. A Decade in a Systematic Review: The Evolution and Impact of Cell Painting. arXiv:2405.02767, 2024.</li>
</ol></main></body></html>""")
r = open(f'{SRC}/roadmap.src.html.txt').read()
r = swap(r, 'brightfield near 14% chance', f'brightfield near {pc(full["chance"])} chance')
r = swap(r, 'the quarter comes from the measured drift plateau', 'the quarter is a starting cadence, and the drift measured so far argues for more often')
r = swap(r, 'not the 96%', f'not the {ACC}')
# a nonprofit FRO with an executive director: the vision looks for its own, and the founder builds the science rather than running it
r = swap(r, 'founder at a below-market salary; four hires', 'an executive director and a scientific lead at below-market salaries; four hires')
r = swap(r, "You hold science, product and the pitch; the first hire covers what phase 0 needs most and may be worth a cofounder's equity.",
         'An executive director comes before any of them, to run it. You hold the science; the first hire covers what phase 0 needs most.')
r = swap(r, 'A CEO hire, a sales team, or a wet lab of your own:', 'A sales team or a wet lab of your own:')
r = swap(r, '<td>First hire as cofounder or employee</td>\n<td>more equity given</td>\n<td>a partner on the riskiest phase</td>\n<td>cofounder, if the fit is there</td>',
         '<td>Who leads it</td>\n<td>an executive director&#8217;s salary</td>\n<td>someone whose job is to run it, while you build the science</td>\n<td>an executive director, and a nonprofit home</td>')
# Open issue closed 26 Oct 2026: the roadmap asks what the deck asks, the pre-seed of A21 (appendix.PRESEED at
# twice its planned cost, 18 months to a first paid certificate); the $3M round after the kill tests stays as option B
_sub, _total = preseed_total(); ASK = f'${_total / 1000:.1f}M'
r = swap(r, 'Once they pass, raise about <strong>$3M on a post-money SAFE</strong> to fund 24 months: four early hires, a three-site proof, and the reference built to break.',
         f'Then raise about <strong>{ASK} to start a nonprofit focused research organization (FRO)</strong>: 18 months to the first paying members, '
         f'then the five-year FRO. It pays for an executive director, an ML engineer, three partner labs and the benchmark playground, '
         f'a ${_sub}k plan with an equal contingency.')
r = swap(r, 'pre-seed ~$3M SAFE &#183; 24 months', f'first 18 months &#183; ~{ASK}')
r = swap(r, 'Recommendation: about $3M on a post-money SAFE, raised right after phase 0 passes, to fund 24 months through phase 2.</strong> Run the kill tests first (weeks, not months, and nearly free), then raise on evidence instead of a hypothesis.',
         f'Recommendation: about {ASK}, the deck&#8217;s ask, to start a nonprofit FRO: 18 months to the first paying members, then the five-year FRO.</strong> The kill tests '
         f'run first on public data; the money buys three partner labs, a paid pilot with a screening lab by month 9, the benchmark playground and a '
         f'model for any cell. The product is a membership to the repository: labs join free by uploading, screening teams and AI teams subscribe; '
         f'biotech companies come in through a free, private backup of their raw images.')
# 17 Nov 2026: the venture passages leave section 02. A grant to a nonprofit has no valuation or dilution to weigh,
# so the pre-seed market paragraph, the priced-seed option and the seed and Series A line go (their references below, after section 05)
_a = r.index('<p>Why that size:'); _b = r.index('</p>', _a) + 4
r = (r[:_a] + f'<p>Why that size: it is the plan in section 3, line by line, at {MULTIPLIER}&#215;. The only choice is when to ask.</p>' + r[_b:])
r = swap(r, '<tr>\n<td>C · Priced seed now</td>\n<td>\\~$4M+</td>\n<td>now</td>\n<td>matches the seed median [4]</td>\n'
            '<td>priced before brightfield is tested, so valued as a hypothesis</td>\n</tr>\n', '')
_a = r.index('<p>The next round is a seed'); _b = r.index('</p>', _a) + 4
r = (r[:_a] + '<p>What follows is the five-year FRO, funded around months 15&#8211;18 on phase 1 proof (section 6). In years 4&#8211;5 a member '
     'spin-out carries the map and the standard is handed off, open for good (<a href="fro.html">the FRO page</a>).</p>' + r[_b:])
r = swap(r, '<td>Raise after the kill tests, not before</td>\n<td>2–3 months without outside money</td>\n<td>a round priced on evidence</td>',
         '<td>Ask after the kill tests, not before</td>\n<td>2–3 months without outside money</td>\n<td>funding judged on evidence</td>')
r = swap(r, '<td>A · Small pre-seed</td>\n<td>\\~$1.5M</td>\n<td>now</td>\n<td>least dilution</td>\n<td>lands in the thinning middle [1]; runs out mid phase 1</td>',
         f'<td>A · Ask now</td>\n<td>\\~{ASK}</td>\n<td>now</td>\n'
         f'<td>18 months to the first paying members</td>\n<td>asked before brightfield is tested</td>')
r = swap(r, '<td><strong>B · Pre-seed after kill tests</strong></td>\n<td><strong>\\~$3M</strong></td>\n<td><strong>month 2–3</strong></td>\n'
            '<td><strong>priced on evidence; covers phases 1–2</strong></td>\n<td><strong>2–3 months of runway from savings or a grant</strong></td>',
         # The ask comes after the kill tests: the recommended row is B, at the deck's size, so the table agrees with the title,
         # Fig. 1 and the trade-offs row; the $3M of the first draft leaves the page
         f'<td><strong>B · Ask after the kill tests</strong></td>\n<td><strong>\\~{ASK}</strong></td>\n<td><strong>month 2–3</strong></td>\n<td><strong>judged on evidence; covers phases 1–2</strong></td>\n'
         '<td><strong>2–3 months of runway from savings or a grant</strong></td>')
_a = r.index('<p>Two thirds of the money is people;'); _b = r.index('<p>The order matters more than the split', _a)
_people = sum(k for _, _, k in PRESEED[:4])
r = (r[:_a] + f'<p>About {round(100 * _people / _sub)}% of the money is people; the benchmark playground and the partner labs are the lines that buy '
     f'the moat. Each line is the plan; the contingency below it doubles the plan (estimates, not offers).</p>\n<div class="tw"><table>\n<thead>\n<tr>\n'
     f'<th>Line</th>\n<th>18 months</th>\n<th>Share</th>\n<th>What it buys</th>\n</tr>\n</thead>\n<tbody>\n'
     + ''.join(f'<tr>\n<td>{name}</td>\n<td>${k}k</td>\n<td>{round(100 * k / _sub)}%</td>\n<td>{what}</td>\n</tr>\n' for name, what, k in PRESEED)
     + f'<tr>\n<td>contingency</td>\n<td>${_total - _sub}k</td>\n<td>+100%</td>\n<td>most things take two to three times the time and money planned; we plan for {MULTIPLIER}&#215;</td>\n</tr>\n'
     + f'<tr>\n<td><strong>Total</strong></td>\n<td><strong>\\~{ASK}</strong></td>\n<td></td>\n'
       f'<td>${_sub}k plan + ${_total - _sub}k contingency</td>\n</tr>\n</tbody>\n</table></div>\n' + r[_b:])
r = swap(r, 'An executive director comes before any of them, to run it. You hold the science; the first hire covers what phase 0 needs most.',
         f'An executive director comes before any of them, to run it. The first {ASK} pays for the executive director and the first hire, the ML engineer from '
         f'month 7; the other three come with the five-year FRO. You hold the science.')
r = swap(r, '<td>Founding ML engineer</td>\n<td>month 0–2</td>', '<td>Founding ML engineer</td>\n<td>month 7</td>')
r = swap(r, '<td>Assay and imaging scientist</td>\n<td>month 3</td>', '<td>Assay and imaging scientist</td>\n<td>with the five-year FRO</td>')
r = swap(r, '<td>Data platform engineer</td>\n<td>month 9</td>', '<td>Data platform engineer</td>\n<td>with the five-year FRO</td>')
r = swap(r, '<td>Partnerships lead</td>\n<td>month 12 (fractional first)</td>', '<td>Partnerships lead</td>\n<td>with the five-year FRO (fractional first)</td>')
r = swap(r, '<td>24 months of runway</td>', '<td>18 months of runway</td>')
# A nonprofit FRO, not a company; what follows the first 18 months is "the five-year FRO", no size: the roadmap's company words
r = swap(r, 'could kill the company', 'could end the plan')
r = swap(r, 'The seed round after that is raised on proof', 'The five-year FRO after that is funded on proof')
r = swap(r, '<div class="fd f2">seed</div>', '<div class="fd f2">five-year FRO</div>')
r = swap(r, 'paid lines before the seed', 'paid lines before the five-year FRO')
r = swap(r, 'to keep the company clear of', 'to keep the FRO clear of')
r = swap(r, 'What the seed is raised on', 'What the five-year FRO is funded on')
r = swap(r, 'The seed pitch is traction', 'The five-year pitch is traction')
r = swap(r, 'Why an investor cares', 'Why a funder cares')
v0 = open(f'{SRC}/product-vision.src.html.txt').read()     # head, mast and the habit sections; the rest is written below

# ------------------------------------------------------------------ one frame, and how dense
E12 = e12['every_batch']; BETWEEN, MARGIN, SELF = E12['agree_field'], E12['margin'], E12['agree_own']
USUAL = 'own' if 'own' in BETWEEN else 'scaled'          # the usual normalisation to a batch's own controls
CV = E12['effect_size_cv_across_batches_within_lab']
REF = e13['field_reference_by_labs']; REF_1, REF_N = REF[min(REF, key=int)], REF[max(REF, key=int)]
REF_LABS = max(REF, key=int)
PLATES_1, PLATES_8 = e13['own_baseline_by_plates']['1'], e13['own_baseline_by_plates']['8']
LEAVES = e13['reference_moves_when_one_lab_leaves']
better = lambda v: int(v['field_better_in'].split()[0])
KS = ', '.join(str(g['k']) for g in GRID if g['k'] != e12['k'])
SHRINKS = ' or '.join(format(g['shrink'], 'g') for g in GRID if g['shrink'] != e12['shrink'])
WINS = [int(g['every_batch']['agree_field']['field_better_than_own_in'].split()[0]) for g in GRID]
HOLDS = f"With {KS} components or shrinkage of {SHRINKS}, the frame is above own controls in {min(WINS)} to {max(WINS)} of {E12['n_batches']} batches." if GRID else ''

# ------------------------------------------------------------------ the replay, what moved, the answer, the known answer
minus = lambda x, d=2: f'&#8722;{abs(x):.{d}f}'
INT_LINE = (f'{INT[0]["channel"]} and {INT[1]["channel"]} stain intensity up {INT[0]["mean_shift"]:.1f} and {INT[1]["mean_shift"]:.1f} '
            f'standard deviations, {INT[2]["channel"]} up {INT[2]["mean_shift"]:.1f}')
HELD = ', '.join(str(x['n_plates']) for x in FLAGGED[:-1]) + f' and {FLAGGED[-1]["n_plates"]}'
FLAG_DAY = f"{int(FLAG['date'][8:])} August"


w = swap(w, '<p><b>Why correction is not the answer.</b>',
         f'<p><b>One frame.</b> The same measurement that places a lab can move it. Each batch&#8217;s untreated wells are mapped onto the field&#8217;s mean and '
         f'covariance, built without that lab, in {e12["k"]} principal components, and the same map is applied to the treated wells. On the positive controls, agreement '
         f'with every other lab rises from {BETWEEN["raw"]:.2f} to {BETWEEN["field"]:.2f}, in {BETWEEN["field_better_in"]} batches; the margin over the wrong compound '
         f'rises in {MARGIN["field_better_in"]}, so the map does not make every compound look alike. Normalised to the batch&#8217;s own controls, the usual practice, agreement is '
         f'{BETWEEN[USUAL]:.2f}, and the frame is above that in {BETWEEN["field_better_than_own_in"]} batches. The gain is between labs: agreement with a lab&#8217;s own first batch is unchanged ({SELF["raw"]:.2f}, {SELF["field"]:.2f}) and the '
         f'spread of effect size between batches of a lab is {CV["raw"]:.2f} as measured, {CV["own"]:.2f} on own controls and {CV["field"]:.2f} in the frame (results/e12). {BRIDGE}</p>\n'
         f'<p><b>Density.</b> Two references built from one lab each sit {REF_1["mean"]:.1f} within-plate spreads apart; from {REF_LABS} labs each, {REF_N["mean"]:.1f}, '
         f'close to one over root n. A lab&#8217;s own baseline settles by eight plates ({PLATES_1["mean"]:.2f} to {PLATES_8["mean"]:.2f}). The reference is what '
         f'tightens with every lab that joins (results/e13).</p>\n'
         f'<p><b>Replay.</b> Every batch of every lab was replayed as an upload and judged against the published field, each lab scaled on the other ten. '
         f'A plate is outside when it sits further from its lab&#8217;s own first batch than from the nearest other lab&#8217;s centre. {N_OUT} of {N_ALL} batches '
         f'are outside, in {LABS_OUT} of {LABS} labs. In lab 2 the first is {FLAG_DAY} 2021, {WEEKS} weeks before the October batch; its cell count is inside the '
         f'lab&#8217;s own range. Lab 2&#8217;s verdicts are unchanged under nine of ten variants of the analysis (results/e9).</p>\n'
         f'<p><b>What moved.</b> The distance is a difference of two means, so it reads feature by feature. On {FLAG_DAY}: {INT_LINE}. '
         f'Cell-level features carry {pc(e6["share_of_displacement"]["by_level"]["cell"])} of the shift. Profiles cannot tell a stain lot from biology; '
         f'they say where to look (results/e6).</p>\n'
         f'<p><b>Does it matter.</b> JUMP runs the same positive controls on every compound plate. Inside labs, the further a batch has drifted from its lab&#8217;s '
         f'baseline, the less its measured drug effects agree with that baseline: Spearman {minus(OWN["spearman"])}, {OWN["n_batches"]} batches, {OWN["n_labs"]} labs, '
         f'{e10["n_plates"]:,} plates; {minus(OWN["null_mean"])} when batches are shuffled inside their lab; {minus(HALF["spearman"])} when drift and effect use '
         f'different wells (results/e10).</p>\n'
         f'<p><b>The known answer.</b> In {FAILED_LAB}, {len(FAILED)} consecutive batches, {FAILED_PLATES} plates, the wells the public plate map labels as positive '
         f'controls show no effect, and no other well on those plates does. Untreated wells flagged only {FAILED_FLAGGED} of those {len(FAILED)} batches, which is why the check has two halves '
         f'(results/e11).</p>\n<p><b>Why correction is not the answer.</b>')
w = swap(w, 'Four claims are not yet proven, and each has a named test that could fail.', 'Each claim has a named test that could fail. Two have now been run.')
w = swap(w, 'Spearman near zero: cells differ but answers do not</td><td><span class="pend">pending</span></td>',
         f'Spearman near zero: cells differ but answers do not</td><td>run: {minus(OWN["spearman"])} inside labs; across {LABS} labs the sign agrees and the count is too small</td>')
w = swap(w, 'Nearly all variance in <span class="m">V<sub>model</sub></span>: a calibration product</td><td><span class="pend">pending</span></td>',
         f'Nearly all variance in <span class="m">V<sub>model</sub></span>: a calibration product</td><td>in part: {WORDS[N_SCOPE]} labs on one microscope model '
         f'separate at {SCOPE}; decomposition pending</td>')
w = swap(w, 'Unbounded drift elsewhere: no stable reference</td><td>one site</td>', 'Unbounded drift elsewhere: no stable reference</td><td>one lab; still rising at four months</td>')
w = swap(w, 'Variance decomposition, microscope model separated from site', 'Variance decomposition, microscope model separated from lab')
w = swap(w, 'Repeat e1b at each partner site', 'Repeat e1b at each partner lab')
w = swap(w, 'Does drift generalize beyond one institution?', 'Does drift generalize beyond one lab?')
w = swap(w, 'Results files (results/e1, e1b, e8)', 'Results files (results/, produced by the scripts in analysis/)')
r = swap(r, 'if e8 shows cells differ but answers do not, the pitch narrows to QC', 'e8 and e10 now show that answers move with position, so the pitch is not QC alone')

# ------------------------------------------------------------------ the product is a membership to the data repository, not a certificate
# the white paper and roadmap sell a membership to the repository; the per-batch check is what members use. A vendor's
# certificate of analysis is someone else's product and keeps its name.
w = swap(w, '3 &#183; Certificate distance', '3 &#183; Distance to the field')
w = swap(w, '<p>The certificate is a difference of two means', '<p>The check is a difference of two means')
w = swap(w, 'chance: the certificate needs one stain', 'chance: the check needs one stain')
w = swap(w, '<span class="num">6</span>Industry position</h2>', '<span class="num">6</span>The repository and its members</h2>')
w = swap(w, 'Datum Line is the behaviour half, held by nobody who sells cells, media or instruments.</p>',
         'Datum Line is the behaviour half: one repository of every lab&#8217;s control images, held by nobody who sells cells, media or instruments, and joined as a member.</p>')
# 14 Dec 2026: the sentence every document opens from, and the three questions the one map answers, each with the result behind it
w = swap(w, 'and joined as a member.</p>', 'and joined as a member.</p>\n'
         f'<p>{LINE} Three questions open onto that one map. A scientist asks whether her cells look normal, and gets a check on every batch: '
         f'in the replay, {N_OUT} of {N_ALL} batches are outside, in {LABS_OUT} of {LABS} labs (section 3, results/e9). '
         'A model team asks whether its model learned the cells or the lab, and gets a test with whole labs held out: aligned on the map, a model names the compound '
         f'in a lab it never saw {LIFT["mean"] * 100:.1f} AUC points better, in {LIFT["labs_higher"]} labs (results/e21). '
         'A dataset&#8217;s buyer asks whether the data converts, and gets a record that travels with it (proposed, not built). '
         f'One rule holds all three: {RULE[0].lower() + RULE[1:]}</p>')
w = block(w, '<b>Who pays.</b>', '<b>Who joins.</b> Academic labs and cores share their control wells and join free, on every new line (at stake: the paper). Pharma and CRO screening '
          'teams join first as paying members, for a check on every batch and every transfer (at stake: the screen; one line checked late cost about $2.6M in the author&#8217;s '
          'experience: 3 runs a week for 17 weeks at about $50k a run). AI teams join by API, for aligned raw images from every lab, and pay the most. Cell banks and vendors '
          'join for every lot they ship (at stake: the lot and every lab that bought it).')
w = swap(w, 'so the first customer is compared with the field', 'so the first member is compared with the field')
w = swap(w, 'Every upload widens the reference, and', f'Every lab that shares tightens the reference (two references built from one lab each sit {REF_1["mean"]:.1f} '
         f'within-plate spreads apart; from {REF_LABS} labs each, {REF_N["mean"]:.1f}; results/e13), and')
w = swap(w, '<b style="color:#be1e74">Certificate</b><span>U2OS vs JUMP</span>', '<b style="color:#be1e74">Map and check</b><span>U2OS vs JUMP</span>')
w = swap(w, '<b style="color:#14171a">3-site proof</b><span>protocol advice</span>', '<b style="color:#14171a">3-site proof</b><span>first paying members</span>')
r = swap(r, 'labs upload and certificates agree', 'labs share and members pay')
r = swap(r, 'gate &#8594; certificates agree', 'gate &#8594; checks agree')
r = swap(r, 'the certificate needs one cheap stain', 'the check needs one cheap stain')
r = swap(r, 'their certificates agree with independent checks', 'their checks agree with independent ones')
r = swap(r, 'certificates disagree with ground truth', 'checks disagree with ground truth')
r = swap(r, '<td>Certificates that hold up</td>', '<td>Checks that hold up</td>')
r = swap(r, '<td>Paying pilots</td>', '<td>Paying members</td>')
r = swap(r, '<td>Free certificates for contributing labs</td>', '<td>Free membership for contributing labs</td>')
r = swap(r, 'before vendor or alert revenue', 'before AI, dataset or vendor memberships')
_a = r.index('<h2><span class="num">05</span>Revenue model</h2>'); _b = r.index('<p><strong>Unit economics', _a)      # the members of board A15, at its prices
r = (r[:_a] + '<h2><span class="num">05</span>Membership and revenue</h2>\n'
     '<p>Identity testing already has a price: $217 per human STR sample at ATCC [5], $255 with a database search at the Johns Hopkins core [6]. That buys one identity check. '
     'Membership buys a behaviour check on every batch and the repository behind it, so it is priced per cell line per quarter; the quarter is a starting cadence, '
     'and the drift measured so far argues for more often.</p>\n'
     '<div class="tw"><table>\n<thead>\n<tr>\n<th>Member</th>\n<th>Price (proposed)</th>\n<th>What&#8217;s at stake for them</th>\n<th>Role</th>\n</tr>\n</thead>\n<tbody>\n'
     + ''.join(f'<tr>\n<td>{who}</td>\n<td>{price}</td>\n<td>{stake}</td>\n<td>{role}</td>\n</tr>\n' for who, price, stake, role in [
         ('Academic labs and cores', 'free for labs that share their control images; ~$500&#8211;1,000 per line-quarter for a private check', 'the paper', 'grows the map'),
         ('Pharma and CRO screening teams', f'~{price_range("price per line per quarter, $k")} per line-quarter, or a site licence', 'the screen; one late-caught line cost ~$2.6M', 'first revenue'),
         ('AI labs and model builders', 'by API, priced by use; the most', 'a model that fails on another lab&#8217;s cells', 'main revenue'),
         ('Companies that buy cell data', f'~{price_range("price per dataset membership, $k")} per dataset placed on the map', 'data they did not make and must trust', 'data revenue'),
         ('Cell banks and vendors', 'a membership for each line they sell: every lot checked against the field before it ships', 'the lot and every lab that bought it', 'the channel'),
         ('Later: bad-lot alerts', 'part of membership', 'every screen run on a drifting lot', 'only the network can make it')])
     + '</tbody>\n</table></div>\n' + r[_b:])
# 17 Nov 2026: references 1 to 4 (Carta, Waveup) were cited only by the venture passages, which are cut; the three that remain are renumbered
r = swap(r, '; market medians are cited where used.', '.')
r = swap(r, 'Reference 4 is a secondary summary of Carta data; the others are primary.', 'All are primary.')
_a = r.index('<li>Carta. State of Pre-Seed'); _b = r.index('<li>ATCC. FTA Sample Collection Kit', _a)
r = r[:_a] + r[_b:]
assert not re.search(r'\[[1-4]\]', r), 'a marker for a removed reference is still in the roadmap'
for _old, _new in (('[5]', '[1]'), ('[6]', '[2]'), ('[7]', '[3]')):
    assert _old in r, _old
    r = r.replace(_old, _new)
# 14 Dec 2026: the roadmap opens from the same sentence as every document, then says what this page adds
r = swap(r, '<p>The cheapest tests are also the ones that could end the plan,',
         f'<p><strong>{LINE}</strong> This page is the order in which that map gets built, and why a nonprofit builds it: {RULE[0].lower() + RULE[1:]} '
         'The scientist&#8217;s question (do my cells look normal?) is answered first, at phase 1, when three labs upload one line; the model team&#8217;s '
         '(did it learn the cells, or the lab?) at phase 2, with the planted-failure set; the dataset&#8217;s (does this data convert?) is a proposal in the '
         'product vision and not yet a phase.</p>\n<p>The cheapest tests are also the ones that could end the plan,')
# the one choice the three questions leave open: which of them leads. A recommendation, like the rows around it
r = swap(r, '<tr>\n<td>Instrument makers as a channel</td>',
         '<tr>\n<td>Lead with the benchmark, or with the paid check</td>\n<td>revenue from paid checks arrives later</td>\n'
         '<td>the benchmark starts from public data and about 60 plates with planted faults (section 3), and one open call asks for benchmarks and evaluations of biological AI models '
         '(<a href="funders.html">funder brief</a>); the check stays free to the labs whose controls keep it honest</td>\n'
         '<td>the benchmark first; the check free to labs that share</td>\n</tr>\n<tr>\n<td>Instrument makers as a channel</td>')

# ------------------------------------------------------------------ landscape: slide 08 written out from its own list, never a scorecard
from slide08 import ROWS as TOOLS
_a = l.index('<h2>Identity, yes. Behaviour, no.</h2>')
_b = l.index('</table></div>', _a) + len('</table></div>')
l = (l[:_a] + f'<h2>{WORDS.get(len(TOOLS), str(len(TOOLS))).capitalize()} questions, {WORDS.get(len(TOOLS), str(len(TOOLS)))} tools</h2>\n'
     '<p>Slide 08, written out: each tool, the question it answers well, and what it does not see, Datum Line&#8217;s own gaps included. '
     'Use all of them; the last one did not exist.</p>\n<div class="tw"><table>\n<thead>\n<tr><th>Tool</th><th>The question it answers</th><th>Does not see</th></tr>\n'
     '</thead>\n<tbody>\n' + ''.join(f'<tr><td><strong>{t}</strong></td><td>{q}</td><td>{n}</td></tr>\n' for t, q, n in TOOLS)
     + '</tbody>\n</table></div>' + l[_b:])
# the product is a membership (26 Oct); what other tools certify keeps the verb
l = swap(l, "Datum's product is the one thing none of them can sell: a neutral, cross-lab reference for what normal looks like, refreshed on a measured schedule.",
         "Datum's product is the one thing none of them can sell: membership to a neutral, cross-lab repository of what normal looks like, refreshed with every batch a lab shares.")
l = swap(l, 'exactly the coordinate a certificate needs to keep', 'exactly the coordinate the check needs to keep')
l = swap(l, '<td>a certificate per line, per quarter; a baseline on day one for a new line</td>', '<td>free membership: a check on every batch, and a baseline on day one for a new line</td>')
l = swap(l, 'a behaviour line beside identity on one certificate', 'a behaviour line beside identity on one report')
l = swap(l, 'Pitch Datum as the second line on the same certificate a lab already files.', 'Pitch Datum as the second line on the authentication record a lab already files.')
l = swap(l, 'the cheapest possible input to a certificate', 'the cheapest possible input to the check')
l = swap(l, '; that is the coordinate a certificate needs.', '; that is the coordinate the check needs.')
l = swap(l, 'customers and data partners. Their models get better inputs when the plates feeding them are certified.',
         'members and data partners. Their models get better inputs when the plates feeding them are aligned across labs, read by API.')
l = swap(l, 'offer the consortium the certificate as its natural next step', 'offer the repository to the efforts that followed it: new plates checked against the map JUMP built')   # JUMP finished (JUMP FAQ, read 6 Dec 2026)
l = swap(l, 'Certificate is<br>more precise', 'The check is<br>more precise')
l = swap(l, 'and sell the per-lab, per-quarter certificate.', 'and sell membership: the check on every batch and the aligned images.')
l = swap(l, 'first certificates are for lines JUMP already covers (U2OS)', 'first members work on lines JUMP already covers (U2OS)')
l = swap(l, '<td>only untreated control images leave the lab; no compounds, no results</td>', '<td>only untreated control images are shared; no compounds, no results; or, proposed, the check runs in-house and only control-well summaries leave</td>')
l = swap(l, '<td>target customers</td>', '<td>first paying members</td>')

# ------------------------------------------------------------------ landscape: pooled-data efforts, checked 6 Dec 2026
# Each effort gets the question it answers and what it does not cover, from its own pages read that day. Public page:
# no effort is named as a partner or a channel here; that reading lives in the private judge Q&A.
_POOLED_REFS = [   # (key, entry); numbered after the page's existing sources, in order of first citation
    ('jump_faq', 'JUMP-Cell Painting Consortium: frequently asked questions. <a href="https://jump-cellpainting.broadinstitute.org/more-info">jump-cellpainting.broadinstitute.org/more-info</a>'),
    ('oasis', 'OASIS Consortium (HESI and the Broad Institute): about us. <a href="https://oasisconsortium.org/about-us/">oasisconsortium.org/about-us</a>'),
    ('oasis_cpd', 'OASIS Consortium: OASIS compounds. <a href="https://oasisconsortium.org/oasis-compounds/">oasisconsortium.org/oasis-compounds</a>'),
    ('vista', 'VISTA Consortium (Broad Institute): home and partners. <a href="https://vista-consortium.broadinstitute.org/partners">vista-consortium.broadinstitute.org/partners</a>'),
    ('euos', 'Wolff C, et al. Morphological profiling data resource enables prediction of chemical compound properties. <i>iScience</i> 28(5):112445, 2025. '
             '<a href="https://doi.org/10.1016/j.isci.2025.112445">doi:10.1016/j.isci.2025.112445</a>; EU-OPENSCREEN release: '
             '<a href="https://www.eu-openscreen.eu/resources/eu-openscreen-news/ansicht/eu-openscreen-consortium-releases-first-open-source-cell-painting-dataset.html">first open-source Cell Painting dataset</a>'),
    ('aisb', 'Apheris: AI Structural Biology (AISB) Network. <a href="https://www.apheris.com/networks/aisb">apheris.com/networks/aisb</a>'),
    ('admet', 'Apheris: Apheris launches ADMET Network, 25 Feb 2026. <a href="https://www.apheris.com/resources/apheris-launches-admet-network">apheris.com/resources/apheris-launches-admet-network</a>'),
    ('abdev', 'Apheris: Antibody Developability Consortium, with Ginkgo Datapoints. <a href="https://www.apheris.com/networks/antibody-developability-consortium">apheris.com/networks/antibody-developability-consortium</a>'),
    ('vcn', 'Apheris: Virtual Cell Network. <a href="https://www.apheris.com/networks/virtual-cell-network">apheris.com/networks/virtual-cell-network</a>'),
    ('tunelab', 'Eli Lilly and Company: Lilly launches TuneLab platform, 9 Sep 2025. <a href="https://investor.lilly.com/news-releases/news-release-details/lilly-launches-tunelab-platform-give-biotechnology-companies">investor.lilly.com</a>'),
    ('openadmet', 'UCSF: a gift to help scientists predict how drugs behave in the body (OpenADMET), Sep 2026. <a href="https://www.ucsf.edu/news/2026/09/432621/gift-help-scientists-predict-how-drugs-behave-body">ucsf.edu</a>; '
                  '<a href="https://openadmet.org/">openadmet.org</a>'),
    ('polaris', 'Polaris: Datasets 101 and certified datasets. <a href="https://polaris-hub.vercel.app/datasets-101">polaris-hub.vercel.app/datasets-101</a>; <a href="https://polarishub.io/">polarishub.io</a>'),
    ('ligand', 'IHI: LIGAND-AI project factsheet. <a href="https://www.ihi.europa.eu/projects-results/project-factsheets/ligand-ai">ihi.europa.eu</a>; SGC launch release, 20 Jan 2026: '
               '<a href="https://www.thesgc.org/news/ihi-project-ligand-ai-launches-advance-artificial-intelligence-ai-driven-drug-discovery">thesgc.org</a>'),
]
def pooled_efforts(l):
    """Add the pooled-data section, its sources and the movers that follow JUMP; returns the landscape."""
    sources = l[l.index('<h2>Sources</h2>'):]
    old_list = sources[sources.index('<ol>'):sources.index('</ol>')]
    first_new_ref = old_list.count('<li') + 1
    last_dated_ref = old_list.count('<li') - old_list.count('<li id="L')   # the market reports L1 to L4 came later and keep no date here
    ref = {k: first_new_ref + i for i, (k, _) in enumerate(_POOLED_REFS)}
    cite = lambda *keys: ''.join(f'[{ref[k]}]' for k in keys)
    efforts = [   # (effort, the question it answers, does not cover)
        (f'OASIS: HESI and the Broad, since July 2023 {cite("oasis", "oasis_cpd")}',
         'Can Cell Painting, transcriptomics and proteomics together predict liver safety? About 1,500 shared compounds, sold pre-plated.',
         'a check on one lab&#8217;s own batches; it is a study with a fixed compound list'),
        (f'VISTA: the Broad and Toronto, with Ono and GSK {cite("vista")}',
         'Which approved drugs correct the cell phenotypes of rare-disease variants, tested in pooled image screens?',
         'other labs&#8217; controls; its images come from one platform'),
        (f'EU-OPENSCREEN Cell Painting, four sites {cite("euos")}',
         'What do known bioactive compounds do to two common cell lines, imaged at four sites under one optimised protocol? Over 100,000 compounds were planned for 2025.',
         'labs outside its sites, and an ongoing check after the dataset is published'),
        (f'Apheris networks {cite("aisb", "admet", "abdev", "vcn")}',
         'Can companies train one better model on data none of them can share? Structure (nine pharma companies; five fine-tuned OpenFold3 with only model parameters leaving each), '
         'ADMET (from Feb 2026) and antibody developability (with Ginkgo Datapoints, members named Sep 2026); a virtual-cell network is listed.',
         'no stated check that members&#8217; assays agree before training; the antibody consortium makes all of its data with one provider, to one set of protocols'),
        (f'Lilly TuneLab {cite("tunelab")}',
         'Can a biotech use models trained on Lilly&#8217;s drug disposition and safety data without exposing its own? Partners contribute training data in return.',
         'cell images; no stated check of how a partner&#8217;s data compare with Lilly&#8217;s'),
        (f'OpenADMET {cite("openadmet")}',
         'Can open data, open models and blind challenges make ADMET prediction hold up in live projects? $15M from the OpenAI Foundation, Sep 2026, after an ARPA-H start.',
         'cell images, or drift between the labs that use the models'),
        (f'Polaris {cite("polaris")}',
         'Is this dataset clean and this benchmark sound? It certifies datasets against curation checks, reviewed in the open.',
         'whether two labs&#8217; data agree; it checks a dataset, not the labs behind it'),
        (f'LIGAND-AI: IHI, led by Pfizer and the SGC, Jan 2026 {cite("ligand")}',
         'Which small molecules bind which human proteins? Over 2,000 proteins screened, over 2 trillion open datapoints, 18 partners, more than &#8364;60M over five years.',
         'cells or images; it measures binding'),
    ]
    section = ('<h2>Pooled data efforts are multiplying; none of these checks a lab against the field</h2>\n'
               f'<p>Since JUMP finished {cite("jump_faq")}, cell imaging consortia, cross-company model networks and open data projects have multiplied. Each answers a real question. '
               'None of the pages read for this table, on 6 Dec 2026, describes an ongoing check of one lab&#8217;s control cells against other labs, or a measure of which data fit a given model.</p>\n'
               '<div class="tw"><table>\n<thead>\n<tr><th>Effort</th><th>The question it answers</th><th>Does not cover</th></tr>\n</thead>\n<tbody>\n'
               + ''.join(f'<tr><td><strong>{e}</strong></td><td>{q}</td><td>{n}</td></tr>\n' for e, q, n in efforts)
               + '</tbody>\n</table></div>\n<ul>\n'
               '<li><strong>What they prove:</strong> companies will pool, under rules that keep raw data at home.</li>\n'
               '<li><strong>What they don&#8217;t do:</strong> say whether a lab&#8217;s control cells sit where everyone else&#8217;s do, or which data fit a given model.</li>\n'
               '<li><strong>Relationship to Datum:</strong> complements. A pooled model is only as good as the agreement between the labs feeding it. '
               'Datum Line&#8217;s proposed in-house mode keeps the same rule: only control-well summaries leave a company; the raw images stay.</li>\n</ul>\n')
    l = swap(l, '<h2>Standards bodies and reference materials</h2>', section + '<h2>Standards bodies and reference materials</h2>')
    sources_end = l.index('</ol>', l.index('<h2>Sources</h2>'))
    l = l[:sources_end] + ''.join(f'<li>{e}</li>\n' for _, e in _POOLED_REFS) + l[sources_end:]
    l = swap(l, '<p>Checked through web search on 22 Sept 2026; vendor claims are the vendors\' own pages.</p>',
             f'<p>Sources 1 to {last_dated_ref} were checked through web search on 22 Sept 2026; sources {first_new_ref} to {first_new_ref + len(_POOLED_REFS) - 1} were read on their own pages on 6 Dec 2026. '
             'Vendor claims are the vendors\' own pages.</p>')
    # JUMP finished; OASIS and VISTA followed it (JUMP FAQ, read 6 Dec 2026)
    l = swap(l, '<td>public data in use; no agreement</td>', f'<td>consortium finished; data public since Nov 2022 and in use {cite("jump_faq")}; no agreement</td>')
    l = swap(l, '<td>JUMP or the Broad</td>\n<td>publish controls as an atlas</td>\n<td>welcome: an atlas is not a refreshed, per-lab service; partner and build on it</td>',
             '<td>OASIS, VISTA or the Broad</td>\n<td>publish reference profiles from a study</td>\n<td>welcome: a study&#8217;s profiles are not a refreshed check on every lab&#8217;s batches; build on them</td>\n</tr>\n<tr>\n'
             '<td>A cross-company model network, or a data factory</td>\n<td>add quality control inside its network, or make all data at one site</td>\n'
             '<td>a check inside one network or one site; it cannot place the labs outside it, and the field-wide map stays neutral and open</td>')
    return l


l = pooled_efforts(l)

# ------------------------------------------------------------------ landscape: what arrived since September, checked 14 Dec 2026
# Same form as the pooled-data table: each effort gets the question it answers and what it does not cover, from its own page read
# that day. Public page: nobody is named as a partner or a channel. A figure that came only from a search result is left out
# (NIH's contract total, Medra's total raised).
_DEC_REFS = [   # (key, entry); numbered after the page's existing sources, in order of first citation
    ('vbi', 'Biohub, U.S. Department of Energy and partners: International cross-sector collaboration commits nearly $2 billion to build foundational data for AI models '
            'to predict and treat disease, 7 Oct 2026. <a href="https://www.newswise.com/doescience/international-cross-sector-collaboration-commits-nearly-2-billion-to-build-foundational-data-for-ai-models-to-predict-and-treat-disease">newswise.com</a>'),
    ('arc', 'Arc Institute: The 2026 Virtual Cell Challenge: predicting perturbation responses in cell contexts a model has never seen, 20 Aug 2026. '
            '<a href="https://arcinstitute.org/news/virtual-cell-challenge-2026">arcinstitute.org</a>'),
    ('cellvoyant', 'SelectScience: CellVoyant launches new online predictive cell analytics platform to fast-track drug development, 6 Jan 2026. '
                   '<a href="https://www.selectscience.net/article/cellvoyant-launches-new-online-predictive-cell-analytics-platform-to-fast-track-drug-development">selectscience.net</a>'),
    ('stately', 'Stately Bio: Stately Bio raises $12M seed to develop next generation regenerative medicines with ML-powered cellular imaging platform, press release, 2 May 2025. '
                '<a href="https://www.vcaonline.com/news/2025050201/stately-bio-raises-12m-seed-to-develop-next-generation-regenerative-medicines-with-ml-powered-cellular-imaging-platform/">vcaonline.com</a>'),
    ('precigenetics', 'R&amp;D World: Why the techbio Precigenetics aims to swap cell autopsies with live-cell measurement, 22 Apr 2026. '
                      '<a href="https://www.rdworldonline.com/why-the-techbio-precigenetics-aims-to-swap-cell-autopsies-with-live-cell-measurement/">rdworldonline.com</a>'),
    ('lila', 'Reuters: AI lab Lila Sciences tops $1.3 billion valuation with new Nvidia backing, 14 Oct 2025. '
             '<a href="https://finance.yahoo.com/news/exclusive-ai-lab-lila-sciences-101645837.html">finance.yahoo.com</a>'),
    ('medra', 'Medra: Medra raises $52 million Series A to build physical AI scientists, press release. Business Wire release 20251211748411 (11 Dec 2025 by its number). <a href="https://www.businesswire.com/news/home/20251211748411/en">businesswire.com</a>'),
    ('rosalind', 'OpenAI: Introducing new capabilities to GPT-Rosalind, 3 Jun 2026, updated 11 Sep 2026. '
                 '<a href="https://openai.com/index/introducing-new-capabilities-to-gpt-rosalind">openai.com</a>'),
    ('claudesci', 'Anthropic: Claude Science, an AI workbench for scientists, is now available, 30 Jun 2026, edited 3 Dec 2026. '
                  '<a href="https://anthropic.com/news/claude-science-ai-workbench">anthropic.com</a>'),
    ('fda', 'U.S. Food and Drug Administration: Nonclinical testing terminology, direct final rule. Federal Register 91 FR 59988, 22 Sep 2026. '
            '<a href="https://www.federalregister.gov/documents/2026/09/22/2026-19350/nonclinical-testing-terminology">federalregister.gov</a>'),
    ('nihsom', 'National Institutes of Health: NIH Standardized Organoid Modeling (SOM) Center. <a href="https://www.nih.gov/som">nih.gov/som</a>'),
]
def since_september(l):
    """Add the sentence the documents open from, the table of what arrived since September with its sources, and the rules that
    moved toward cells; returns the landscape."""
    sources = l[l.index('<h2>Sources</h2>'):]
    old_list = sources[sources.index('<ol>'):sources.index('</ol>')]
    first_new_ref = old_list.count('<li') + 1
    ref = {k: first_new_ref + i for i, (k, _) in enumerate(_DEC_REFS)}
    cite = lambda *keys: ''.join(f'[{ref[k]}]' for k in keys)
    efforts = [   # (effort, the question it answers, does not cover)
        (f'Biohub&#8217;s Virtual Biology Initiative, with DOE, NIH, Google DeepMind, Isomorphic Labs and Meta {cite("vbi")}',
         'Can open data, built at national scale, train models that predict and treat disease? $1.8B in funding, data and computing, announced 7 Oct 2026; '
         'the technology it funds includes microscopy that images millions to billions of cells in living tissue.',
         'a stated check that cells from different labs agree; the release names shared standards and identifiers for the data'),
        (f'Arc Institute&#8217;s Virtual Cell Challenge {cite("arc")}',
         'Can a model predict a gene knockdown&#8217;s effect in cell lines it has never seen perturbed? Six cell lines and no training set in 2026; '
         'over 1,200 teams submitted in the first round.',
         'images, or the labs behind the data; every measurement is the institute&#8217;s own'),
        (f'CellVoyant FateView {cite("cellvoyant")}',
         'From one white-light image, which markers do these cells carry and how will they differentiate? An online tool for developers of cell-based therapies, launched Jan 2026.',
         'what a forecast is compared against; the page read describes no reference data'),
        (f'Stately Bio {cite("stately")}',
         'Which cells in a living culture are which, read without labels, for its own stem-cell therapies? A $12M seed, May 2025.',
         'a reference shared between labs; the release compares against flow cytometry and immunofluorescence'),
        (f'Precigenetics {cite("precigenetics")}',
         'What is a living cell&#8217;s chemistry doing over time, read without fluorescent labels? A full spectrum at every pixel; toxicity screens come first.',
         'other labs or instruments; it reads cells on a room-scale optical system of its own'),
        (f'Automated labs: Lila Sciences, Medra {cite("lila", "medra")}',
         'Can a lab run experiments end to end with few or no hands at the bench? Lila had raised $550M by Oct 2025 and plans to sell access to its models and automated labs; Medra raised a $52M Series A in Dec 2025.',
         'whether its cells look like anyone else&#8217;s; neither page read describes a check against other labs'),
        (f'Models that work in the lab: GPT-Rosalind, Claude Science {cite("rosalind", "claudesci")}',
         'Can a model plan, troubleshoot and analyse real lab work? OpenAI reports 63.2% for GPT-Rosalind on LabWorkBench, a test of real wet-lab protocols, against 55.8% for GPT-5.5; Claude Science connects a lab&#8217;s own models, datasets and pipelines.',
         'the cells themselves: a model reads the data it is handed, and neither page read mentions microscope images'),
    ]
    section = ('<h2>Models that read cells, labs that run themselves; none describes a check against other labs</h2>\n'
               '<p>Two public efforts on virtual cells and three kinds of newcomer now sit around cell data: models that read unstained cells, '
               'labs that run themselves, and models that work beside scientists. Each answers a real question. None of the pages read for this table, on 14 Dec 2026, describes a check of one lab&#8217;s control cells against other labs.</p>\n'
               '<div class="tw"><table>\n<thead>\n<tr><th>Effort</th><th>The question it answers</th><th>Does not cover</th></tr>\n</thead>\n<tbody>\n'
               + ''.join(f'<tr><td><strong>{e}</strong></td><td>{q}</td><td>{n}</td></tr>\n' for e, q, n in efforts)
               + '</tbody>\n</table></div>\n<ul>\n'
               '<li><strong>What they prove:</strong> images of living cells are multiplying, and more of the bench is run by machines.</li>\n'
               '<li><strong>What they don&#8217;t do:</strong> say whether one lab&#8217;s cells sit where another&#8217;s do.</li>\n'
               f'<li><strong>Relationship to Datum:</strong> complements. A model trained on one company&#8217;s cells is safe only on cells like them: on public data a classifier names the lab behind a DMSO well {ACC} of the time, against {CHANCE} by chance, so every lab is its own distribution. A lab with nobody at the bench '
               'still has to ask whether its cells look normal. Proposed: the map answers both from control wells, as a range check for any image model and as a call a pipeline makes on every run.</li>\n</ul>\n')
    l = swap(l, '<h2>Standards bodies and reference materials</h2>', section + '<h2>Standards bodies and reference materials</h2>')
    l = swap(l, '<li><strong>Open question:</strong> whether a phenotypic reference material',
             f'<li><strong>The rules are moving toward cells:</strong> the FDA&#8217;s direct final rule replacing &#8220;animal&#8221; with &#8220;nonclinical&#8221; in its drug and biologic regulations, so that methods using no animals are covered, '
             f'is set to take effect on 4 Feb 2027 and adds no new requirement {cite("fda")}; NIH&#8217;s Standardized Organoid Modeling Center aims to cut variability between labs, because most organoid models are made by trial and error and are hard to '
             f'reproduce across labs {cite("nihsom")}. An assay that stands in for an animal study has to give one answer in two labs.</li>\n'
             '<li><strong>Open question:</strong> whether a phenotypic reference material')
    sources_end = l.index('</ol>', l.index('<h2>Sources</h2>'))
    l = l[:sources_end] + ''.join(f'<li>{e}</li>\n' for _, e in _DEC_REFS) + l[sources_end:]
    l = swap(l, 'were read on their own pages on 6 Dec 2026. ',
             f'were read on their own pages on 6 Dec 2026, and sources {first_new_ref} to {first_new_ref + len(_DEC_REFS) - 1} on 14 Dec 2026. ')
    # the sentence every document opens from, before the table whose fourth column says what each tool compares cells with today
    l = swap(l, 'refreshed with every batch a lab shares.</p>',
             f'refreshed with every batch a lab shares.</p>\n<p><strong>{LINE}</strong> Without that map, three questions go unanswered: a scientist&#8217;s (do my cells look normal?), a model team&#8217;s (did it learn the cells, or the lab?) and a dataset&#8217;s (does this data convert?). The fourth column of the table below is what each tool compares cells with today.</p>')
    # the strongest case against a separate organization: a neutral, funded effort adds the check itself. It gets a row in "who could move" and in the risks.
    l = swap(l, '<td>a check inside one network or one site; it cannot place the labs outside it, and the field-wide map stays neutral and open</td>\n</tr>',
             '<td>a check inside one network or one site; it cannot place the labs outside it, and the field-wide map stays neutral and open</td>\n</tr>\n'
             f'<tr>\n<td>A national open data effort, such as the Virtual Biology Initiative {cite("vbi")}</td>\n<td>add a cross-lab check to its own data commons</td>\n'
             '<td>welcome: the check then exists, held by a neutral party, which is the aim. Offer the method and the public evidence, and build on its standards; '
             'a separate organization is needed only for what the commons leaves out, such as an outside lab&#8217;s next batch</td>\n</tr>')
    l = swap(l, '<tr>\n<td>Nobody pays until someone requires it</td>',
             f'<tr>\n<td>A neutral, funded effort adds the check itself</td>\n<td>$1.8B is committed to open foundational data for AI models, with shared standards and common identifiers {cite("vbi")}; '
             'its release describes no cross-lab check, and it could add one</td>\n'
             '<td>then the field has its check, which is the aim: offer the method and the evidence, and build on its standards. The first tests run on public data before any money is raised, '
             'so they are useful either way</td>\n</tr>\n<tr>\n<td>Nobody pays until someone requires it</td>')
    return l


l = since_september(l)

# ------------------------------------------------------------------ product vision: a membership to the repository
def product_vision(v0):
    """The product vision, written whole around membership to the repository, which is the product:
    labs join free by sharing and keep a share, screening teams pay first,
    AI teams pay the most by API, and the check on every batch is a member feature.

    Keeps the original head, the habit loop and the magic moments; every number is read from results/, is a
    numbered public figure in figures/worth.py, or is a proposed price in appendix.MARKET."""
    import sys
    sys.path.insert(0, 'figures')
    from worth import DEALS, SITES, REFS
    plates_all = sum(x['n_plates'] for x in replay.values())
    raw, field = BETWEEN['raw'], BETWEEN['field']
    top = LB['by_lab'][0]
    line, dataset, bench = (price_range(k) for k in ('price per line per quarter, $k', 'price per dataset membership, $k', 'membership per partner per year, $k'))
    table = lambda head, rows: ('<div class="tw"><table>\n<thead>\n<tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>\n</thead>\n<tbody>\n'
                                + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>\n' for r in rows) + '</tbody>\n</table></div>\n')
    loop = lambda n, title, phases, back: (f'<figure><div class="fighead"><span class="fn">Fig. {n}</span> {title}</div>\n<div class="loop4">'
                                           + '<div class="arr">&#8594;</div>'.join(f'<div class="ph{" hot" if hot else ""}"><b>{a}</b><span class="ln">{b}</span></div>' for a, b, hot in phases)
                                           + f'</div>\n<div class="loopback">{back}</div></figure>\n')
    habit = v0[v0.index('<h2><span class="num">01</span>The habit loop</h2>'):v0.index('<h2><span class="num">03</span>The revenue loop</h2>')]
    habit = habit.replace('<span class="num">01</span>The habit loop', '<span class="num">03</span>The habit loop').replace('<span class="num">02</span>Six magic moments', '<span class="num">04</span>Six magic moments')
    habit = habit.replace('<span class="fn">Fig. 1</span>', '<span class="fn">Fig. 3</span>')      # 14 Dec 2026: the three questions are Fig. 1, so the path, the habit and the membership loop move down one
    habit = swap(habit, '<strong>The certificate as currency</strong>', '<strong>The check as currency</strong>')
    habit = swap(habit, 'ordered by when a new customer meets it', 'ordered by when a new member meets it')
    # 14 Dec 2026: the vision opens on the question a scientist asks, says the one sentence, and shows the three questions the map answers
    shown = [f'public data: {N_OUT} of {N_ALL} batches off the map (results/e9)',                  # what stands behind each question today
             f'public data: +{LIFT["mean"] * 100:.1f} AUC points in a lab the model never saw (results/e21)',
             'proposed, not built (section 06)']
    doors = ('<figure><div class="fighead"><span class="fn">Fig. 1</span> One map answers three questions, and a nonprofit holds it</div>\n<div class="doors3">'
             + ''.join(f'<div class="ph{" hot" if k == 0 else ""}"><span class="who">{who}</span><b>&#8220;{q}&#8221;</b>'
                       f'<span class="ln">gets {gets}</span><span class="ln">brings {brings}</span><span class="ev">{shown[k]}</span></div>' for k, (who, q, gets, brings) in enumerate(DOORS))
             + '</div>\n<div class="loopback">&#8595; one map: every lab&#8217;s control wells in one frame, open, refreshed with every batch a lab shares</div>\n'
             f'<figcaption>The rule: {RULE[0].lower() + RULE[1:]} A nonprofit holds the map (<a href="fro.html">the FRO page</a>). Pink is one lab&#8217;s own question; '
             'the last line of each card is what stands behind it today.</figcaption></figure>\n')
    body = (
        '<h2>Vision</h2>\n'
        '<p>Every scientist with cell images asks the same question most days: do my cells look normal? The honest reply is: compared with whom? '
        'A lab can only compare against its own images, and the public ones do not line up from lab to lab (section 01). '
        f'<strong>{LINE}</strong></p>\n'
        + doors +
        '<p>Every lab that images cells should know where its cells sit among everyone else&#8217;s, and every dataset made from cells should carry that answer with it. '
        'Datum Line is one shared repository of raw cell images from every lab, on one map, and the product is a membership to it. Labs join free by sharing the '
        'control images they already take, and keep a share of what their data earns. Teams that use the data pay: screening teams first, for a check on every batch '
        'they run; AI teams the most, for aligned images from every lab by API. The arrow after that is left open on purpose.</p>\n'
        '<p>The habit comes first, the way Strava&#8217;s segments place a run among everyone who ran the same stretch of road. Here the road is the cell line, '
        'and the field is every lab that ran it. Everything below serves one rule: <strong>uploading must be effortless, and the answer must be worth looking at.</strong></p>\n'
        '<h2><span class="num">01</span>Why now</h2>\n'
        f'<p><b>Cell data has a price.</b> {DEALS[0][1]} [{DEALS[0][2]}] {DEALS[1][1]} [{DEALS[1][2]}] {DEALS[2][1]} [{DEALS[2][2]}]</p>\n'
        f'<p><b>Cell data does not convert.</b> EU-OPENSCREEN ran one Cell Painting protocol at {SITES["n_sites"]} sites, with {SITES["supplied"]} supplied centrally. '
        f'Within a site, {SITES["within"][0]} to {SITES["within"][1]}% of compounds replicate; across sites, {SITES["across"][0]} to {SITES["across"][1]}% pair, '
        f'and the authors call the profiles &#8220;{SITES["quote"]}&#8221; [{SITES["ref"]}]. On the public JUMP data, a classifier names the lab from untreated wells '
        f'alone at {ACC} against {CHANCE} chance. Whoever makes cell data comparable sets its exchange rate.</p>\n'
        '<h2><span class="num">02</span>The path</h2>\n'
        + loop(2, 'A starting point, not an end state', [('Map', 'open &#183; today', True), ('Members', 'screening teams &#183; next', False),
                                                      ('API', 'AI teams &#183; then', False), ('Journals &#8230;', 'raw images with every paper; the rest left open', False)],
               'each stage pays for the next, and none is promised a date')
        + table(['Stage', 'What it is', 'Who pays', 'What has to be true', 'Status'], [
            ['<strong>Map</strong>', 'every lab&#8217;s untreated wells placed on one map; the box, the code and the public reference', 'nobody: open, and never crippled',
             'labs upload the controls they already image', f'today: {LABS} labs, {N_ALL} batches, {plates_all:,} plates of public data'],
            ['<strong>Members</strong>', 'the repository, and a check on every batch: where the cells sit, which lab they look like, what moved',
             f'teams that screen all year, {line} per cell line per quarter; companies that buy cell data, {dataset} per dataset',
             'the map holds for the line', 'next: the first paying member, a screening team; prices proposed on board A15'],
            ['<strong>API</strong>', 'aligned raw images from every lab, each traced to the lab that made it', 'AI labs and model builders, by use, and the most; each lab gets a share',
             'labs choose to share; the map makes labs agree', 'then'],
            ['<strong>&#8230;</strong>', 'what the map makes possible next: journals asking for raw control images with every paper, alerts when a lot drifts across labs, a graded benchmark, models trained on every lab&#8217;s controls; a range check for any image model, which says whether a lab&#8217;s cells sit inside what the model has seen; and the check as a call a pipeline or an agent makes on every run', '', '', 'open']])
        + habit
        + '<h2><span class="num">05</span>Membership</h2>\n'
        '<p>Membership is access to the repository for a period, not ownership of the data. A lab that shares joins free; everyone else pays by how they use it. '
        'The check on every batch is what screening teams pay for first; aligned images from every lab are what AI teams pay the most for. '
        'A biotech&#8217;s first step costs nothing: a backup of its raw images, off-site and immutable, the kind one cyber insurer asks for, encrypted with its own key; '
        'its control wells join the map when it chooses.</p>\n'
        + loop(4, 'Every membership pays the labs that made the data', [('A lab shares', 'its untreated wells, opt-in, credited by name on the map', False),
                                                                ('The map checks', 'where the cells sit, which lab they look like, what moved', False),
                                                                ('Members subscribe', 'screening teams per cell line, AI teams by API', True),
                                                                ('The lab keeps a share', 'of every membership, for as long as its data is used', False)],
               '&#8634; every lab that shares widens the map, and a wider map makes every check sharper')
        + table(['Who joins', 'What membership gives', 'Price, proposed', 'Role'], [
            ['labs and core facilities', 'the repository and the map; a check on every batch; the leaderboard', 'free: sharing controls earns it', 'the map'],
            ['biotech companies', 'their raw images backed up off-site and immutable, private to them; their controls join the map when they choose', 'free', 'the hook'],
            ['teams that run cell screens all year', 'a check on every batch they run, against every lab on the same line', f'{line} per cell line per quarter', 'first revenue'],
            ['AI labs and model builders', 'aligned raw images from every lab, by API', 'the most: priced by use, not yet set', 'main revenue'],
            ['companies that buy cell data', 'each dataset they buy, placed on the map', f'{dataset} per dataset', 'data revenue'],
            ['benchmark partners', 'a test set with faults planted on purpose', f'{bench} per year', 'the standard']])
        + table(['What members get', 'Why it is worth paying for'], [
            ['<strong>The check</strong>', f'the comparison a lab cannot make alone: on the public data, {N_OUT} of {N_ALL} batches sat off the map, in {LABS_OUT} of {LABS} labs (results/e9)'],
            ['<strong>Aligned data</strong>', f'it converts: on the map, agreement between labs on the same drugs goes from {raw:.2f} to {field:.2f} (board A14)'],
            ['<strong>Early access</strong>', f'a window before data goes public, which consortia already sell: a year, at the virtual-cell initiative [{DEALS[2][2]}]'],
            ['<strong>The benchmark</strong>', 'one question asked of any model: did it learn the cells, or the lab? AI labs and model builders graded on planted faults, with a cell-count baseline on every task (board A16), and on whole labs held out (results/e21)']])
        + '<p><b>What never gets sold.</b> A lab&#8217;s treated data, its results, its name without consent, a ranking of instruments, or a verdict for hire. '
        'Membership buys access and the check; it never buys a better verdict. Prices and shares are proposals (boards A15 and A22) until the first partner labs and the first members set them.</p>\n'
        '<h2><span class="num">06</span>Trust, without the token</h2>\n'
        '<p>The open-science half of the product, and the reason a lab would share.</p>\n'
        + table(['Promise', 'How', 'Status'], [
            ['<strong>Control wells only</strong>', 'nothing else is shared: no compound, no target, no result; the frame is applied on the lab&#8217;s side', 'today'],
            ['<strong>An in-house mode</strong>', 'for a company whose images cannot leave: the check runs inside the company, only summaries of its control wells leave, and the raw images stay', 'proposed'],
            ['<strong>A private backup</strong>', 'raw images a company backs up with us are encrypted with its own key; Datum Line cannot read them', 'proposed'],
            ['<strong>Every lab leaves a fingerprint</strong>', f'{ACC} of untreated wells name their own lab on plates the model never saw, so a dataset claimed from one lab and made in another is caught', 'today'],
            ['<strong>Signed and timestamped</strong>', 'every check signed, its fingerprint written to a public log: anyone can verify it, nobody can backdate it; a blockchain is one such log, not a requirement', 'proposed'],
            ['<strong>The lab keeps its data</strong>', 'sharing is a choice and can be withdrawn; a share of every membership goes to the lab that made the data', 'proposed'],
            ['<strong>Known members</strong>', 'members verified at sign-up; unusual access flagged; every access in a log the members can read', 'proposed'],
            ['<strong>Open code and data</strong>', 'the code is MIT on GitHub, the public data is JUMP&#8217;s under CC0, and every number comes from a script anyone can rerun', 'today'],
            ['<strong>Low risk by design</strong>', 'images of cell lines: no human genetic data and no pathogen data; the map holds untreated wells only', 'today']])
        + '<p>For a decentralized-science audience this is the point: open data, verifiable records and contributor upside, without a token to speculate on and without '
        'betting on anyone&#8217;s results.</p>\n'
        '<h2><span class="num">07</span>The game</h2>\n'
        f'<p>Every batch a lab sends is ranked against every batch the field has seen, on its untreated wells alone: how typical the cells are, how alike the plates are, '
        f'how steady the lab is from batch to batch, and cells per well against the field. Nothing in the score touches a treated well or a result, so the only way to climb '
        f'is better culture and imaging practice. On the public data, {lab_label(top["lab"])} holds the field&#8217;s longest streak, {top["streak"]["longest"]} batches '
        f'(results/e14). A lab sees its rank, its personal best, its streak and the lab to beat.</p>\n'
        + table(['Do', 'Don&#8217;t', 'Why'], [
            ['rank practice, never results', 'rank a lab&#8217;s results or its drugs', 'the only way up is better culture and imaging'],
            ['labs are numbers until they choose a name', 'publish a lab&#8217;s name or rank without consent', 'shame makes labs hide their worst plates, which teach the field most'],
            ['credit for uploading flagged plates', 'penalise a batch for sitting off the map', 'a failure uploaded is worth more than a success'],
            ['explain every flag with cells and a likely fix', 'show a bare red dot', 'a verdict without a reason reads as judgement'],
            ['let the instrument trigger uploads', 'send nudges to protect a streak', 'the reward is the answer, not the visit']])
        + '<h2><span class="num">08</span>Metrics</h2>\n'
        '<p>North star: the share of a lab&#8217;s plates that upload with no human action. If it is high, the loop turns; if people have to remember, nothing else matters.</p>\n'
        + table(['Metric', 'What it tells you'], [
            ['automatic upload share', 'the habit exists without effort'],
            ['flagged plates uploaded, not deleted', 'labs trust the product with bad news'],
            ['labs per line, lines per lab', 'the map is widening'],
            ['labs sharing to the repository', 'labs trust the repository with their data'],
            ['paying members, and how many renew', 'membership is worth paying for, again'],
            ['share of each membership paid to the lab', 'contributors are earning, so more will share'],
            ['checks cited outside the lab', 'the check has become currency']])
        + '<h2><span class="num">09</span>What could go wrong</h2>\n'
        + table(['Risk', 'Why it is real', 'Answer'], [
            ['cold start', 'no map without labs, no labs without a map', 'seed from JUMP&#8217;s public controls; U2OS first, any other line from its first batch'],
            ['labs will not share', 'data is a lab&#8217;s edge, and pharma data is intellectual property', 'a lab that keeps its images private still gets the check, as a paying member, the way screening teams do; sharing is free, optional and pays the lab'],
            ['AI teams train on public data for free', 'JUMP and other public sets are open to anyone', 'the open map stays free; members pay for what public data lacks: every lab aligned, new batches as labs share them, the lab behind every image'],
            ['public data must stay free', 'NIH-funded labs must share the data behind their findings', 'charge members for the check, alignment and compute, never for access to data a lab owes the public'],
            ['buyers want designed data at scale', 'the deals above buy factories and consortia, not leftovers', 'place factory and consortium data on the map too; the benchmark grades their models'],
            ['a platform builds its own map', 'phenomics companies hold the most images', 'no one can check their own drift against themselves; the reference has to be neutral and open'],
            # 14 Dec 2026: the one mover the neutrality answer does not cover
            ['a neutral, funded effort adds the check itself', 'the $1.8B initiative above is building open data with shared standards and common identifiers, and could add a cross-lab check (<a href="landscape.html">landscape</a>, source 35)', 'then the field has its check, which is the aim: offer the method and the public evidence, and build on its standards; what a pool of its own data leaves out is an outside lab&#8217;s next batch']])
        + '<h2>References</h2>\n<ol>\n<li value="7">Chandrasekaran SN, et al. JUMP Cell Painting dataset. <em>bioRxiv</em>, 2023.</li>\n'
        + ''.join(f'<li value="{k}">{v}</li>\n' for k, v in REFS.items()) + '</ol>\n')
    a = v0.index('</header>') + len('</header>')
    b = v0.index('</main>')
    v = v0[:a] + body + v0[b:]
    v = swap(v, '</head>', '<style>.doors3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:4px 0 0}'
             '@media (max-width:640px){.doors3{grid-template-columns:1fr}}'
             ".doors3 .who{font-family:'IBM Plex Mono',Menlo,monospace;font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}"
             '.doors3 .hot .who{color:var(--acc)}.doors3 b{font-size:17px}.doors3 .ln{flex-grow:0}'
             ".doors3 .ev{font-family:'IBM Plex Mono',Menlo,monospace;font-size:13px;line-height:1.45;color:var(--mute);margin-top:4px}</style></head>")      # the three cards of Fig. 1, stacked at phone width
    v = swap(v, '<h1>Where do <span class="acc">my cells</span> sit?</h1>', '<h1>One repository, <span class="acc">every lab&#8217;s cells</span>.</h1>')
    v = swap(v, '<p class="sub">A habit worth having, and <span class="grn">the loop that pays for it</span>.</p>',
             '<p class="sub">Free for labs that share, a membership for teams that use the data, and <span class="grn">a place where cell data converts</span>.</p>')
    return v

lab_label = lambda source: 'lab ' + source.split('_')[1]
v = product_vision(v0)


# ------------------------------------------------------------------ data fit: which data a model team should buy
def data_fit(head):
    """docs/data-fit.html: the second use of the map, for a model team choosing data. A method note, not a result: every figure is
    an illustration computed here from the stated formula; the one trained model is e21's, a lift between labs on one assay. It ranks nothing: the answer is per
    model and task, and "buy neither" and "unresolved" are answers. The only measured numbers are the map's own (results/e12, e20, e21).
    Written whole, in the documents' masthead and style (the roadmap's head)."""
    import math
    BASE, ARM = 0.70, 10                                    # the examples' baseline AUC and the spend on each assay, $k
    value = lambda auc, cost=ARM: (auc - BASE) / cost       # V: lift in AUC per $1,000
    cases = [('A higher', 0.78, 0.73), ('equal lift', 0.75, 0.75), ('B higher', 0.73, 0.78)]
    # two simulated learning curves, U(b) = base + gain (1 - exp(-b / scale)), b in $1,000; belonging to no assay
    CURVE = {'A': (0.12, 12), 'B': (0.18, 38)}
    U = lambda k, b: BASE + CURVE[k][0] * (1 - math.exp(-b / CURVE[k][1]))
    slope = lambda k, b: CURVE[k][0] / CURVE[k][1] * math.exp(-b / CURVE[k][1])
    AT = 20
    assert (round(U('A', AT), 4), round(U('B', AT), 4)) == (0.7973, 0.7737) and round(slope('B', AT), 5) == 0.00280
    # two lifts with the same mean and standard error, measured on the same test set: the interval of their difference
    MEAN, SE, RHO = 0.005, 0.002, 0.5
    se_diff = math.sqrt(2 * SE ** 2 * (1 - RHO)); half, half_diff = 1.96 * SE, 1.96 * se_diff
    assert round(half_diff, 5) == 0.00392
    a12, m12 = e12['every_batch']['agree_field'], e12['every_batch']['margin']
    table = lambda head_, rows: ('<div class="tw"><table>\n<thead>\n<tr>' + ''.join(f'<th>{h}</th>' for h in head_) + '</tr>\n</thead>\n<tbody>\n'
                                 + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r_) + '</tr>\n' for r_ in rows) + '</tbody>\n</table></div>\n')
    txt = lambda x, y, s, fill='var(--soft)', anchor='start', weight=400, size=15: text(x, y, s, size, fill, anchor, weight)      # the deck's SVG text, in the page's own colours

    def curves():
        """Fig. 2: held-out AUC against cumulative spend for the two simulated curves; the one comparison, at $20k, in pink."""
        W, H, x0, y0, w, h = 480, 306, 62, 14, 392, 220
        X = lambda b: x0 + b / 100 * w
        Y = lambda u: y0 + h - (u - 0.70) / 0.20 * h
        g = []
        for u in (0.70, 0.75, 0.80, 0.85, 0.90):
            g.append(f'<path d="M {x0} {Y(u):.1f} H {x0 + w}" stroke="var(--rule)" stroke-width="1"/>' + txt(x0 - 8, Y(u) + 5, f'{u:.2f}', 'var(--mute)', 'end'))
        for b in range(0, 101, 20):
            g.append(f'<path d="M {X(b):.1f} {y0 + h} v 6" stroke="var(--mute)" stroke-width="1.5"/>' + txt(X(b), y0 + h + 24, f'${b}k', 'var(--mute)', 'middle'))
        g.append(f'<path d="M {x0} {y0} V {y0 + h} H {x0 + w}" fill="none" stroke="var(--mute)" stroke-width="1.5"/>')
        g.append(f'<path d="M {X(AT):.1f} {y0} V {y0 + h}" stroke="var(--acc)" stroke-width="1.5" stroke-dasharray="4 4"/>')
        path = lambda k: 'M ' + ' L '.join(f'{X(b / 2):.1f} {Y(U(k, b / 2)):.1f}' for b in range(0, 201))
        g.append(f'<path d="{path("B")}" fill="none" stroke="var(--mute)" stroke-width="2.5" stroke-dasharray="7 5" stroke-linecap="round"/>')
        g.append(f'<path d="{path("A")}" fill="none" stroke="var(--ink)" stroke-width="2.5" stroke-linecap="round"/>')
        g += [f'<circle cx="{X(AT):.1f}" cy="{Y(U(k, AT)):.1f}" r="5" fill="var(--acc)"/>' for k in CURVE]
        g.append(txt(x0 + w - 6, Y(U('A', 100)) + 20, 'A', 'var(--ink)', 'end', 600) + txt(x0 + w - 6, Y(U('B', 100)) - 9, 'B', 'var(--mute)', 'end', 600))
        g.append(txt(x0 + w / 2, H - 6, 'cumulative data budget', 'var(--soft)', 'middle'))
        g.append(f'<g transform="translate(15,{y0 + h / 2:.0f}) rotate(-90)">' + txt(0, 0, 'held-out AUC (higher = better)', 'var(--soft)', 'middle') + '</g>')
        return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Two simulated learning curves. At $20k curve A has reached AUC {U("A", AT):.2f} and curve B '
                f'{U("B", AT):.2f}, but B is rising faster there; B passes A near $40k." style="display:block;width:100%;max-width:600px;height:auto">' + ''.join(g) + '</svg>')

    def intervals():
        """Fig. 3: two lifts per $1,000 with their 95% intervals, and the interval of their difference, which spans zero."""
        W, H, x0, w = 480, 178, 160, 288      # the last tick label, centred on its tick, ends inside the drawing
        X = lambda v_: x0 + (v_ + 0.006) / 0.018 * w
        rows = [('assay A', MEAN, half, 'var(--mute)'), ('assay B', MEAN, half, 'var(--mute)'), ('difference, B &#8722; A', 0.0, half_diff, 'var(--acc)')]
        g = [f'<path d="M {X(t_):.1f} 8 V 122" stroke="var(--rule)" stroke-width="1"/>' + txt(X(t_), 142, s, 'var(--mute)', 'middle')
             for t_, s in ((-0.006, '&#8722;0.006'), (0.006, '+0.006'), (0.012, '+0.012'))]
        g.append(f'<path d="M {X(0):.1f} 8 V 122" stroke="var(--grn)" stroke-width="1.5" stroke-dasharray="4 4"/>' + txt(X(0), 142, '0', 'var(--mute)', 'middle'))
        for k, (name, m, hw, c) in enumerate(rows):
            y = 28 + 38 * k
            g.append(txt(0, y + 5, name, 'var(--ink)' if k == 2 else 'var(--soft)', weight=600 if k == 2 else 400)
                     + f'<path d="M {X(m - hw):.1f} {y} H {X(m + hw):.1f} M {X(m - hw):.1f} {y - 6} v 12 M {X(m + hw):.1f} {y - 6} v 12" stroke="{c}" stroke-width="2.5" fill="none"/>'
                     + f'<circle cx="{X(m):.1f}" cy="{y}" r="5" fill="{c}"/>')
        g.append(txt(x0 + w / 2, H - 6, '&#916;AUC per $1,000 (higher = more lift)', 'var(--soft)', 'middle'))
        return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Two lifts of {MEAN} AUC per $1,000, each with a 95% interval of plus or minus {half:.4f}; '
                f'the interval of their difference runs from minus {half_diff:.4f} to plus {half_diff:.4f} and spans zero." '
                f'style="display:block;width:100%;max-width:600px;height:auto">' + ''.join(g) + '</svg>')

    m = lambda s: f'<span class="m">{s}</span>'
    step = lambda name, what: f'<div class="ph"><b>{name}</b><span class="ln">{what}</span></div>'
    body = (
        '<section class="abstract"><p><b>Different models need different data.</b> The data that fits a model is the data that improves a stated prediction most '
        'for the same spend. That depends on the model and the task, so two teams can test the same two sources and rightly buy different ones, and one honest '
        'answer is to buy neither. Nothing on this page ranks assays, labs or vendors. Every figure is an illustration, computed from its stated formula; the one measured model lift is the map&#8217;s own, between labs on one assay (section 05).</p></section>\n'
        '<h2><span class="num">01</span>Same start, same spend, same test</h2>\n'
        '<p>Two kinds of data about the same cells, for example an imaging assay and a sequencing assay, answer different biological questions. Neither is worth '
        'more in itself. The comparison is what each adds to one model, and it is fair only when three things are held equal.</p>\n'
        '<div class="fit3">' + step('Same start', 'the same training data already in hand, and the same prediction task')
        + step('Same spend', 'the same amount spent on each candidate source of data')
        + step('Same test', 'the improvement measured on the same independent test set') + '</div>\n'
        '<p>A count of cells or features does not enter. More rows are worth nothing to a model that learns nothing from them.</p>\n'
        '<h2><span class="num">02</span>Lift per $1,000 is the unit</h2>\n'
        '<p>ROC AUC measures how well a model ranks positive examples above negative ones: 0.5 is chance, 1.0 a perfect ranking. The lift is the rise in AUC on '
        'the held-out test set, and the value of a purchase is that lift per $1,000 spent.</p>\n'
        f'<div class="eq"><span>{m("V")}&#160;=&#160;({m("AUC")}<sub>new</sub> &#8722; {m("AUC")}<sub>baseline</sub>) / (cost / $1,000)</span></div>\n'
        '<figure><div class="fighead"><span class="fn">Fig. 1</span> Equal spend, three possible outcomes</div>\n'
        + table(['Outcome', 'AUC with assay A', 'AUC with assay B', '&#916;AUC per $1,000, A and B'],
                [[name, f'{a:.2f}', f'{b:.2f}', f'{value(a):.3f} and {value(b):.3f}'] for name, a, b in cases])
        + f'<figcaption>Illustrative only. Baseline AUC {BASE:.2f}; ${ARM},000 spent on each assay. No model has been trained for these examples.</figcaption></figure>\n'
        f'<p><b>Worked example.</b> A rise from {BASE:.2f} to {cases[0][1]:.2f} for ${ARM},000 is ({cases[0][1]:.2f} &#8722; {BASE:.2f}) / {ARM} = {value(cases[0][1]):.3f} AUC per $1,000. '
        'If neither rise is large enough to matter to the team, the answer is to buy neither.</p>\n'
        '<h2><span class="num">03</span>The best first purchase may not be the best next one</h2>\n'
        '<p>More data usually returns less with each dollar. One budget is one point on a curve, so compare the whole learning curve. A cheap assay can improve a '
        'model fast and then level off; a dearer one can keep adding signal after the first has saturated. The reverse is as possible.</p>\n'
        '<figure><div class="fighead"><span class="fn">Fig. 2</span> Two possible learning curves</div>\n' + curves()
        + f'<figcaption>Simulated curves, not assigned to any assay. A (solid): U(b) = {BASE:.2f} + {CURVE["A"][0]} (1 &#8722; e<sup>&#8722;b/{CURVE["A"][1]}</sup>); '
        f'B (dashed): U(b) = {BASE:.2f} + {CURVE["B"][0]} (1 &#8722; e<sup>&#8722;b/{CURVE["B"][1]}</sup>); b in $1,000. Pink marks the comparison at ${AT}k.</figcaption></figure>\n'
        + table([f'At ${AT}k', 'Curve A', 'Curve B'],
                [['held-out AUC', f'{U("A", AT):.4f}', f'{U("B", AT):.4f}'],
                 ['average &#916;AUC per $1,000, so far', f'{(U("A", AT) - BASE) / AT:.5f}', f'{(U("B", AT) - BASE) / AT:.5f}'],
                 ['marginal &#916;AUC per $1,000, the next dollar', f'{slope("A", AT):.5f}', f'{slope("B", AT):.5f}']])
        + f'<div class="eq"><span>average&#160;=&#160;[{m("U")}({m("b")}) &#8722; {m("U")}(0)] / {m("b")}</span><span class="gap"></span><span>marginal&#160;=&#160;d{m("U")} / d{m("b")}</span></div>\n'
        f'<p>At ${AT}k, A has delivered more in total and B has the steeper slope. Between these two curves, B could be the better next purchase. A mix of the two '
        'needs its own measured curve, because two assays can carry the same information or different information.</p>\n'
        '<h2><span class="num">04</span>The measured lift decides, and it can say buy neither</h2>\n'
        '<figure><div class="fighead"><span class="fn">Fig. 3</span> Uncertainty can leave the question open</div>\n' + intervals()
        + f'<figcaption>Illustration only, not measured results: both lifts {MEAN}, standard error {SE}, paired correlation {RHO}; dot: the mean, bar: its 95% interval. '
        f'The interval of the difference runs from &#8722;{half_diff:.4f} to +{half_diff:.4f}.</figcaption></figure>\n'
        '<p>The team agrees the smallest lift worth paying for before the test is run. The test then has four honest answers.</p>\n'
        + table(['The test shows', 'The answer'],
                [['one source clears the agreed bar, and the paired interval separates it from the other <a class="ref" href="#r1">[1]</a>', '<strong>buy that source</strong>, for this model and this task'],
                 ['both clear the bar, and the interval of their difference spans zero', '<strong>unresolved</strong>: say so, and choose on cost or convenience'],
                 ['neither clears the bar', '<strong>buy neither</strong>'],
                 ['the question is a mix of the two', '<strong>measure the mix</strong>: it has its own learning curve']])
        + '<h2><span class="num">05</span>A shared &#8220;normal&#8221; makes the test fair</h2>\n'
        '<p>The three conditions hold only when the cells behind each source of data are the same cells, behaving the same way. Today every lab&#8217;s control '
        'cells sit in their own place, so a difference between two sources can be a difference between two labs. Datum Line&#8217;s map is the common ground: each '
        'lab&#8217;s control wells, placed on one shared &#8220;normal&#8221;. This is the model team&#8217;s door into the map. The reference that tells a scientist '
        'whether her cells look normal also answers the question a model team should ask of any lift: did it learn the cells, or the lab?</p>\n'      # 14 Dec 2026: the second of the three questions the map answers

        + table(['Comparison', 'Status', 'What is known'],
                [['between labs, one assay', 'measured',
                  f'Aligned on DMSO control wells alone, a lab&#8217;s known drugs agree {percent_change(a12["raw"], a12["field"])}% more with every other lab&#8217;s '
                  f'({a12["raw"]:.3f} as measured, {a12["field"]:.3f} on the map; 1 = the same answer), higher in {ratio(a12["field_better_in"], "batches")}; the margin over the wrong compound '
                  f'grows {percent_change(m12["raw"], m12["field"])}% ({m12["raw"]:.3f} to {m12["field"]:.3f}), in {ratio(m12["field_better_in"])}. A modest gain, on {e12["n_plates"]:,} public plates from {e12["n_labs"]} labs (results/e12).'],
                 ['lift for a model, between labs', 'measured',
                  f'{LIFT_LINE}; {B["near_ceiling"]} labs were already near the ceiling. Known positive controls, one assay (results/e21).'],
                 ['between assays', '<span class="pend">not measured</span>',
                  'It needs the same cells read by two assays. That is the first cross-assay pilot, a milestone of the <a href="../#09">deck&#8217;s plan</a>.']])
        + '<h2>Assumptions and limits</h2>\n<ul class="lim">\n'
        '<li>Equal budgets count everything: setup, quality control, failed runs, data processing and training.</li>\n'
        '<li>Every model is tested on the same task, the same ground truth and the same inputs at prediction time.</li>\n'
        '<li>AUC measures ranking, not calibration; a proper scoring rule such as log loss is reported beside it <a class="ref" href="#r2">[2]</a>.</li>\n'
        '<li>Replicates are independent batches, not single cells: tests that ignore variation between replicates make false discoveries <a class="ref" href="#r3">[3]</a>.</li>\n'
        '<li>Costs in the examples are round numbers for illustration, not quotes.</li>\n</ul>\n'
        '<h2>References</h2>\n<ol class="refs">\n'
        '<li id="r1">DeLong ER, DeLong DM, Clarke-Pearson DL. Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach. '
        '<em>Biometrics</em> 44(3):837, 1988. <a href="https://doi.org/10.2307/2531595">doi:10.2307/2531595</a></li>\n'
        '<li id="r2">Gneiting T, Raftery AE. Strictly proper scoring rules, prediction, and estimation. <em>Journal of the American Statistical Association</em> 102(477):359&#8211;378, 2007. '
        '<a href="https://doi.org/10.1198/016214506000001437">doi:10.1198/016214506000001437</a></li>\n'
        '<li id="r3">Squair JW, Gautier M, Kathe C, et al. Confronting false discoveries in single-cell differential expression. <em>Nature Communications</em> 12:5692, 2021. '
        '<a href="https://doi.org/10.1038/s41467-021-25960-2">doi:10.1038/s41467-021-25960-2</a></li>\n</ol>\n')
    style = ('<style>.fit3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:18px 0}@media (max-width:640px){.fit3{grid-template-columns:1fr}}'
             'ul.lim{padding-left:20px;margin:0 0 14px}ul.lim li{margin-bottom:6px}.d-fit figure svg{margin:0 auto}.d-fit .abstract p{color:var(--ink)}.d-fit .pend{white-space:nowrap}</style>')      # the abstract's ground is lighter than the page in dark mode: ink keeps it AA
    mast = ('<header class="mast"><div class="eyebrow"><span>Datum Line &#183; Data fit</span><span class="acc">AI &#215; Bio</span></div>\n'
            '<h1>Which data should a model team <span class="acc">buy?</span></h1><p class="sub">Different models need different data. '
            '<span class="grn">The measured lift decides.</span></p><div class="byline"><a class="back" href="./">&#8592; all documents</a> &#183; Kat Titterton &#183; San Francisco</div></header>\n')
    assert head.count('<title>Datum Line &#183; Roadmap</title>') == 1
    return (head.replace('<title>Datum Line &#183; Roadmap</title>', '<title>Datum Line &#183; Data fit</title>') + style
            + '</head><body><main class="d-fit">' + mast + body + '</main></body></html>\n')


fit = data_fit(r[:r.index('</head>')])

def undated(text):
    """No event date on a document: the eyebrow keeps its subject and the byline its author, so a document travels."""
    text, a = re.subn(r'(<span class="acc">AI &#215; Bio) &#183; (?:\d{1,2} Sept|September 2026)(</span>)', r'\1\2', text)
    text, b = re.subn(r' &#183; \d{1,2} September 2026(</div>)', r'\1', text)
    assert a == 1 and b == 1, 'a dated header changed shape'   # access dates of sources, in the text, stay
    return text


def hand_written_figures(path='docs/convergent-research-fro.html'):
    """The Convergent submission is written by hand, as a dated snapshot; each budget row and the headline result must still equal
    the sources the generated pages use, so a change to PRESEED or to e1 fails the build here instead of drifting. A row is matched
    with its label, so a figure is tied to its line."""
    page = open(path).read()
    k = dict((name, v) for name, _, v in PRESEED)
    people = sum(v for _, _, v in PRESEED[:4])      # the first four lines of PRESEED are people: ED, scientific lead, ML engineer, payroll
    rows = {'People (ED, scientific lead, ML engineer, payroll)': people, 'Planted-failure benchmark': k['benchmark playground'],
            'Partner-lab bench time': k['partner-lab bench time'], 'Compute and storage': k['compute and storage'],
            'Legal, IP, insurance, accounting': k['legal, IP, insurance, accounting'],
            'Travel and partner visits': k['travel and partner visits'], 'Contingency (+100%)': _total - _sub}
    wrong = [label for label, v in rows.items() if f'<tr><td>{label}</td><td>${v}k</td>' not in page]
    if f'{ACC} balanced accuracy' not in page or WELLS not in page:
        wrong.append('headline accuracy')
    if f'Use of first {ASK}' not in page:
        wrong.append('ask')
    assert not wrong, f'{path} no longer matches its sources: {wrong}'


hand_written_figures()


# Render from the archived source documents before applying the current evidence and product narrative.
from briefing.documents import prepare
import patents

documents = {name: undated(dmso_words(page)).replace(r"\~", "~") for name,page in (
    ("whitepaper",w), ("brand",b), ("landscape",l), ("roadmap",r), ("product-vision",v))}
documents["data-fit"] = dmso_words(fit)
documents["patents"] = patents.render(documents["whitepaper"])
pages = {name: prepare(page,name) for name,page in documents.items()}
for name,page in pages.items():
    with open(f"docs/{name}.html","w",encoding="utf-8") as output:
        output.write(page)
print("documents rebuilt:", ", ".join(pages))
