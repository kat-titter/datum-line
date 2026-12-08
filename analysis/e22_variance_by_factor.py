"""e22: how much of a well's place in the profile space comes from its lab, batch, plate, drug, dose, well position and field?

The deck says labs leave a fingerprint (e1), batches drift (e1b) and alignment on DMSO takes the lab out
(e20). This puts every factor the cached data can separate on one scale: the share of variance it
explains, as measured and in the field's frame, each beside the same number with its labels shuffled.

Wells       cache/poscon: DMSO and the eight positive controls, 5 uM at every lab, on every cached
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
Not testable from the cache, and said so in the results: dose (every positive control is 5 uM at every
lab; library compounds were run at one dose a lab, so dose and lab are the same split) and field of view
(the profiles are means over each well's fields; the images are one field of one well per plate).
Well position is tested only where it is not the drug: on DMSO wells inside a plate. The controls sit
in fixed wells, so a control's position and its identity cannot be told apart (counted in `inventory`).

Usage:  python analysis/e22_variance_by_factor.py [--figure-only]
        Under the memory watcher it took MINUTES on a 16 GB laptop (see results/e22-variance-by-factor.json, seconds).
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
N_POINTS = 4000         # wells drawn in the projection: enough to see a cloud, few enough for a light file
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
        a = {'total_variance_per_well': round(float((centred(P[dm]) ** 2).sum() / dm.sum()), 4),
             'nest': nest_shares(P[dm], lab[dm], batch[dm], plate[dm], rng, shuffles),
             'position': position_shares(P[dm], lab[dm], plate_key[dm], {'row': row[dm], 'column': col[dm], 'edge ring': ring[dm]}, rng, shuffles),
             'drug': nest_shares(P[~dm], lab[~dm], batch[~dm], plate[~dm], rng, shuffles,
                                 inner=('drug', np.char.add(np.char.add(plate_key[~dm], '|'), drug[~dm])))}
        a['drug']['drug']['n_groups'] = int(pd.unique(drug[~dm]).size)
        out['arms'][arm] = a
        print(f'{arm}: {time.time() - t0:.0f} s', flush=True)
    return out, points(m, arms, row, col, drug, rng)


def points(m, arms, row, col, drug, rng):
    """The projection's wells: the first two components, as measured and in the field's frame."""
    pick = np.sort(rng.choice(len(m), min(N_POINTS, len(m)), replace=False))
    t = pd.DataFrame({'lab': m.Metadata_Source.to_numpy()[pick], 'batch': m.Metadata_Batch.to_numpy()[pick],
                      'plate': m.Metadata_Plate.to_numpy()[pick], 'drug': drug[pick], 'row': row[pick], 'column': col[pick]})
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
    s['plate'] = {**s.pop('plate'), 'note': 'one well a plate: plate and well are one level, so this is what is left'}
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
             'why': 'Every cached positive control is 5 uM at every lab. JUMP ran library compounds at one dose a lab '
                    '(10 uM; source_7 0.625 uM), so within the compound plates dose and lab are the same split. '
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
    """One row per factor: the share as measured and in the field's frame, with each one's shuffled mean."""
    a, f = res['profiles']['arms']['as measured'], res['profiles']['arms']["field's frame"]
    n = res['profiles']
    rows = [('lab', 'nest', 'lab', f"{n['n_labs']} labs"),
            ('batch within lab', 'nest', 'batch', f"{n['n_batches']} batches"),
            ('plate within batch', 'nest', 'plate', f"{n['n_plates']} plates"),
            ('well, what is left', 'nest', 'well', f"{n['n_dmso_wells_measured']:,} DMSO wells"),
            ('drug within plate', 'drug', 'drug', f"8 controls, {n['n_control_wells']:,} wells"),
            ('well row', 'position', 'row', 'DMSO wells'),
            ('well column', 'position', 'column', 'DMSO wells'),
            ('edge ring', 'position', 'edge ring', 'DMSO wells')]
    out = [{'factor': name, 'n': note, 'as_measured': a[design][key]['share'], 'aligned': f[design][key]['share'],
            'shuffled_as_measured': a[design][key].get('shuffled_mean'), 'shuffled_aligned': f[design][key].get('shuffled_mean')}
           for name, design, key, note in rows]
    return sorted(out, key=lambda r: -r['as_measured'])


def draw(res, pts):
    import lift_figures as lf
    W, L = lf.W, 150                     # bar labels need a wider left margin than the line plots
    right = W - lf.RIGHT
    title = 'Lab and drug carry the variance; alignment removes the lab and keeps the drug'
    lines = ['Share of variance in the profile space (200 components): lab, batch, plate, well and position on',
             'DMSO wells; drug on the 8 positive controls (all in the outer columns).',
             f"{res['profiles']['n_plates']:,} plates in {res['profiles']['n_labs']} labs. Longer bar = the factor explains more."]
    top = lf.head_height(lines) + 34
    rows = ranked(res)
    hi = max(max(r['as_measured'], r['aligned']) for r in rows)
    ticks, _ = lf.nice_ticks(0, hi * 100)
    x = lambda v: L + v * 100 / ticks[-1] * (right - L)
    bar_h, gap = 9, 12
    parts = [lf.text(L, top - 14, 'share of variance (%)', 12, lf.MUTED)]
    y0 = top
    for i, r in enumerate(rows):
        y = y0 + i * (2 * bar_h + gap)
        parts.append(lf.text(L - 8, y + bar_h + 3, r['factor'], 12, lf.INK, 'end'))
        parts.append(lf.text(L - 8, y + bar_h + 15, r['n'], 10.5, lf.MUTED, 'end'))
        for j, (v, s, colour) in enumerate(((r['as_measured'], r['shuffled_as_measured'], lf.MUTED),
                                            (r['aligned'], r['shuffled_aligned'], lf.GREEN))):
            yy = y + j * bar_h
            parts.append(f'<rect x="{L}" y="{yy:.1f}" width="{max(x(v) - L, 0.8):.1f}" height="{bar_h - 1.5}" fill="{colour}"/>')
            if s is not None:
                parts.append(f'<line x1="{x(s):.1f}" x2="{x(s):.1f}" y1="{yy - 1:.1f}" y2="{yy + bar_h:.1f}" stroke="{lf.INK}" stroke-width="1.6"/>')
    y_end = y0 + len(rows) * (2 * bar_h + gap) - gap + 4
    for t in ticks:
        parts.append(f'<line x1="{x(t / 100):.1f}" x2="{x(t / 100):.1f}" y1="{y_end}" y2="{y_end + 5}" stroke="{lf.INK}" stroke-width="1.4"/>')
        parts.append(lf.text(x(t / 100), y_end + 18, f'{t:g}', 12, lf.MUTED, 'middle'))
    parts.append(f'<line x1="{L}" x2="{right}" y1="{y_end}" y2="{y_end}" stroke="{lf.INK}" stroke-width="1.4"/>')
    parts.append(f'<line x1="{L}" x2="{L}" y1="{y0 - 4}" y2="{y_end}" stroke="{lf.INK}" stroke-width="1.4"/>')
    y = y_end + 40
    parts += lf.key(y, [('bar', lf.MUTED, 'as measured'), ('bar', lf.GREEN, "field's frame")])
    parts += [f'<line x1="{L + 136}" x2="{L + 136}" y1="{y - 11}" y2="{y + 1}" stroke="{lf.INK}" stroke-width="1.6"/>',
              lf.text(L + 142, y, 'labels shuffled', 12, lf.INK)]
    y += 22
    for name in ('dose', 'field of view'):
        parts.append(lf.text(lf.LEFT - 44, y, f'{name}: not testable from the cache', 12, lf.INK, weight=600))
        parts.append(lf.text(lf.LEFT - 44, y + 15, short_reason(name), 11, lf.MUTED))
        y += 34
    y, more = small_multiples(pts, y + 24, lf)
    parts += more
    return lf.page(y + 10, parts, title, lines)


def short_reason(name):
    return {'dose': 'every positive control is 5 uM in every lab; compounds have one dose per lab',
            'field of view': 'profiles are per-well means; the images are one field of one well per plate'}[name]


def small_multiples(pts, top, lf):
    """One row per factor, as measured beside the field's frame, on the first two components."""
    out = [lf.text(lf.LEFT - 44, top, 'First two components, as measured (left) and in the field’s frame (right)', 13, lf.INK, weight=600),
           lf.text(lf.LEFT - 44, top + 16, f'{len(pts):,} wells drawn at random; one dot is one well', 12, lf.MUTED)]
    size, gap, left = 196, 16, lf.LEFT - 44 + 18
    top += 34
    focus_lab = 'source_2'
    focus_plate = pts[pts.lab == focus_lab].plate.value_counts().index[0]
    rampfn = lambda v, lo, hi: f'#{int(0xdf - (0xdf - 0x14) * (v - lo) / max(hi - lo, 1)):02x}' * 3
    factors = [
        ('lab', 'pink: lab 2; green: the other labs',
         lambda t: np.where(t.lab == focus_lab, lf.PINK, lf.GREEN), lambda t: (t.lab == focus_lab).to_numpy()),
        ('plate', 'pink: one plate of lab 2; grey: the rest of lab 2',
         lambda t: np.where(t.plate == focus_plate, lf.PINK, np.where(t.lab == focus_lab, lf.MUTED, 'none')), lambda t: (t.plate == focus_plate).to_numpy()),
        ('drug', 'pink: AMG900; green: the other 7 controls; grey: DMSO',
         lambda t: np.where(t.drug == 'AMG900', lf.PINK, np.where(t.drug == 'DMSO', lf.CONTROL, lf.GREEN)), lambda t: (t.drug != 'DMSO').to_numpy()),
        ('well row', 'light to dark: first row to last row',
         lambda t: np.array([rampfn(v, t.row.min(), t.row.max()) for v in t.row]), lambda t: np.zeros(len(t), bool)),
        ('well column', 'light to dark: first column to last column',
         lambda t: np.array([rampfn(v, t.column.min(), t.column.max()) for v in t.column]), lambda t: np.zeros(len(t), bool)),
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
            for k in np.r_[np.flatnonzero(~f), np.flatnonzero(f)]:      # the marked wells drawn last, on top
                if c[k] != 'none':
                    out.append(f'<circle cx="{px(xs[k]):.1f}" cy="{py(ys[k]):.1f}" r="1.5" fill="{c[k]}" fill-opacity="0.55"/>')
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
