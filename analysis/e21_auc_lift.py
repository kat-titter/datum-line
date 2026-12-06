"""e21: does the field's frame lift a model's score on a lab it never saw?

The task, written down before any run.

Name the compound   One positive-control well from a lab the model never saw: say which compound
                    it holds. Seven compounds (the ones labs agree on, e10), at one dose in every
                    lab (JUMP's positive controls, e19), on every compound plate. Whole labs are
                    held out: each lab in turn is the test lab. Score: one-vs-rest ROC AUC per
                    compound over the test lab's wells, then the plain mean over compounds.
                    Amended when the first run stopped on it, before any score was seen: one lab
                    has no wells of one compound (the results file names both). Its score is the
                    mean over the compounds it has, and a set of training labs that lacks a
                    compound is not used, since a model cannot name what it was never shown.
Same or different   Two wells from two labs, one of them the held-out lab: the same compound, or
                    not? No model is trained; a pair's score is the cosine between the two
                    wells. ROC AUC over pairs.
Harder form         Fixed before looking, because a batch's mean effect is already matched to the
                    right compound 93% of the time (e12): both tasks again with AMG900 left out.
                    AMG900 is the strongest control; the six that stay are the weak ones.
Arms                The well against its plate's DMSO mean, three ways (e12's, for single wells):
                    as measured | own controls | the field's frame. The frame never sees the
                    held-out lab: the other labs' DMSO wells set its space, and the held-out
                    lab's own DMSO wells teach only that lab's move. Identical wells in every arm.
Models              Two, both fixed here, neither tuned on anything:
                    nearest centroid     cosine between the well and each compound's mean effect
                                         over the training labs (lab means averaged)
                    logistic regression  e1's: inputs standardised on the training wells, L2, C = 1
Learning curve      m = 1 to 10 training labs out of the other ten, up to DRAWS sets per m with a
                    fixed seed (every set when fewer exist). The frame is always built from all
                    ten: m is the data a model team trains on, not the reference.
Lift                Delta AUC: the field's frame minus as measured, and minus own controls, for
                    the same held-out lab, wells and training labs; a lab's value is its mean
                    over draws. Interval: bootstrap over the eleven held-out labs as clusters,
                    BOOT resamples, 2.5th to 97.5th percentile. Pairs are redrawn PAIR_SEEDS times.
Control             Training labels shuffled (name the compound, logistic regression, SHUFFLES times
                    per held-out lab) and the held-out wells' labels shuffled (same or different):
                    both should land at 0.5. The interval is over held-out labs, as for the lift.
Left out            The batches whose positive controls failed (e10), as in e12.
Cost axis           Labs and plates. figures/worth.py holds deal sizes, no public price per plate,
                    so there is no dollar axis here.

Usage:  python analysis/e21_auc_lift.py [--draws 6] [--jobs 4]
        One held-out lab is one unit, kept in cache/e21/ under a name made from the settings and
        the inputs (the wells, the compounds, the failed batches): a rerun starts at the first missing lab,
        and a change in an input starts again. About forty minutes from an empty cache on a 16 GB laptop.
Needs:  cache/poscon/, results/e10-certificate-predicts-answer.json
Writes: results/e21-auc-lift.json, results/e21-points.csv
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import e1_lab_classifier as e1
import e10_certificate_predicts_answer as e10
import e12_field_normalization as e12
import field as fd

SEED = 0
DRAWS = 6             # sets of m training labs per held-out lab
PAIR_SEEDS = 3
SHUFFLES = 20         # of the training labels, per held-out lab and form
PAIR_WELLS = (1500, 4000)     # wells of the held-out lab, wells of the other labs: six million pairs a seed
BOOT = 10000
STRONGEST = 'AMG900'
ARMS = e12.ARMS
FORMS = ('all compounds', f'without {STRONGEST}')
UNITS = Path('cache/e21')


# ---------------------------------------------------------------- scores

def macro_auc(y, scores, classes):
    """One-vs-rest ROC AUC per class the wells hold, then the plain mean. scores has a column per class."""
    return float(np.mean([roc_auc_score(y == c, scores[:, i]) for i, c in enumerate(classes) if (y == c).any()]))


def unit_rows(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def centroid_scores(x_train, y_train, lab_train, x_test, classes):
    """Cosine between each test well and each compound's mean effect: lab means, averaged over labs."""
    centre = np.stack([np.mean([x_train[(y_train == c) & (lab_train == l)].mean(axis=0)
                                for l in np.unique(lab_train[y_train == c])], axis=0) for c in classes])
    return unit_rows(x_test) @ unit_rows(centre).T


def regression_scores(x_train, y_train, x_test, classes):
    model = e1.model().fit(x_train, y_train)
    assert list(model[-1].classes_) == list(classes), 'a compound is missing from the training labs'
    return model.predict_proba(x_test)


def pair_auc(a, y_a, b, y_b):
    """ROC AUC of the cosine between two wells for telling the same compound from a different one."""
    return float(roc_auc_score((y_a[:, None] == y_b[None, :]).ravel(), (unit_rows(a) @ unit_rows(b).T).ravel()))


def bootstrap(values, rng, n=BOOT):
    """Mean over clusters with a percentile interval from resampling the clusters."""
    v = np.asarray(values, float)
    means = v[rng.integers(len(v), size=(n, len(v)))].mean(axis=1)
    return {'mean': round(float(v.mean()), 4), 'ci95': [round(float(np.percentile(means, q)), 4) for q in (2.5, 97.5)],
            'labs_higher': f'{int((v > 0).sum())} of {len(v)}'}


# ---------------------------------------------------------------- one held-out lab

def wells_in_frame(meta, X, lab, pooled, failed, k, shrink):
    """Every positive-control well, three ways, in the frame built without the held-out lab."""
    name = meta.Metadata_JCP2022.map(e10.POSCON).to_numpy()
    batch_ok = np.array([(s, b) not in failed for s, b in zip(meta.Metadata_Source, meta.Metadata_Batch)])
    rng = np.random.default_rng([SEED, sorted(set(meta.Metadata_Source)).index(lab)])
    Z, P, W, C_field = e12.frame(meta, X, lab, k, rng)
    rows, arms = e12.wells_against_controls(meta, Z, P, W, C_field, shrink, control=e10.dmso_of(meta) & batch_ok,
                                            wells=np.isin(name, pooled) & batch_ok)
    return {'compound': name[rows].astype(str), 'lab': meta.Metadata_Source.to_numpy()[rows].astype(str),
            'plate': meta.Metadata_Plate.to_numpy()[rows].astype(str),
            **{m: arms[m].astype('float32') for m in ARMS}}


def wells_of(w, form):
    """The wells a form keeps, and the compounds among them."""
    keep = np.ones(len(w['lab']), bool) if form == FORMS[0] else w['compound'] != STRONGEST
    return keep, np.unique(w['compound'][keep])


def score(lab, w, form, task, model, m, draw, arm, auc, test, train):
    """One row of a unit: a score, and the wells and plates behind it."""
    return {'held_out': lab, 'form': form, 'task': task, 'model': model, 'm': m, 'draw': draw, 'arm': arm, 'auc': auc,
            'test_wells': int(test.sum()), 'train_wells': int(train.sum()), 'train_plates': int(pd.unique(w['plate'][train]).size)}


def lift_for(lab, w, labs, draws):
    """One unit: every task, form, model, m and draw for one held-out lab. One row per score."""
    held, others = w['lab'] == lab, [l for l in labs if l != lab]
    i = labs.index(lab)
    rows = []
    for form in FORMS:
        in_form, classes = wells_of(w, form)
        test = held & in_form
        y_test = w['compound'][test]

        def keep(task, model, m, draw, arm, auc, train):
            rows.append(score(lab, w, form, task, model, m, draw, arm, auc, test, train))

        for m in range(1, len(others) + 1):
            for draw, train_labs in enumerate(fd.subsets(others, m, draws, np.random.default_rng([SEED, i, m]))):
                train = np.isin(w['lab'], train_labs) & in_form
                y_train = w['compound'][train]
                if set(classes) - set(y_train):
                    continue                         # these labs never ran one of the compounds
                for arm in ARMS:
                    x_train, x_test = w[arm][train], w[arm][test]
                    keep('name the compound', 'nearest centroid', m, draw, arm,
                         macro_auc(y_test, centroid_scores(x_train, y_train, w['lab'][train], x_test, classes), classes), train)
                    keep('name the compound', 'logistic regression', m, draw, arm,
                         macro_auc(y_test, regression_scores(x_train, y_train, x_test, classes), classes), train)
        elsewhere = ~held & in_form
        for seed in range(PAIR_SEEDS):
            rng = np.random.default_rng([SEED, i, 100 + seed])
            a = rng.choice(np.flatnonzero(test), min(PAIR_WELLS[0], int(test.sum())), replace=False)
            b = rng.choice(np.flatnonzero(elsewhere), min(PAIR_WELLS[1], int(elsewhere.sum())), replace=False)
            for arm in ARMS:
                keep('same or different', 'cosine of two wells', len(others), seed, arm,
                     pair_auc(w[arm][a], w['compound'][a], w[arm][b], w['compound'][b]), elsewhere)
            keep('same or different', 'control: held-out labels shuffled', len(others), seed, 'raw',
                 pair_auc(w['raw'][a], rng.permutation(w['compound'][a]), w['raw'][b], w['compound'][b]), elsewhere)
    return pd.DataFrame(rows)


def shuffled_labels(lab, w, labs, shuffles=None):
    """The control for naming the compound: logistic regression trained on every other lab with the
    compounds' names shuffled among the training wells, as measured. One row per shuffle and form."""
    held, i, rows = w['lab'] == lab, labs.index(lab), []
    for form in FORMS:
        in_form, classes = wells_of(w, form)
        train, test = ~held & in_form, held & in_form
        for shuffle in range(SHUFFLES if shuffles is None else shuffles):
            names = np.random.default_rng([SEED, i, 99, shuffle]).permutation(w['compound'][train])
            auc = macro_auc(w['compound'][test], regression_scores(w['raw'][train], names, w['raw'][test], classes), classes)
            rows.append(score(lab, w, form, 'name the compound', 'control: training labels shuffled', len(labs) - 1, shuffle, 'raw', auc, test, train))
    return pd.DataFrame(rows)


def unit(lab, labs, folder, draws):
    """Runs in a worker: the held-out lab's wells are read from its file, its scores and its control written beside it."""
    parts = []
    for name, rows_for in ((f'{lab}-scores.csv', lambda w: lift_for(lab, w, labs, draws)),
                           (f'{lab}-shuffled{SHUFFLES}.csv', lambda w: shuffled_labels(lab, w, labs))):
        if not (folder / name).exists():
            rows_for(dict(np.load(folder / f'{lab}-wells.npz'))).to_csv(folder / f'{lab}.tmp', index=False)
            (folder / f'{lab}.tmp').replace(folder / name)
        parts.append(pd.read_csv(folder / name))
    return pd.concat(parts, ignore_index=True)


# ---------------------------------------------------------------- the table

def summarise(t, rng):
    """AUC by arm, the lift with its interval, and the learning curve, from one row per score."""
    top = int(t.m.max())
    per_lab = t.groupby(['form', 'task', 'model', 'm', 'arm', 'held_out'], as_index=False).agg(
        auc=('auc', 'mean'), draws=('auc', 'size'), test_wells=('test_wells', 'first'), train_plates=('train_plates', 'mean'))
    out = {}
    for (form, task, model), g in per_lab.groupby(['form', 'task', 'model']):
        wide = g.pivot_table(index=['m', 'held_out'], columns='arm', values='auc')
        entry = out.setdefault(form, {}).setdefault(task, {})[model] = {}
        if model.startswith('control'):             # against one half, with the same interval over held-out labs as the lift
            b = bootstrap(wide.loc[top, 'raw'] - 0.5, rng)
            entry.update({'auc': round(0.5 + b['mean'], 4), 'ci95': [round(0.5 + v, 4) for v in b['ci95']], 'labs_above_one_half': b['labs_higher'],
                          'draws_per_lab': int(g[g.m == top].draws.iloc[0]),
                          'by_held_out_lab': {l: round(float(v), 4) for l, v in wide.loc[top, 'raw'].items()}})
            continue

        def at(m):
            w = wide.loc[m]
            return {'auc': {ARMS[a]: round(float(w[a].mean()), 4) for a in ARMS},
                    'lift_over_as_measured': bootstrap(w['field'] - w['raw'], rng),
                    'lift_over_own_controls': bootstrap(w['field'] - w['own'], rng),
                    'own_controls_over_as_measured': bootstrap(w['own'] - w['raw'], rng),
                    'train_plates': round(float(g[g.m == m].train_plates.mean())),
                    'labs_at_0.99_or_more_in_every_arm': f'{int((w[list(ARMS)].min(axis=1) >= 0.99).sum())} of {len(w)}'}

        entry.update(at(top))
        entry['by_held_out_lab'] = {l: {ARMS[a]: round(float(r[a]), 4) for a in ARMS} for l, r in wide.loc[top].iterrows()}
        if g.m.nunique() > 1:
            entry['by_training_labs'] = {int(m): at(m) for m in sorted(g.m.unique())}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--k', type=int, default=e12.K)
    ap.add_argument('--shrink', type=float, default=e12.SHRINK)
    ap.add_argument('--draws', type=int, default=DRAWS)
    ap.add_argument('--jobs', type=int, default=4, help='held-out labs scored at once; each holds about 0.5 GB')
    a = ap.parse_args()
    e10_out = json.load(open('results/e10-certificate-predicts-answer.json'))
    pooled = e10_out['compounds_pooled']
    failed = {(f['lab'], f['batch']) for f in e10_out['batches_whose_positive_controls_failed']}
    built_from = fd.stamp(fd.poscon_stamp(), pooled, sorted(failed), PAIR_SEEDS, PAIR_WELLS, STRONGEST)
    folder = UNITS / f'k{a.k}-shrink{a.shrink}-draws{a.draws}-seed{SEED}-{built_from}'
    folder.mkdir(parents=True, exist_ok=True)
    labs = sorted(p.name for p in Path('cache/poscon').iterdir() if p.is_dir())
    if not all((folder / f'{lab}-wells.npz').exists() for lab in labs):
        meta, X, _ = e10.load()
        assert labs == sorted(set(meta.Metadata_Source))
        for lab in labs:
            if not (folder / f'{lab}-wells.npz').exists():
                with open(folder / f'{lab}.tmp', 'wb') as tmp:
                    np.savez(tmp, **wells_in_frame(meta, X, lab, pooled, failed, a.k, a.shrink))
                (folder / f'{lab}.tmp').replace(folder / f'{lab}-wells.npz')
                print(lab, 'in frame', flush=True)
        del meta, X
    os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '2')      # the workers share the cores
    from joblib import Parallel, delayed
    t = pd.concat(Parallel(n_jobs=a.jobs)(delayed(unit)(lab, labs, folder, a.draws) for lab in labs), ignore_index=True)
    wells = dict(np.load(folder / f'{labs[0]}-wells.npz'))
    out = {'settings': {'k': a.k, 'shrink': a.shrink, 'seed': SEED, 'draws_per_m': a.draws, 'pair_seeds': PAIR_SEEDS,
                        'pairs_per_seed': PAIR_WELLS[0] * PAIR_WELLS[1], 'bootstrap_resamples': BOOT, 'compounds': pooled,
                        'label_shuffles_per_lab': SHUFFLES, 'label_shuffle_seed': '[seed, index of the held-out lab, 99, shuffle]',
                        'batches_left_out_for_failed_positive_controls': len(failed)},
           'n_labs': len(labs), 'n_wells': int(len(wells['lab'])), 'n_plates': int(pd.unique(wells['plate']).size),
           'wells_by_lab': {l: int((wells['lab'] == l).sum()) for l in labs},
           'wells_by_compound': {c: int((wells['compound'] == c).sum()) for c in pooled},
           'compounds_a_lab_never_ran': {l: [c for c in pooled if not ((wells['lab'] == l) & (wells['compound'] == c)).any()]
                                         for l in labs if len(set(wells['compound'][wells['lab'] == l])) < len(pooled)},
           'chance': 0.5, **summarise(t, np.random.default_rng(SEED))}
    json.dump(out, open('results/e21-auc-lift.json', 'w'), indent=1)
    (t.groupby(['held_out', 'form', 'task', 'model', 'm', 'arm'], as_index=False)
      .agg(auc=('auc', 'mean'), draws=('auc', 'size'), test_wells=('test_wells', 'first'), train_plates=('train_plates', 'mean'))
      .round({'auc': 4, 'train_plates': 1}).to_csv('results/e21-points.csv', index=False))
    for form in FORMS:
        for task, models in out[form].items():
            for model, r in models.items():
                print(form, '|', task, '|', model, '|', json.dumps({k: v for k, v in r.items() if not k.startswith('by_')} if isinstance(r, dict) else r))


if __name__ == '__main__':
    main()
