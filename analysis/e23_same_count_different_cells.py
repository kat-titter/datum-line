"""e23: same count, different cells. Two batches of one lab's DMSO controls, the count beside the rest of the profile.

The deck compares Lab 2's Batch 7 (2021-07-26) and Batch 11 (2021-08-30): two batches picked after the data were seen,
because their nuclei counts agree while a control check flags the later one. This asks two things of the same plates.

  (a) Is the count the same? Nuclei per image field, 2 x Nuclei_Number_Object_Number - 1 (plate_cell_count.py), averaged over a
      plate's DMSO wells. The plate is the unit: wells on one plate share a seeding and an imaging run (the share of well
      variance that sits between plates is reported), and each batch is one preparation, so with one batch per arm no test
      can speak for batches in general. Reported: n plates and wells, mean and SD across plates, the difference with a Welch
      95% interval, the Welch p, Hedges' g, and an exact permutation p (every way of dealing the plates into the two batches).
  (b) What else moved? Every feature of the profile, on one scale: z-scored on the DMSO wells of the other ten labs and
      clipped at +-5 (field.Field, as e6 and e9), so 1 is the spread of the field's control wells and a value at the clip is
      a floor. For each feature, late minus early over plate means, with the same exact permutation p.

The rule, fixed before any feature was looked at:
  families   by CellProfiler's own names (e6.measurement_of, e6.channel_of), every cell-level feature in exactly one family.
             On the slide: the count (one feature), nuclear size and shape (Nuclei_AreaShape), stain brightness (Intensity
             in the five dye channels) and texture (Texture in the five dye channels). Every other family is in the JSON.
  moved      a feature has moved when its exact permutation p is under 0.05. Shuffled labels give 5% by construction.
  size       a family's size is the mean absolute shift of its features, with a 95% interval from resampling plates
             within each batch, and its own exact permutation p.
  floor      the same table for Batch 7 against the batch run just before it: what two neighbouring batches differ by.
  map        the distance between the two batches' centres in all features, in e13's within-plate spread, the unit of
             e13's mean distance between two labs, which the map draws beside it.

Usage:  PYTHONPATH=analysis python analysis/e23_same_count_different_cells.py
Needs:  cache/wells/, metadata/, results/e9-replay.json (the field's within-plate spread, and the drift it must reproduce),
        results/e13-baseline-density.json (the unit of the map's distances)
Writes: results/e23-same-count-different-cells.json, results/e23-feature-shifts.csv
"""
import itertools
import json
import math

import e6_what_moved as e6
import field as fd
import numpy as np
import pandas as pd
from scipy import stats

LAB, EARLY, LATE = 'source_2', '20210726_Batch_7', '20210830_Batch_11'
DYES = ('DNA', 'RNA', 'ER', 'AGP', 'Mito')
CELL_LEVEL = ('Cells', 'Cytoplasm', 'Nuclei')
SLIDE = ('nuclei count', 'nuclear size and shape', 'stain brightness', 'texture')
ALPHA, BOOT, SEED, CHUNK, LIMIT = 0.05, 2000, 0, 2048, 50000


def family_of(name):
    """One family per feature, from CellProfiler's own name."""
    if name == fd.COUNT:
        return 'nuclei count'
    part, kind, channel = name.split('_')[0], e6.measurement_of(name), e6.channel_of(name)
    if part not in CELL_LEVEL:
        return 'whole image'
    if kind == 'AreaShape':
        return 'nuclear size and shape' if part == 'Nuclei' else 'cell size and shape'
    if kind in ('Intensity', 'Texture'):
        label = 'stain brightness' if kind == 'Intensity' else 'texture'
        return label if channel in DYES else f'{label}, brightfield'
    return kind.lower()


def labelings(n, k, rng=None, limit=LIMIT):
    """Ways to call k of n plates the late batch, one row per way, True for late: every way when there are at most
    `limit`, else `limit` random ones. Returns the rows and whether they are every way."""
    if math.comb(n, k) <= limit:
        rows = np.zeros((math.comb(n, k), n), bool)
        for i, c in enumerate(itertools.combinations(range(n), k)):
            rows[i, list(c)] = True
        return rows, True
    rng = rng or np.random.default_rng(SEED)
    rows = np.zeros((limit, n), bool)
    for i in range(limit):
        rows[i, rng.choice(n, k, replace=False)] = True
    return rows, False


def shift(X, late):
    """Late minus early plate means, for every labeling in `late` (rows) and every column of X."""
    late = np.atleast_2d(late).astype(X.dtype)
    k, n = late.sum(axis=1, keepdims=True), X.shape[0]
    top = late @ X
    return top / k - (X.sum(axis=0) - top) / (n - k)


def exact(X, late, groups=None, rng=None):
    """Permutation of the batch labels over plates, exact when every labeling can be listed. Returns the observed shift
    per column, its two-sided p, for each group of columns the observed mean absolute shift with its p and the shuffled
    95th percentile, the number of labelings and whether they were every one.

    When the labelings are too many to list, they are sampled and the observed one is counted with them, (count + 1) /
    (draws + 1), so a p is never 0. The key stays p_exact; every_labeling says which kind it is."""
    obs = shift(X, late)[0]
    deals, every = labelings(len(late), int(late.sum()), rng)
    as_big = np.zeros(X.shape[1])
    seen_too = 0 if every else 1
    groups = groups or {}
    null = {g: [] for g in groups}
    for a in range(0, len(deals), CHUNK):
        d = shift(X, deals[a:a + CHUNK])
        as_big += (np.abs(d) >= np.abs(obs) - 1e-9).sum(axis=0)
        for g, cols in groups.items():
            null[g].append(np.abs(d[:, cols]).mean(axis=1))
    size = {}
    for g, cols in groups.items():
        dealt, seen = np.concatenate(null[g]), float(np.abs(obs[cols]).mean())
        p = ((dealt >= seen - 1e-9).sum() + seen_too) / (len(dealt) + seen_too)
        size[g] = {'mean_abs_shift': seen, 'p_exact': float(p), 'shuffled_p95': float(np.quantile(dealt, .95))}
    return obs, (as_big + seen_too) / (len(deals) + seen_too), size, len(deals), every


def resampled(X, late, groups, rng, draws=BOOT):
    """95% interval of each group's mean absolute shift, plates drawn again within each batch."""
    a, b = np.flatnonzero(~late), np.flatnonzero(late)
    out = {g: [] for g in groups}
    for _ in range(draws):
        d = X[rng.choice(b, len(b))].mean(axis=0) - X[rng.choice(a, len(a))].mean(axis=0)
        for g, cols in groups.items():
            out[g].append(np.abs(d[cols]).mean())
    return {g: [float(v) for v in np.quantile(out[g], [.025, .975])] for g in groups}


def count_test(early, late):
    """The count comparison at the plate level: Welch's t with its interval, Hedges' g, and the exact permutation p."""
    early, late = np.asarray(early, float), np.asarray(late, float)
    t = stats.ttest_ind(late, early, equal_var=False)
    lo, hi = t.confidence_interval()
    na, nb = len(early), len(late)
    pooled = np.sqrt(((na - 1) * early.var(ddof=1) + (nb - 1) * late.var(ddof=1)) / (na + nb - 2))
    g = (late.mean() - early.mean()) / pooled * (1 - 3 / (4 * (na + nb) - 9))
    X = np.r_[early, late][:, None]
    _, p, _, n_deals, every = exact(X, np.r_[np.zeros(na, bool), np.ones(nb, bool)])
    diff = late.mean() - early.mean()
    return {'n_plates': [na, nb], 'mean': [float(early.mean()), float(late.mean())], 'sd_across_plates': [float(early.std(ddof=1)), float(late.std(ddof=1))],
            'difference': float(diff), 'ci95': [float(lo), float(hi)], 'percent': float(100 * diff / early.mean()),
            'percent_ci95': [float(100 * lo / early.mean()), float(100 * hi / early.mean())],
            'welch_t': float(t.statistic), 'welch_df': float(t.df), 'p_welch': float(t.pvalue), 'hedges_g': float(g),
            'p_exact': float(p[0]), 'n_labelings': int(n_deals), 'every_labeling': every, 'significant_at_0.05': bool(t.pvalue < ALPHA)}


def between_plates(values, plate):
    """Share of well-to-well variance that sits between plates (one-way random effects): why the plate is the unit."""
    t = pd.DataFrame({'v': values, 'p': plate}).groupby('p').v.agg(['mean', 'var', 'size'])
    within = float((t['var'] * (t['size'] - 1)).sum() / (t['size'].sum() - len(t)))
    n0 = (t['size'].sum() - (t['size'] ** 2).sum() / t['size'].sum()) / (len(t) - 1)
    among = max(float(((t['size'] * (t['mean'] - np.average(t['mean'], weights=t['size'])) ** 2).sum() / (len(t) - 1) - within) / n0), 0.0)
    return among / (among + within)


def compare(F, early_rows, late_rows, rng):
    """The feature table for two sets of plates of one Field: every feature's shift and p, every family's size."""
    X = F.cent[np.r_[early_rows, late_rows]].astype('float64')
    late = np.r_[np.zeros(len(early_rows), bool), np.ones(len(late_rows), bool)]
    fam = np.array([family_of(f) for f in F.features])
    groups = {g: np.flatnonzero(fam == g) for g in sorted(set(fam))}
    d, p, size, n_deals, every = exact(X, late, groups, rng)
    ci = resampled(X, late, groups, rng)
    families = {g: {'n_features': len(cols), **size[g], 'ci95': ci[g], 'moved': int((p[cols] < ALPHA).sum()),
                    'share_moved': float((p[cols] < ALPHA).mean()), 'median_shift': float(np.median(d[cols])),
                    'share_up': float((d[cols] > 0).mean())} for g, cols in groups.items()}
    return pd.DataFrame({'feature': F.features, 'family': fam, 'shift': d, 'p_exact': p}), families, (n_deals, every)


def anchored():
    """Lab 2's wells on the field's scale, with the rows of the three batches used.

    The wells and the other ten labs' scale are read a plate at a time. The within-plate spread and the checks come from
    e9, which held the whole table: the same wells, features and drift must come out here."""
    with open('results/e9-replay.json') as f:
        e9 = json.load(f)['labs'][LAB]
    d, X, scale = fd.load_lab(LAB)
    assert (scale['n_wells'], X.shape[1]) == (e9['n_reference_wells'], e9['n_features']), (scale['n_wells'], X.shape)
    F = fd.Field(d, X, LAB, scale={**scale, 'spread': e9['within_plate_spread']})
    assert F.n_features == e9['n_features']
    order, dates = fd.ordered_batches(F.batch[F.lab == LAB])
    before = order[order.index(EARLY) - 1]
    rows = {b: F.of(LAB, b) for b in (before, EARLY, LATE)}
    baseline = F.cent[F.of(LAB, order[0])].mean(axis=0)
    for b in (b for b in e9['batches'] if b['batch'] in (EARLY, LATE)):
        drift = float(np.median(F.distance(rows[b['batch']], baseline)))
        assert abs(drift - b['from_baseline']) < 0.02, (b['batch'], drift, b['from_baseline'])
        assert sorted(F.plates[rows[b['batch']]]) == sorted(b['plates'])
    return d, F, rows, before, dates


def counted(d, F, rows):
    """The count test over plates, with the wells behind each plate mean and how little of their variance sits between plates."""
    wells = d[(d.Metadata_Source == LAB) & d.Metadata_Batch.isin([EARLY, LATE])]
    per_well = 2 * pd.to_numeric(wells[fd.COUNT]) - 1
    count = count_test(F.cells[rows[EARLY]], F.cells[rows[LATE]])
    count['n_wells'] = [int((wells.Metadata_Batch == b).sum()) for b in (EARLY, LATE)]
    count['share_of_well_variance_between_plates'] = [
        float(between_plates(per_well[wells.Metadata_Batch == b].to_numpy(), wells.Metadata_Plate[wells.Metadata_Batch == b].to_numpy()))
        for b in (EARLY, LATE)]
    return count


def report(out, floor):
    c, families = out['count'], out['features']['families']
    print(f"count: {c['mean'][0]:.2f} -> {c['mean'][1]:.2f}, diff {c['difference']:+.3f} [{c['ci95'][0]:+.2f}, {c['ci95'][1]:+.2f}], "
          f"Welch p {c['p_welch']:.3f}, exact p {c['p_exact']:.3f}, g {c['hedges_g']:+.2f}")
    for g, v in sorted(families.items(), key=lambda kv: -kv[1]['mean_abs_shift']):
        print(f"  {g:32} n={v['n_features']:4d}  |shift| {v['mean_abs_shift']:.2f} [{v['ci95'][0]:.2f}, {v['ci95'][1]:.2f}]  "
              f"moved {v['share_moved']:.0%}  p {v['p_exact']:.5f}  floor {floor[g]['mean_abs_shift']:.2f}")
    print('map:', out['map'])


def main():
    d, F, rows, before, dates = anchored()
    rng = np.random.default_rng(SEED)
    count = counted(d, F, rows)

    table, families, (n_deals, every) = compare(F, rows[EARLY], rows[LATE], rng)
    _, floor, (floor_deals, floor_every) = compare(F, rows[before], rows[EARLY], rng)
    # The map sets these distances beside e13's mean distance between two labs, so they take e13's unit: the
    # within-plate spread over all eleven labs. The features here are scaled on the other ten labs, there on all eleven.
    with open('results/e13-baseline-density.json') as f:
        e13 = json.load(f)
    assert e13['n_features'] == F.n_features, (e13['n_features'], F.n_features)
    centre = {b: F.cent[rows[b]].mean(axis=0) for b in rows}

    def apart(a, b):
        return float(np.linalg.norm(centre[a] - centre[b]) / e13['within_plate_spread'])
    assert set(SLIDE) <= set(families), set(SLIDE) - set(families)
    out = {'lab': LAB, 'early': {'batch': EARLY, 'date': str(dates[EARLY].date())}, 'late': {'batch': LATE, 'date': str(dates[LATE].date())},
           'selection': 'the pair was picked after the data were seen; one batch per arm, so the plate is the unit and the result is about these two batches',
           'unit': 'plate (DMSO wells averaged within a plate, every plate one vote)',
           'count': {'feature': fd.COUNT, 'quantity': 'estimated nuclei per image field, 2 x value - 1', **count},
           'features': {'n': len(table), 'scale': 'SD of the other ten labs\' DMSO wells, z clipped to +-5', 'alpha': ALPHA,
                        'n_labelings': int(n_deals), 'every_labeling': every, 'resamples': BOOT, 'on_slide': list(SLIDE), 'families': families,
                        'all_moved': int((table.p_exact < ALPHA).sum()), 'share_moved': float((table.p_exact < ALPHA).mean())},
           'floor': {'early': before, 'late': EARLY, 'what': 'Batch 7 against the batch run just before it, same table',
                     'n_plates': [len(rows[before]), len(rows[EARLY])], 'n_labelings': int(floor_deals), 'every_labeling': floor_every,
                     'families': {g: floor[g] for g in families}},
           'map': {'unit': 'within-plate spread over all eleven labs, all features: the unit of e13\'s distance between two labs',
                   'spread': e13['within_plate_spread'], 'spread_from': 'results/e13-baseline-density.json',
                   'scaling': 'features z-scored on the other ten labs here, on all eleven in e13',
                   'batch_7_to_batch_11': apart(EARLY, LATE), 'batch_before_to_batch_7': apart(before, EARLY)}}
    with open('results/e23-same-count-different-cells.json', 'w') as f:
        json.dump(out, f, indent=1)
    table.assign(shift=table['shift'].round(3), p_exact=table.p_exact.round(5)).to_csv('results/e23-feature-shifts.csv', index=False)
    report(out, floor)


if __name__ == '__main__':
    main()
