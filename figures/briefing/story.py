"""Talk views 09 to 11: the control record, the benchmark playground and the sharing layer.

They are steps 1 to 3 of template 6, whose step 0 stays the appendix view of the proposed review (its drawing code,
decision.decision, is untouched). Each view is one light page with one card, drawn 1:1 in px, so 22 is 22 px on stage.
Every number is read from results/ or benchmark/ here, with an assert on what the words say about it. What is a plan
and not a result is marked as proposed or next on the slide itself.

Colour: pink is what belongs to one lab, green is the field of other labs, as on the slides before."""
import json
import re

from . import decision as d

R = d.ROOT
PINK, GREEN, INK, GRAY, RULE = d.PINK, d.GREEN, d.INK, d.GRAY, '#d5dbdc'
LIGHT = {(6, 1), (6, 2), (6, 3)}
load = lambda path: json.loads((R / path).read_text())
E10 = load('results/e10-certificate-predicts-answer.json')['inside_labs']['drift_vs_agreement_with_own_baseline']
E12 = load('results/e12-field-normalization.json')
E19 = load('results/e19-rank-order.json')
E22 = load('results/e22-variance-by-factor.json')
PLAY = load('benchmark/scores.json')
PIN = (R / 'metadata/COMMIT').read_text().split()[0]
minus = lambda s: s.replace('-', '−')
line = lambda x1, y1, x2, y2, c=RULE, w=1.5, extra='': f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{c}" stroke-width="{w}" {extra}/>'


def page(step, head, sub, body, alt):
    return (f'<div class="s s{step}" style="position:absolute;inset:0;z-index:5;background:#f6f7f7">'
            + d.title(head, sub, False) + d.card(body, alt, False) + '</div>')


# 09 ------------------------------------------------------------------------------------------------------------------
RHO, N_BATCH = E10['spearman'], E10['n_batches']      # within_lab_spearman(): each lab's mean subtracted first, batches permuted inside their lab
POOLED = load('results/e10-certificate-predicts-answer.json')['sensitivity']['not centred by lab: every batch as one point']['drift_vs_agreement_with_own_baseline']
assert POOLED['n_batches'] == N_BATCH
assert E10['p_one_sided'] == 1 / load('results/e10-certificate-predicts-answer.json')['permutations'] == 1 / 2000      # none of the shuffles reached it
assert RHO < E10['null_5pct'] < 0 and E10['n_labs'] == 11      # more drift, less agreement, beyond the shuffled batches
FOLD = E19['fold_change_by_lab']['source_2']['AMG900']
PLATES = E19['plates_by_lab']['source_2']
assert 'per lab the median over plates' in E19['settings']['effect']      # the result belongs to every plate it was taken over, not to one
K = E12['k']
NUMBERS = 1 + K + K * (K + 1) // 2      # a well count, a mean and a symmetric covariance in k components: batches pool exactly only with the count


def record():
    rows = [('Result', f'AMG 900, nuclear area {FOLD:.2f}× DMSO', PINK),
            ('Plates', f'Lab 2, median of {PLATES} plates', PINK),
            ('Control wells', 'Count, mean, covariance of each batch', PINK),
            ('Reference', 'DMSO wells of 10 other labs', GREEN),
            ('Checksums', f'SHA-256, metadata commit {PIN[:7]}', GRAY)]
    g = [d.text(40, 48, 'Proposed record, one published result', 22, INK, 700)]
    ys = [106 + 58 * i for i in range(len(rows))]
    g.append(line(52, ys[0] - 7, 52, ys[-1] - 7, RULE, 2.5))
    for y, (name, value, c) in zip(ys, rows):
        g += [f'<circle cx="52" cy="{y - 7}" r="8" fill="{c}"/>', d.text(78, y, name, 22, INK, 700), d.text(250, y, value, 22, GRAY)]
    ky = 398
    g += [f'<circle cx="48" cy="{ky - 7}" r="7" fill="{PINK}"/>', d.text(64, ky, 'Lab', 22, GRAY),
          f'<circle cx="136" cy="{ky - 7}" r="7" fill="{GREEN}"/>', d.text(152, ky, 'Shared reference', 22, GRAY),
          f'<circle cx="362" cy="{ky - 7}" r="7" fill="{GRAY}"/>', d.text(378, ky, 'File identity', 22, GRAY)]
    g.append(line(808, 34, 808, 396))
    g += [d.text(846, 128, minus(f'{RHO:.2f}'), 72, INK, 700),
          d.text(846, 176, 'Within-lab correlation', 22, INK, 700),
          d.text(846, 208, 'Control drift versus', 22, GRAY), d.text(846, 236, 'drug-profile similarity', 22, GRAY),
          d.text(846, 288, f'{N_BATCH} batches, {E10["n_labs"]} labs', 22, GRAY)]
    return page(1, 'A control record lets a reader check a published result',
                minus(f'More control drift, less drug agreement ({RHO:.2f})'), g,
                f'Left: a proposed record that travels with one published result, five linked entries: result, plates, control wells, reference, checksums. '
                f'Right: across {N_BATCH} batches in {E10["n_labs"]} labs, control drift and drug-response agreement had a within-lab Spearman correlation of {RHO:.2f}.')


def record_caption():
    return (f'<b>Control drift and drug-profile reproducibility.</b> Spearman correlation within laboratories, both relative to the first batch; one-sided permutation test, <i>P</i> &#8804; {E10["p_one_sided"]}')


def record_detail():
    return (f'The record is a proposal; no result here measures traceability. The result shown is the median over Lab 2&#8217;s {PLATES} plates, each a ratio to its own DMSO wells; it was not aligned to the reference the record would name. The correlation is between how far a batch&#8217;s DMSO wells sit from the lab&#8217;s own baseline '
            f'and how closely its drug responses match that baseline, after subtracting each lab&#8217;s mean: Spearman {minus(f"{RHO:.3f}")}; without that step, {minus(str(POOLED["spearman"]))}. Batches shuffled within their lab give {minus(str(E10["null_mean"]))} '
            f'(5th percentile {minus(str(E10["null_5pct"]))}), one-sided p &#8804; {E10["p_one_sided"]}, the floor of 2,000 permutations. '
            f'Against the other labs&#8217; responses, over all {load("results/e10-certificate-predicts-answer.json")["inside_labs"]["drift_vs_agreement_with_field"]["n_batches"]} batches, the correlation is {minus(str(load("results/e10-certificate-predicts-answer.json")["inside_labs"]["drift_vs_agreement_with_field"]["spearman"]))}. '
            f'The repository already pins the JUMP metadata commit ({PIN[:7]}) and lists SHA-256 checksums for the benchmark files.')


# 10 ------------------------------------------------------------------------------------------------------------------
NEST = E22['profiles']['arms']['as measured']['nest']
SHARE = [(name, NEST[key]['share'] * 100) for name, key in (('Lab', 'lab'), ('Batch', 'batch'), ('Plate', 'plate'), ('Well', 'well'))]
assert abs(sum(v for _, v in SHARE) - 100) < 0.1 and SHARE[0][1] > 50
N_DMSO = E22['profiles']['n_dmso_wells_measured']
SCORE = PLAY['scores']['observed']['16']
QUERIES = len(PLAY['plates']) * len(PLAY['drugs'])
METHODS = [('None', 'none'), ('Centered', 'center'), ('Z-scored', 'zscore'), ('Robust z', 'robust')]
MATCH = [(name, SCORE[key]['matches']) for name, key in METHODS]
CHANCE = QUERIES / len(PLAY['drugs'])
assert QUERIES == 154 and CHANCE == 22 and all(v > CHANCE for _, v in MATCH) and dict(MATCH)['None'] == min(v for _, v in MATCH)
assert sorted(E22['not_testable']) == ['dose', 'field of view']


def bars(g, x0, rows, top, unit, title, ticks, colour, fmt, width=330):
    """Horizontal bars on a value axis from zero: both axis lines, ticks, a title with its unit under the axis."""
    X = lambda v: x0 + v / top * width
    y0, pitch, h = 70, 40, 26
    y1 = y0 + pitch * len(rows)
    for v in ticks:
        g += [line(f'{X(v):.1f}', y0, f'{X(v):.1f}', y1, RULE, 1.4) if v else '', line(f'{X(v):.1f}', y1, f'{X(v):.1f}', y1 + 7, GRAY, 1.7),
              d.text(f'{X(v):.1f}', y1 + 30, f'{v}', 22, GRAY, anc='middle')]
    for i, (name, v) in enumerate(rows):
        y = y0 + pitch * i + 7
        g += [d.text(x0 - 14, y + 20, name, 22, INK, anc='end'), f'<rect x="{x0}" y="{y}" width="{X(v) - x0:.1f}" height="{h}" fill="{colour}"/>',
              d.text(f'{X(v) + 8:.1f}', y + 20, fmt(v), 22, INK)]
    g += [line(x0, y0, x0, y1, GRAY, 1.8), line(x0, y1, f'{X(top):.1f}', y1, GRAY, 1.8),
          d.text(f'{x0 + width / 2:.1f}', y1 + 62, f'{title} ({unit})', 22, INK, anc='middle')]
    return X, y0, y1


def playground():
    g = [d.text(40, 44, 'Variance components, DMSO wells', 22, INK, 700),
         d.text(640, 44, 'Normalization methods, practice set', 22, INK, 700)]
    bars(g, 130, SHARE, 100, '%', 'Variance explained', (0, 25, 50, 75, 100), GREEN, lambda v: f'{v:.1f}')
    X, y0, y1 = bars(g, 760, MATCH, QUERIES, f'of {QUERIES}', 'Compounds matched', (0, 50, 100, 150), GRAY, lambda v: f'{v}')
    g.append(line(f'{X(CHANCE):.1f}', y0, f'{X(CHANCE):.1f}', y1, INK, 2, 'stroke-dasharray="5 5"'))
    ky = y1 + 100
    g += [line(640, ky - 8, 672, ky - 8, INK, 2, 'stroke-dasharray="5 5"'), d.text(682, ky, f'Chance, {CHANCE:.0f}', 22, GRAY)]
    g += [line(40, 362, 1128, 362), d.text(40, 402, 'Next dataset', 22, INK, 700),
          d.text(190, 402, 'Vary dose and field of view', 22, GRAY), d.text(520, 402, 'Blind the labels', 22, GRAY)]
    return page(2, 'Open benchmark: control wells that vary on purpose',
                f'Practice set: {dict(MATCH)["None"]} to {dict(MATCH)["Z-scored"]} of {QUERIES} drug matches', g,
                f'Left: share of variance in {N_DMSO:,} DMSO wells by source: ' + ', '.join(f'{n.lower()} {v:.1f}%' for n, v in SHARE)
                + f'. Right: on the practice set, drug queries matched out of {QUERIES}: ' + ', '.join(f'{n.lower()} {v}' for n, v in MATCH) + f'; chance is {CHANCE:.0f}.')


def playground_caption():
    return (f'<b>Variance components and normalization benchmark.</b> Left, DMSO profiles (n = {N_DMSO:,} wells). '
            f'Right, leave-one-laboratory-out matching (n = {len(PLAY["plates"])} plates, {len(PLAY["drugs"])} compounds)')


def playground_detail():
    return (f'Left: nested variance of {N_DMSO:,} DMSO wells in 200 components, {E22["profiles"]["n_batches"]} batches and {E22["profiles"]["n_plates"]:,} plates; '
            'each level is the variance its groups add inside the level above. The public profiles average every field of a well, and each lab ran its compound library at one dose, so these data cannot show what either adds; the next dataset would vary both on purpose. '
            f'Right: a drug query is one plate&#8217;s response to one of seven drugs, matched to the nearest of seven reference profiles, each the mean over the 20 plates of the other ten labs; chance is one in seven. Each method was fitted on 16 DMSO wells per plate. '
            'It is a practice set: no verified failure labels and no blind leaderboard yet.')


# 11 ------------------------------------------------------------------------------------------------------------------
assert NUMBERS == 20301


def summaries():
    cols = (40, 318, 740)
    g = [d.text(cols[0], 46, 'Level', 22, INK, 700), d.text(cols[1], 46, 'Leaves the lab', 22, PINK, 700), d.text(cols[2], 46, 'Comes back', 22, GREEN, 700),
         line(40, 62, 1128, 62)]
    rows = [('Run locally', ('Nothing',), ('Reference summary',)),
            ('Control summaries', ('DMSO count, mean and covariance',), ('Reference to align drug wells',)),
            ('Control images', ('Images of DMSO wells',), ('A benchmark entry',))]
    for i, (name, out, back) in enumerate(rows):
        y = 106 + 86 * i
        if i == 1:
            g.append(f'<rect x="24" y="{y - 38}" width="1120" height="60" rx="10" fill="#eef1f2"/>')
        g.append(d.text(cols[0], y, name, 22, INK, 700 if i == 1 else 400))
        g += [d.text(cols[1], y + 28 * j, s, 22, GRAY) for j, s in enumerate(out)] + [d.text(cols[2], y + 28 * j, s, 22, GRAY) for j, s in enumerate(back)]
        if i < 2:
            g.append(line(40, y + 52 if i else y + 44, 1128, y + 52 if i else y + 44, RULE if i == 0 else 'none'))
    tools = ('CellProfiler', 'Parquet', f'PCA, {K} components', 'Covariance alignment', 'SHA-256')
    g += [line(40, 352, 1128, 352), d.text(40, 396, 'Tools', 22, INK, 700),
          f'<text x="118" y="396" font-size="22" fill="{GRAY}">' + ''.join('<tspan' + (' dx="34"' if i else '') + f'>{t}</tspan>' for i, t in enumerate(tools)) + '</text>']
    return page(3, 'Proposed sharing layer: control summaries',
                f'About {round(NUMBERS, -2):,} numbers per batch. No images, no drug wells', g,
                f'Three proposed levels of sharing. Run locally: nothing leaves, a reference summary comes back. Control summaries: the count, mean and covariance of DMSO wells leave, '
                f'about {round(NUMBERS, -2):,} numbers per batch, and a reference comes back, which the lab uses to align its own drug wells. Control images: images of DMSO wells leave, a benchmark entry comes back. '
                'Tools: ' + ', '.join(tools) + '.')


def summaries_caption():
    return '<b>Proposed exchange of control summary statistics.</b> Alignment was evaluated on pooled public profiles; exchange between laboratories has not been tested'


def summaries_detail():
    return (f'A batch&#8217;s summary would be the count, mean and covariance of its DMSO wells in {K} components: 1 + {K} + {K}&#215;{K + 1}/2 = {NUMBERS:,} numbers, a count derived from the method and not a measured file size. The covariance sets the alignment; the count and mean are needed to pool batches into a reference. Labs would first have to agree on the feature scaling and components. Plate means and drug wells stay in the lab, which aligns its own drug wells. '
            'It is covariance alignment on summary statistics. It is not federated learning: no model is trained across labs and nothing is aggregated securely. '
            'It is not a privacy mechanism either: DMSO wells alone identify the lab. '
            'This analysis pooled public JUMP profiles in one place; building the reference from summaries alone has not been run. '
            'Features come from CellProfiler, profiles are stored as Parquet, files are listed with SHA-256 checksums, and the JUMP metadata commit is pinned.')


def add(t):
    start = re.search(r'</style>\s*<div[^>]*>', t).end()
    tail = '</div></template>'
    assert t.endswith(tail) and 'class="s s' not in t[start:]
    show = '<style>' + ','.join(f'.flow.step-{j} .s{j}' for j in range(4)) + '{opacity:1;pointer-events:auto}</style>'
    return t[:start] + show + '<div class="s s0">' + t[start:-len(tail)] + '</div>' + record() + playground() + summaries() + tail
