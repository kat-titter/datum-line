"""e22: how much of a well's place in the profile space comes from its lab, batch, plate, drug, dose, well position and field?

The deck says labs leave a fingerprint (e1), batches drift (e1b) and alignment on DMSO takes the lab out
(e20). This puts every factor the cached data can separate on one scale: the share of variance it
explains, as measured and in the field's frame, each beside the same number with its labels shuffled.

Wells       cache/poscon: DMSO and the eight positive controls, 5 µM at every lab, on every cached
            compound plate. Each plate's DMSO wells are dealt into two halves with a fixed seed (as in
            e20): one half teaches the alignment, the other half is measured. Both arms see the same wells.
Space       e12's: features scaled on every lab's DMSO wells, clipped, K principal components.
Arms        as measured: the well's place in that space.
            plate's DMSO mean removed: the well minus the mean of its plate's teaching DMSO wells.
            field's frame: the same, moved by e12's move for the batch (e12.wells_against_controls).
Share       sum of squares of a level's group means around its parent level's means, over every
            component, divided by the wells' total sum of squares about their mean (e5.shares_nested).
            The shares of one nest add to 1. Each arm is a share of its own total, which is reported.
Designs     nest      measured DMSO wells: lab > batch > plate > well (what is left)
            position  measured DMSO wells with their plate's mean removed: row, column and edge ring, each
                      within lab (plate formats and layouts differ by lab), over the nest's total
            drug      the eight positive controls' wells, DMSO left out: lab > batch > plate > drug > well, so
                      the drug share is drug within plate. DMSO is left out because on 384-well plates every
                      control sits in the outer columns (1 and 24) and DMSO one column in (2 and 23): drug
                      against DMSO would also be edge against next-to-edge. Among the controls each drug still
                      has its own rows, so the row share of DMSO wells bounds what position could add.
Shuffled    each factor's labels dealt again among the units one level down, inside the parent, SHUFFLES
            times; mean and largest share reported. Labs among batches, batches among a lab's plates,
            plates among a batch's wells, rows, columns and rings among a plate's wells, drugs among a
            plate's wells. A factor is read against its own shuffled share, not against zero.
Images      e15's frozen-model embeddings (DINOv2 ViT-S/14) of one DMSO well per plate, site 1, each
            dimension z-scored over every plate: lab > batch > plate. One well a plate, so plate and well
            are one level, and there is no second DMSO well to teach a move: as measured only.
Not testable from the cache, and said so in the results: dose (every positive control is 5 µM at every
lab; library compounds were run at one dose a lab, so dose and lab are the same split) and field of view
(the profiles are means over each well's fields; the images are one field of one well per plate).
Well position is tested only where it is not the drug: on DMSO wells inside a plate. The controls sit
in fixed wells, so a control's position and its identity cannot be told apart (counted in `inventory`).

Usage:  python analysis/e22_variance_by_factor.py [--figure-only]
        On 7 Dec 2026 it took 6 minutes and 6.4 GB at its peak on a 16 GB laptop, the first read of the wells included.
Needs:  cache/poscon/, results/e15-embeddings-{brightfield,dna,rgb}.parquet (e15_image_model.py)
Writes: results/e22-variance-by-factor.json, results/e22-points.csv, results/e22-variance-by-factor.svg
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

import e10_certificate_predicts_answer as e10
import e12_field_normalization as e12
import e5_variance_explained as e5
import field as fd

SEED = 0
SHUFFLES = 20
N_POINTS = 1500         # wells drawn in the projection: a cloud in each of ten panels, and an SVG under 1 MB
IMAGE_INPUTS = ('brightfield', 'dna', 'rgb')
ARMS = ('as measured', "plate's DMSO mean removed", "field's frame")
NEST = ('lab', 'batch', 'plate')
POSITION = ('row', 'column', 'edge ring')
OUT = Path('results')


# ---------------------------------------------------------------- shares and their shuffled controls

def centred(X):
    return np.asarray(X, 'float64') - np.asarray(X, 'float64').mean(axis=0)


def nested(X, levels):
    """Shares of each level, outer to inner, then what is left; X is centred here."""
    return dict(zip([*levels, 'well'], map(float, e5.shares_nested(centred(X), [np.asarray(v) for v in levels.values()]))))


def deal(unit, label, parent, rng):
    """Deal `label` again among the units inside each parent, keeping how many units each label has
    there, and return it per row. A unit carries one label (a batch belongs to one lab)."""
    t = pd.DataFrame({'u': np.asarray(unit), 'l': np.asarray(label), 'p': np.asarray(parent)})
    units = t.drop_duplicates('u')
    if len(units) != t.u.nunique() or t.groupby('u').l.nunique().max() > 1:
        raise ValueError('a unit carries more than one label')
    dealt = units.groupby('p').l.transform(lambda v: rng.permutation(v.to_numpy()))
    return t.u.map(dict(zip(units.u, dealt))).to_numpy()


def between(X, keys):
    """Sum of squares of the group means of centred X."""
    m = pd.DataFrame(X).groupby(np.asarray(keys)).transform('mean').to_numpy()
    return float((m ** 2).sum())


def summary(value, shuffled, n_groups):
    return {'share': round(value, 5), 'shuffled_mean': round(float(np.mean(shuffled)), 5),
            'shuffled_max': round(float(np.max(shuffled)), 5), 'n_groups': int(n_groups)}


def nest_shares(X, lab, batch, plate, rng, shuffles=SHUFFLES, inner=None):
    """lab > batch > plate (> inner) > well, each level beside its shuffled share. Batch and plate
    names are made unique inside their parents first, so a batch name two labs share is two batches."""
    batch = np.char.add(np.char.add(lab.astype(str), '|'), batch.astype(str))
    plate = np.char.add(np.char.add(batch, '|'), plate.astype(str))
    levels = {'lab': lab, 'batch': batch, 'plate': plate, **({} if inner is None else {inner[0]: inner[1]})}
    shares = nested(X, levels)
    rows = np.arange(len(X))
    units = {'lab': (batch, np.zeros(len(X))), 'batch': (plate, lab), 'plate': (rows, batch)}
    if inner is not None:
        units[inner[0]] = (rows, plate)
    out = {}
    for name, (unit, parent) in units.items():
        null = [nested(X, {**levels, name: deal(unit, levels[name], parent, rng)})[name] for _ in range(shuffles)]
        out[name] = summary(shares[name], null, pd.unique(levels[name]).size)
    out['well'] = {'share': round(shares['well'], 5), 'n_groups': int(len(X))}
    out['total_variance_per_well'] = round(float((centred(X) ** 2).sum() / len(X)), 4)
    return out


def position_shares(X, lab, plate, position, rng, shuffles=SHUFFLES):
    """Row, column and edge ring of DMSO wells inside their plates: each as lab|position means of the
    plate-centred wells, over the total of the uncentred ones, so it reads on the nest's scale."""
    Xc = centred(X)
    total = float((Xc ** 2).sum())
    inside = Xc - pd.DataFrame(Xc).groupby(plate).transform('mean').to_numpy()
    rows, out = np.arange(len(X)), {}
    for name, value in position.items():
        key = lambda v: np.char.add(np.char.add(lab.astype(str), '|'), np.asarray(v).astype(str))
        null = [between(inside, key(deal(rows, value, plate, rng))) / total for _ in range(shuffles)]
        out[name] = summary(between(inside, key(value)) / total, null, pd.unique(value).size)
    return out


# ---------------------------------------------------------------- the profile space, as measured and aligned

def arms_for(meta, X, k, shrink, rng):
    """Every measured well in the three arms; the rows of meta they came from; which wells taught the move."""
    dmso = e10.dmso_of(meta)
    teaches = dmso & (rng.random(len(meta)) < 0.5)
    Z, P, W, C_field = e12.frame(meta, X, None, k, rng)
    rows, arms = e12.wells_against_controls(meta, Z, P, W, C_field, shrink, control=teaches, wells=~teaches)
    del Z
    out = {'as measured': P[rows], "plate's DMSO mean removed": arms['raw'], "field's frame": arms['field']}
    for name, v in out.items():
        if not np.isfinite(v).all():
            raise ValueError(f'{name}: {int((~np.isfinite(v)).sum())} values are not finite')
    return rows, out, teaches


def profile_shares(meta, X, wells, k=e12.K, shrink=e12.SHRINK, shuffles=SHUFFLES, seed=SEED):
    rng = np.random.default_rng(seed)
    rows, arms, teaches = arms_for(meta, X, k, shrink, rng)
    m = meta.iloc[rows].reset_index(drop=True)
    lab, batch, plate = (m[c].to_numpy().astype(str) for c in ('Metadata_Source', 'Metadata_Batch', 'Metadata_Plate'))
    drug = np.where(e10.dmso_of(m), 'DMSO', m.Metadata_JCP2022.map(e10.POSCON).to_numpy())
    row, col, ring = fd.well_position(np.asarray(wells)[rows], plate)
    dm = drug == 'DMSO'
    plate_key = np.char.add(np.char.add(np.char.add(lab, '|'), batch), np.char.add('|', plate))
    out = {'n_wells_measured': int(len(rows)), 'n_dmso_wells_measured': int(dm.sum()), 'n_control_wells': int((~dm).sum()),
           'n_dmso_wells_that_teach_the_move': int(teaches.sum()), 'n_labs': int(pd.unique(lab).size),
           'n_batches': int(pd.unique(np.char.add(lab, batch)).size), 'n_plates': int(pd.unique(plate).size), 'arms': {}}
    for arm, P in arms.items():
        t0 = time.time()
        a = {'nest': nest_shares(P[dm], lab[dm], batch[dm], plate[dm], rng, shuffles),
             'position': position_shares(P[dm], lab[dm], plate_key[dm], {'row': row[dm], 'column': col[dm], 'edge ring': ring[dm]}, rng, shuffles),
             'drug': nest_shares(P[~dm], lab[~dm], batch[~dm], plate[~dm], rng, shuffles,
                                 inner=('drug', np.char.add(np.char.add(plate_key[~dm], '|'), drug[~dm])))}
        a['drug']['drug']['n_groups'] = int(pd.unique(drug[~dm]).size)
        out['arms'][arm] = a
        print(f'{arm}: {time.time() - t0:.0f} s', flush=True)
    return out, points(m, arms, row, col, drug, rng)


FOCUS_LAB = 'source_2'      # lab 2, the lab the deck follows


def points(m, arms, row, col, drug, rng):
    """The projection's wells: N_POINTS at random, plus every well of three plates of the focus lab
    (its first, middle and last batch), so a plate shows as a group; the first two components, as
    measured and in the field's frame; row and column as a share of the plate's height and width."""
    lab, batch, plate = (m[c].to_numpy() for c in ('Metadata_Source', 'Metadata_Batch', 'Metadata_Plate'))
    focus = FOCUS_LAB if FOCUS_LAB in set(lab) else sorted(set(lab))[0]
    batches = sorted(set(batch[lab == focus]), key=lambda b: (fd.batch_date(b) or pd.Timestamp(0), b))
    plates = [sorted(set(plate[(lab == focus) & (batch == b)]))[0] for b in dict.fromkeys([batches[0], batches[len(batches) // 2], batches[-1]])]
    pick = np.union1d(rng.choice(len(m), min(N_POINTS, len(m)), replace=False), np.flatnonzero(np.isin(plate, plates)))
    big = pd.Series(col).groupby(plate).transform('max').to_numpy() > 24
    t = pd.DataFrame({'lab': lab[pick], 'batch': batch[pick], 'plate': plate[pick], 'drug': drug[pick], 'row': row[pick], 'column': col[pick],
                      'row_frac': ((row - 1) / np.where(big, 31, 15))[pick].round(3), 'column_frac': ((col - 1) / np.where(big, 47, 23))[pick].round(3),
                      'focus_plate': [plates.index(p) if p in plates else -1 for p in plate[pick]]})
    for arm, short in (('as measured', 'measured'), ("field's frame", 'field')):
        t[f'{short}_pc1'], t[f'{short}_pc2'] = arms[arm][pick, 0].round(3), arms[arm][pick, 1].round(3)
    return t


# ---------------------------------------------------------------- the images

def image_shares(E, shuffles=SHUFFLES, seed=SEED):
    """lab > batch > plate on one DMSO well per plate, each dimension z-scored over every plate."""
    rng = np.random.default_rng(seed)
    V = E[[c for c in E.columns if c.startswith('e') and c[1:].isdigit()]].to_numpy('float64')
    V = (V - V.mean(axis=0)) / np.where(V.std(axis=0) > 0, V.std(axis=0), 1)
    lab, batch, plate = (E[c].to_numpy().astype(str) for c in ('source', 'batch', 'plate'))
    s = nest_shares(V, lab, batch, plate, rng, shuffles)
    # one well a plate: dealing wells among a batch's plates moves nothing, so this level has no shuffled share
    s['plate'] = {'share': s['plate']['share'], 'n_groups': s['plate']['n_groups'],
                  'note': 'one well a plate: plate and well are one level, so this is what is left'}
    s.pop('well')
    return {'n_plates': int(len(E)), 'n_labs': int(pd.unique(lab).size), 'n_batches': int(pd.unique(np.char.add(lab, batch)).size),
            'n_dimensions': int(V.shape[1]), 'nest': s}


# ---------------------------------------------------------------- what the cache can and cannot separate

def inventory(meta, wells):
    """The checks behind the design: which wells span which positions, and what the cache holds of dose and field."""
    plate = meta.Metadata_Plate.to_numpy()
    row, col, ring = fd.well_position(wells, plate)
    t = pd.DataFrame({'lab': meta.Metadata_Source.to_numpy(), 'plate': plate, 'well': np.asarray(wells),
                      'drug': np.where(e10.dmso_of(meta), 'DMSO', meta.Metadata_JCP2022.map(e10.POSCON).to_numpy()),
                      'row': row, 'col': col, 'ring': ring})
    d = t[t.drug == 'DMSO']
    ctrl = t[t.drug != 'DMSO']
    # a control is confounded with position when the well tells the drug: the share of control wells
    # whose well name, inside their lab, belongs to one drug only
    one_drug = ctrl.groupby(['lab', 'well']).drug.transform('nunique') == 1
    return {
        'dmso_wells_per_plate': {'median': float(d.groupby('plate').size().median()), 'min': int(d.groupby('plate').size().min()),
                                 'max': int(d.groupby('plate').size().max())},
        'dmso_positions_by_lab': {l: {'rows': int(g.row.nunique()), 'columns': sorted(map(int, g.col.unique())),
                                      'rings': {int(r): int(n) for r, n in g.ring.value_counts().sort_index().items()}}
                                  for l, g in d.groupby('lab')},
        'control_wells_whose_position_names_the_drug': round(float(one_drug.mean()), 4),
        'control_positions_per_drug_median_within_lab': float(ctrl.groupby(['lab', 'drug']).well.nunique().median()),
    }


NOT_TESTABLE = {
    'dose': {'testable': False,
             'why': 'Every cached positive control is 5 µM at every lab. JUMP ran library compounds at one dose a lab '
                    '(10 µM; source_7 0.625 µM), so within the compound plates dose and lab are the same split. '
                    'The well metadata records no dose.',
             'what_would_make_it_testable': 'A dose series measured in one lab: cpg0004-lincs (Broad, Cell Painting, A549 cells), '
                                            'per-plate well-level profiles, 2017_12_05_Batch2: 134 plates, 328 MB '
                                            '(sizes from the bucket listing, 7 Dec 2026). Not downloaded.'},
    'field of view': {'testable': False,
                      'why': 'The cached profiles are means over every field of a well. The cached images (e15) are one field, '
                             'site 1, of one DMSO well per plate; e16 and e18 keep one site too.',
                      'what_would_make_it_testable': 'Several sites of the wells e15 imaged: the same load_data_csv e15 reads lists every site.'},
}


# ---------------------------------------------------------------- the figure

def ranked(res):
    """One row per factor, both arms on one scale: the factor's variance as a share of the as-measured
    total of the same wells. Each arm's share of its own total is in profiles.arms; the field's frame
    holds about a thirteenth of the as-measured variance, so a share of its own total makes a factor the
    move left alone (well position) look as if the move had grown it."""
    a, f = res['profiles']['arms']['as measured'], res['profiles']['arms']["field's frame"]
    n = res['profiles']
    rows = [('lab', 'nest', 'lab', f"{n['n_labs']} labs"),
            ('batch within lab', 'nest', 'batch', f"{n['n_batches']} batches"),
            ('plate within batch', 'nest', 'plate', f"{n['n_plates']:,} plates"),
            ('well, what is left', 'nest', 'well', f"{n['n_dmso_wells_measured']:,} DMSO wells"),
            ('drug within plate', 'drug', 'drug', f"8 controls, {n['n_control_wells']:,} wells"),
            ('well row', 'position', 'row', 'DMSO wells'),
            ('well column', 'position', 'column', 'DMSO wells'),
            ('edge ring', 'position', 'edge ring', 'DMSO wells')]
    total = lambda arm, design: arm['nest' if design == 'position' else design]['total_variance_per_well']
    scale = lambda design: total(f, design) / total(a, design)
    out = [{'factor': name, 'n': note, 'as_measured': a[design][key]['share'],
            'aligned': round(f[design][key]['share'] * scale(design), 6),
            'shuffled_as_measured': a[design][key].get('shuffled_mean'),
            'shuffled_aligned': None if f[design][key].get('shuffled_mean') is None else round(f[design][key]['shuffled_mean'] * scale(design), 6),
            'aligned_share_of_its_own_total': f[design][key]['share']}
           for name, design, key, note in rows]
    return sorted(out, key=lambda r: -r['as_measured'])


def bars(rows, top, lf, left, axis_title):
    """Horizontal bars, one or two per factor, the value printed at each bar's end, a black tick at the
    shuffled share. rows: (label, note, [(value, shuffled, colour), ...])."""
    right = lf.W - lf.RIGHT - 34                   # room for the printed value past the longest bar
    hi = max(v for _, _, bs in rows for v, _, _ in bs)
    ticks, _ = lf.nice_ticks(0, hi * 100)
    x = lambda v: left + v * 100 / ticks[-1] * (right - left)
    bar_h, gap = 10, 14
    out, y = [], top
    for label, note, bs in rows:
        out.append(lf.text(left - 8, y + 9, label, 12, lf.INK, 'end'))
        out.append(lf.text(left - 8, y + 22, note, 10.5, lf.MUTED, 'end'))
        for v, shuffled, colour in bs:
            out.append(f'<rect x="{left}" y="{y:.1f}" width="{max(x(v) - left, 0.8):.1f}" height="{bar_h - 2}" fill="{colour}"/>')
            if shuffled is not None:
                out.append(f'<line x1="{x(shuffled):.1f}" x2="{x(shuffled):.1f}" y1="{y - 1:.1f}" y2="{y + bar_h - 1:.1f}" stroke="{lf.INK}" stroke-width="1.6"/>')
            shown = '<0.01' if v < 0.0001 else f'{v * 100:.2f}' if v < 0.01 else f'{v * 100:.1f}'
            out.append(lf.text(max(x(v), x(shuffled or 0) + 2) + 4, y + 7.5, shown, 10.5, lf.INK))
            y += bar_h
        y += max(gap, 30 - bar_h * len(bs))         # room for the label and its note under it
    y_end = y - gap + 4
    for t in ticks:
        out.append(f'<line x1="{x(t / 100):.1f}" x2="{x(t / 100):.1f}" y1="{y_end}" y2="{y_end + 5}" stroke="{lf.INK}" stroke-width="1.4"/>')
        out.append(lf.text(x(t / 100), y_end + 18, f'{t:g}', 12, lf.MUTED, 'middle'))
    out.append(f'<line x1="{left}" x2="{right}" y1="{y_end}" y2="{y_end}" stroke="{lf.INK}" stroke-width="1.4"/>')
    out.append(f'<line x1="{left}" x2="{left}" y1="{top - 4}" y2="{y_end}" stroke="{lf.INK}" stroke-width="1.4"/>')
    out.append(lf.text((left + right) / 2, y_end + 36, axis_title, 12, lf.INK, 'middle'))
    return y_end + 36, out


def draw(res, pts):
    import lift_figures as lf
    L = 150                      # bar labels need a wider left margin than the line plots
    P = res['profiles']
    title = 'The lab is most of the variance; alignment removes it'
    lines = ['Profile space, 200 components. Lab, batch, plate, well and position: DMSO wells.',
             'Drug: the 8 positive controls, all in the outer columns, DMSO left out.',
             f"{P['n_plates']:,} plates, {P['n_batches']} batches, {P['n_labs']} labs. Longer bar: the factor explains more."]
    rows = [(r['factor'], r['n'], [(r['as_measured'], r['shuffled_as_measured'], lf.MUTED),
                                   (r['aligned'], r['shuffled_aligned'], lf.GREEN)]) for r in ranked(res)]
    y, parts = bars(rows, lf.head_height(lines) + 20, lf, L, 'variance, % of the as-measured total of the same wells')
    y += 26
    parts += lf.key(y, [('bar', lf.MUTED, 'as measured'), ('bar', lf.GREEN, "field's frame")])
    tick_x = lf.LEFT - 44 + sum(28 + 6.3 * len(w) + 18 for w in ('as measured', "field's frame"))
    parts += [f'<line x1="{tick_x + 4:.1f}" x2="{tick_x + 4:.1f}" y1="{y - 11}" y2="{y + 1}" stroke="{lf.INK}" stroke-width="1.6"/>',
              lf.text(tick_x + 12, y, 'labels shuffled', 12, lf.INK)]
    d = {a: P['arms'][a]['drug'] for a in ARMS}
    drug = {a: d[a]['drug']['share'] * d[a]['total_variance_per_well'] / d['as measured']['total_variance_per_well'] for a in ARMS}
    parts += [lf.text(lf.LEFT - 44, y + 22, f"Drug, with only the plate's DMSO mean removed: {drug[ARMS[1]] * 100:.1f}%, the same", 11, lf.MUTED),
              lf.text(lf.LEFT - 44, y + 37, f"as measured. The field's move stretches each batch's spread to the field's,", 11, lf.MUTED),
              lf.text(lf.LEFT - 44, y + 52, f"so the drug's bar grows {drug[ARMS[2]] / drug[ARMS[1]]:.1f}x. The lab is gone either way.", 11, lf.MUTED)]
    y += 52
    bf = res.get('images', {}).get('brightfield')
    if bf:
        n = bf['nest']
        y += 40
        parts += [lf.text(lf.LEFT - 44, y, 'Images: brightfield, frozen vision model, one DMSO well per plate', 13, lf.INK, weight=600),
                  lf.text(lf.LEFT - 44, y + 16, f"{bf['n_plates']:,} plates, {bf['n_batches']} batches, {bf['n_labs']} labs; as measured only", 12, lf.MUTED)]
        img = [('lab', f"{bf['n_labs']} labs", [(n['lab']['share'], n['lab']['shuffled_mean'], lf.MUTED)]),
               ('batch within lab', f"{bf['n_batches']} batches", [(n['batch']['share'], n['batch']['shuffled_mean'], lf.MUTED)]),
               ('plate, what is left', 'one well a plate', [(n['plate']['share'], None, lf.MUTED)])]
        y, more = bars(img, y + 40, lf, L, 'variance, % of the total')
        parts += more
    y += 30
    for name in ('dose', 'field of view'):
        parts.append(lf.text(lf.LEFT - 44, y, f'{name}: not testable from the cache', 12, lf.INK, weight=600))
        parts.append(lf.text(lf.LEFT - 44, y + 15, short_reason(name), 11, lf.MUTED))
        y += 34
    y, more = small_multiples(pts, y + 24, lf)
    parts += more
    return lf.page(y + 10, parts, title, lines)


def short_reason(name):
    return {'dose': 'every positive control is 5 \u00b5M in every lab; compounds have one dose per lab',
            'field of view': 'profiles are per-well means; the images are one field of one well per plate'}[name]


def small_multiples(pts, top, lf):
    """One row per factor, as measured beside the field's frame, on the first two components."""
    out = [lf.text(lf.LEFT - 44, top, 'First two components, as measured (left) and in the field’s frame (right)', 13, lf.INK, weight=600),
           lf.text(lf.LEFT - 44, top + 16, f'{len(pts):,} wells: {N_POINTS:,} at random and every well of three plates; one dot is one well', 12, lf.MUTED)]
    size, gap, left = 196, 16, lf.LEFT - 44 + 18
    top += 34
    focus_lab = pts.loc[pts.focus_plate >= 0, 'lab'].iloc[0]
    plate_colour = np.array([lf.PINK, lf.GREEN, lf.INK])
    ramp = lambda frac: np.array(['#' + f'{int(0xd0 - (0xd0 - 0x14) * v):02x}' * 3 for v in frac])     # light grey to ink
    factors = [
        ('lab', 'pink: lab 2; green: the other labs',
         lambda t: np.where(t.lab == focus_lab, lf.PINK, lf.GREEN), lambda t: (t.lab == focus_lab).to_numpy()),
        ('plate', '3 plates of lab 2 (pink, green, black); grey: its other wells',
         lambda t: np.where(t.focus_plate >= 0, plate_colour[t.focus_plate.clip(0)], np.where(t.lab == focus_lab, lf.CONTROL, 'none')),
         lambda t: (t.focus_plate >= 0).to_numpy()),
        ('drug', 'pink: AMG900; green: the other 7 controls; grey: DMSO',
         lambda t: np.where(t.drug == 'AMG900', lf.PINK, np.where(t.drug == 'DMSO', lf.CONTROL, lf.GREEN)), lambda t: (t.drug != 'DMSO').to_numpy()),
        ('well row', 'light to dark: top row to bottom row of the plate',
         lambda t: ramp(t.row_frac), lambda t: np.zeros(len(t), bool)),
        ('well column', 'light to dark: left column to right column of the plate',
         lambda t: ramp(t.column_frac), lambda t: np.zeros(len(t), bool)),
    ]
    for name, note, colour, front in factors:
        out.append(lf.text(lf.LEFT - 44, top + 4, name, 12, lf.INK, weight=600))
        out.append(lf.text(lf.LEFT - 44, top + 19, note, 11, lf.MUTED))
        y = top + 28
        for j, arm in enumerate(('measured', 'field')):
            x0 = left + j * (size + gap)
            xs, ys = pts[f'{arm}_pc1'].to_numpy(), pts[f'{arm}_pc2'].to_numpy()
            lo_x, hi_x = np.percentile(xs, [0.5, 99.5]); lo_y, hi_y = np.percentile(ys, [0.5, 99.5])
            px = lambda v: x0 + 4 + (np.clip(v, lo_x, hi_x) - lo_x) / (hi_x - lo_x) * (size - 8)
            py = lambda v: y + size - 4 - (np.clip(v, lo_y, hi_y) - lo_y) / (hi_y - lo_y) * (size - 8)
            out.append(f'<rect x="{x0}" y="{y}" width="{size}" height="{size}" fill="none" stroke="{lf.HAIR}"/>')
            c, f = colour(pts), front(pts)
            for layer in (~f, f):                                      # the marked wells drawn last, on top
                for fill in pd.unique(c[layer]):
                    if fill == 'none':
                        continue
                    dots = ''.join(f'<circle cx="{px(xs[k]):.0f}" cy="{py(ys[k]):.0f}" r="1.6"/>' for k in np.flatnonzero(layer & (c == fill)))
                    out.append(f'<g fill="{fill}" fill-opacity="0.55">{dots}</g>')
            out.append(lf.text(x0 + size / 2, y + size + 14, 'component 1 →', 10.5, lf.MUTED, 'middle'))
            out.append(lf.text(x0 - 6, y + size / 2, 'component 2 →', 10.5, lf.MUTED, 'middle', rotate=-90))
        top = y + size + 34
    return top, out


# ---------------------------------------------------------------- run

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--figure-only', action='store_true', help='redraw the figure from the results files')
    ap.add_argument('--shuffles', type=int, default=SHUFFLES)
    a = ap.parse_args()
    if not a.figure_only:
        t0 = time.time()
        meta, X, _ = e10.load()
        wells = fd.poscon_wells()
        res = {'k': e12.K, 'shrink': e12.SHRINK, 'shuffles': a.shuffles, 'seed': SEED, 'inventory': inventory(meta, wells),
               'not_testable': NOT_TESTABLE}
        res['profiles'], pts = profile_shares(meta, X, wells, shuffles=a.shuffles)
        del X
        res['images'] = {name: image_shares(pd.read_parquet(OUT / f'e15-embeddings-{name}.parquet'), a.shuffles)
                         for name in IMAGE_INPUTS if (OUT / f'e15-embeddings-{name}.parquet').exists()}
        res['ranked'] = ranked(res)
        res['seconds'] = round(time.time() - t0)
        json.dump(res, open(OUT / 'e22-variance-by-factor.json', 'w'), indent=1)
        pts.to_csv(OUT / 'e22-points.csv', index=False)
    res = json.load(open(OUT / 'e22-variance-by-factor.json'))
    (OUT / 'e22-variance-by-factor.svg').write_text(draw(res, pd.read_csv(OUT / 'e22-points.csv')))
    for r in res['ranked']:
        print(f"{r['factor']:>20}  as measured {r['as_measured']:.4f} (shuffled {r['shuffled_as_measured']})  "
              f"field's frame {r['aligned']:.4f} (shuffled {r['shuffled_aligned']})")


if __name__ == '__main__':
    main()
