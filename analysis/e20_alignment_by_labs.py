"""e20: does aligning labs on their DMSO wells alone take the lab out, and does the gain grow as labs join?

Slide 04 says labs look different. Slide 06 says every lab that joins sharpens normal. e12 sits
between them: a move learned on DMSO wells only makes a lab's drug answers agree better with
other labs'. Two things e12 does not show are asked here, in e12's frame and with its helpers.

(a) After the move, can the lab still be named?
    Wells       DMSO wells of every cached compound plate. Each plate's DMSO wells are dealt into
                two halves with a fixed seed: one half teaches the move, the other half is what the
                classifier sees. The same wells in every arm.
    Space       e12's: features scaled on DMSO wells, clipped, K principal components. Nobody is
                judged on a drug here, so every lab's DMSO wells set the space (as in e13).
    As measured the well's place in that space
    Plate       the well minus its plate's DMSO mean: the location is gone, the spread is not
    Own         the same, each feature in units of the batch's own DMSO spread (e12's Own)
    Field       the same, moved by e12's move for the batch (e12's Field)
    Classifier  e1's, unchanged: logistic regression, whole plates held out five ways. Balanced
                accuracy; chance is 1 in the number of labs.
    Controls    training labels shuffled (should land at chance); every feature instead of K
                components (e1's own input on these wells, to tie the table to e1); the field's
                frame with each component's square added, because a straight-line classifier
                cannot read a difference in spread and a lab might still be named by it

(b) Does the gain on positive controls grow with the number of labs in the reference?
    Reference   m of the other labs, m = 1 to 10, the judged lab never among them. Everything e12
                takes from "every other lab" is taken from these m labs' DMSO wells alone: the
                scale, the components, the covariance every batch is moved onto.
    Test        e12's, unchanged: each batch of the judged lab against the mean effect of all ten
                other labs, on the compounds labs agree on (e10). Agreement, and margin: agreement
                with the right compound minus the wrong ones. Only DMSO wells teach the move.
    Draws       DRAWS sets of m labs per judged lab, fixed seed (every set when fewer exist): one
                frame takes 20 to 40 s, so three sets is what two to three hours buy. A draw of the
                whole field is one of its sets for each judged lab, chosen independently; its number
                is the mean over every batch, as e12 reports. Mean and 10th to 90th percentile over
                FIELD_DRAWS such draws (e13's form). The band is the spread from which labs are in
                the reference, as far as three sets per judged lab can show it.
    Flat lines  as measured and own controls, in the ten-lab space: e12's numbers, recomputed here
    Same space  as measured in the m-lab space, kept beside each point, so the part of a change
                that comes from the space and the part that comes from the move can be told apart
    Controls    wrong controls: each batch moved by the DMSO wells of a batch from another lab
                (the map learned with lab labels shuffled); labs dissolved: the reference is the
                same number of DMSO wells drawn from all ten labs at once (at m = 1, 2, 4, 8), so a
                rise with m that only reflects more wells would show here too; the batches whose positive controls
                failed are left out, as in e12

Usage:  python analysis/e20_alignment_by_labs.py [--draws 3] [--only named|curve]
        One judged lab at one m is one unit, kept in cache/e20/ as it finishes: a rerun starts at
        the first missing one. m runs in the order 10, 1, 2, 5, then the rest, and the results file
        is rewritten after each m with what is in so far (curve_status says which m are still out). About three hours from an empty cache on a 16 GB laptop, almost all of it (b).
Needs:  cache/poscon/, results/e9-replay.json, results/e10-certificate-predicts-answer.json
Writes: results/e20-alignment-by-labs.json, results/e20-points.csv
"""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score

import e1_lab_classifier as e1
import e10_certificate_predicts_answer as e10
import e12_field_normalization as e12
import e13_baseline_density as e13

SEED = 0
DRAWS = 3             # sets of m reference labs per judged lab
FIELD_DRAWS = 400     # draws of the whole field: one of its sets for each judged lab
DISSOLVED_AT = (1, 2, 4, 8)   # the control needs a mean at a few m, not a band at each
WRONG_DRAWS = 20      # shuffles of which batch's DMSO wells teach which batch's move
ARMS = {'raw': 'as measured', 'own': 'own controls', 'field': "field's frame"}
UNITS = Path('cache/e20')


def dmso_of(meta):
    return (meta.Metadata_JCP2022 == e10.DMSO).to_numpy()


# ---------------------------------------------------------------- (a) can the lab still be named?

def named(meta, X, k, shrink, seed=SEED):
    """Balanced accuracy of e1's classifier on the held-back half of every plate's DMSO wells, arm by arm."""
    rng = np.random.default_rng(seed)
    dmso = dmso_of(meta)
    teaches = dmso & (rng.random(len(meta)) < 0.5)
    Z, P, W, C_field = e12.frame(meta, X, None, k, rng)
    rows, arms = e12.wells_against_controls(meta, Z, P, W, C_field, shrink, control=teaches, wells=dmso & ~teaches)
    del Z
    y, plate = meta.Metadata_Source.to_numpy()[rows], meta.Metadata_Plate.to_numpy()[rows]
    inputs = {'as measured': P[rows], "plate's DMSO mean removed": arms['raw'], **{ARMS[m]: arms[m] for m in ('own', 'field')},
              "control: field's frame, squares added": np.hstack([arms['field'], arms['field'] ** 2]),
              'control: every feature, as e1 reads them': X[rows]}

    def score(x, permute_seed=None):
        cv = e1.cross_validate(x, y, plate, permute_seed=permute_seed)
        return {'balanced_accuracy': round(float(balanced_accuracy_score(y, cv['pred'])), 4),
                'per_fold': [round(float(v), 4) for v in cv['per_fold']],
                'converged': all(f['converged'] for f in cv['fits'])}

    out = {name: score(x) for name, x in inputs.items()}
    out['control: training labels shuffled'] = score(inputs['as measured'], permute_seed=seed)
    batches = pd.unique(meta.Metadata_Source.to_numpy()[rows] + '/' + meta.Metadata_Batch.to_numpy()[rows])
    return {'n_wells': int(len(rows)), 'n_wells_that_teach_the_move': int(teaches.sum()), 'n_plates': int(pd.unique(plate).size),
            'n_batches': int(len(batches)), 'n_labs': int(pd.unique(y).size), 'chance': round(1 / pd.unique(y).size, 4),
            'folds': e1.N_FOLDS, 'balanced_accuracy': out}


# ---------------------------------------------------------------- (b) the curve over reference labs

def subsets(labs, m, draws, rng):
    """Up to `draws` different sets of m labs: every set when there are that few, else random ones."""
    every = list(itertools.combinations(labs, m))
    if len(every) <= draws:
        return every
    return [every[i] for i in sorted(rng.choice(len(every), draws, replace=False))]


def batch_scores(E, lab, failed, batches, pooled):
    """Per batch of the judged lab, over the pooled compounds: agreement with the field and margin over the wrong compound."""
    t = pd.DataFrame([{'batch': b, **agree} for b, c, _, agree in e12.against_field(E, lab, failed)
                      if b in batches and c in pooled])
    t = t.groupby('batch')[['agree_field', 'agree_wrong']].mean()
    return t.agree_field, t.agree_field - t.agree_wrong


def wrong_controls(meta, P, C_field, shrink, raw, rng):
    """Every effect moved by the DMSO wells of a batch from another lab: the move, with its labels shuffled."""
    dmso = dmso_of(meta)
    half = e12.sqrtm(C_field)
    idx = {key: rows[dmso[rows]] for key, rows in meta.groupby(['Metadata_Source', 'Metadata_Batch']).indices.items()}
    keys = [key for key, rows in idx.items() if len(rows) >= e12.MIN_DMSO]
    move = {key: e12.batch_move(P[idx[key]], C_field, half, shrink) for key in keys}
    out = []
    for _ in range(WRONG_DRAWS):
        other = {key: keys[rng.choice([i for i, o in enumerate(keys) if o[0] != key[0]])] for key in keys}
        out.append({(s, b, c): move[other[(s, b)]] @ v for (s, b, c), v in raw.items()})
    return out


def judged_lab(meta, X, lab, labs, replay, pooled, failed, k, shrink, draws, ms=None):
    """Every draw of every m (or of the m named) for one judged lab, one row per batch."""
    batches = {b['batch'] for b in replay[lab]['batches']}
    source, dmso = meta.Metadata_Source.to_numpy(), dmso_of(meta)
    others = [l for l in labs if l != lab]
    field_wells = np.flatnonzero(dmso & (source != lab))
    rows = []

    def keep(E, arm, m, draw, reference):
        agree, margin = batch_scores(E, lab, failed, batches, pooled)
        rows.extend({'lab': lab, 'm': m, 'draw': draw, 'reference': reference, 'arm': arm, 'batch': b,
                     'agree': agree[b], 'margin': margin[b]} for b in agree.index)

    for m in ms or range(1, len(others) + 1):
        for draw, ref_labs in enumerate(subsets(others, m, draws, np.random.default_rng([SEED, labs.index(lab), m]))):
            rng = np.random.default_rng([SEED, labs.index(lab), m, draw])
            reference = dmso & np.isin(source, ref_labs)
            Z, P, W, C_field = e12.frame(meta, X, lab, k, rng, reference)
            eff = e12.effects_in(meta, Z, P, W, C_field, shrink)
            del Z
            for method in ARMS:
                keep(eff[method], method, m, draw, ' '.join(ref_labs))
            if m == len(others):
                for i, E in enumerate(wrong_controls(meta, P, C_field, shrink, eff['raw'], rng)):
                    keep(E, 'wrong controls', m, i, 'moves shuffled between labs')
            elif draw == 0 and m in DISSOLVED_AT:
                mixed = np.zeros(len(meta), bool)
                mixed[rng.choice(field_wells, int(reference.sum()), replace=False)] = True
                eff = e12.effects_for(meta, X, lab, k, shrink, rng, mixed)
                keep(eff['field'], 'labs dissolved', m, draw, f'{int(mixed.sum())} DMSO wells from all {len(others)} labs')
            print(lab, m, draw, flush=True)
    return pd.DataFrame(rows)


def field_wide(t, rng=None):
    """One number per draw of the whole field: the mean over every batch, each judged lab giving one of its draws."""
    per = t.groupby(['lab', 'draw'])[['agree', 'margin']].agg(['sum', 'size'])
    labs = [per.loc[l] for l in per.index.get_level_values('lab').unique()]
    if all(len(g) == 1 for g in labs) or rng is None:           # nothing to choose between, or draws that go together
        return t.groupby('draw').filter(lambda g: g.lab.nunique() == t.lab.nunique()).groupby('draw')[['agree', 'margin']].mean()
    picks = [g.to_numpy()[rng.integers(len(g), size=FIELD_DRAWS)] for g in labs]     # per lab: sum, n, sum, n
    total = np.sum(picks, axis=0)
    return pd.DataFrame({'agree': total[:, 0] / total[:, 1], 'margin': total[:, 2] / total[:, 3]})


def summarise(t):
    """The curve, its flat lines and its controls, from one row per (judged lab, m, draw, arm, batch)."""
    top = int(t.m.max())
    arm = {a: g for a, g in t.groupby('arm')}
    flat = {ARMS[a]: {v: round(float(arm[a][arm[a].m == top][v].mean()), 3) for v in ('agree', 'margin')} for a in ('raw', 'own')}
    by_m = {}
    for m in sorted(t.m.unique()):
        by_m[int(m)] = point = {}
        for name, a in (("field's frame", 'field'), ('as measured, same space', 'raw'), ('own controls, same space', 'own'),
                        ('control: labs dissolved', 'labs dissolved')):
            if a in arm and (arm[a].m == m).any():
                d = field_wide(arm[a][arm[a].m == m], np.random.default_rng([SEED, int(m)]))
                point[name] = {v: e13.spread_of(d[v]) for v in ('agree', 'margin')}
    field = arm['field']
    first, last = (field[field.m == m].groupby(['lab', 'batch'])[['agree', 'margin']].mean() for m in (int(t.m.min()), top))
    wrong = field_wide(arm['wrong controls'])
    labs = {l: {int(m): {v: round(float(h[v].mean()), 3) for v in ('agree', 'margin')} for m, h in g.groupby('m')}
            for l, g in field.groupby('lab')}
    return {'n_labs': int(t.lab.nunique()), 'n_batches': int(len(last)), 'reference_labs': [int(m) for m in sorted(t.m.unique())],
            'flat_lines_in_the_ten_lab_space': flat, 'by_reference_labs': by_m,
            'fewest_reference_labs': int(t.m.min()),
            'batches_higher_with_all_labs_than_with_one': {v: f'{int((last[v] > first[v]).sum())} of {len(last)}' for v in ('agree', 'margin')},
            'gain_from_one_lab_to_all': {v: round(float(last[v].mean() - first[v].mean()), 3) for v in ('agree', 'margin')},
            'control_wrong_controls': {v: e13.spread_of(wrong[v]) for v in ('agree', 'margin')},
            'field_frame_by_judged_lab': labs}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--k', type=int, default=200)
    ap.add_argument('--shrink', type=float, default=0.2)
    ap.add_argument('--draws', type=int, default=DRAWS)
    ap.add_argument('--only', choices=('named', 'curve'), help='run one half; the other is read from the last results file')
    a = ap.parse_args()
    replay = json.load(open('results/e9-replay.json'))['labs']
    e10_out = json.load(open('results/e10-certificate-predicts-answer.json'))
    pooled = e10_out['compounds_pooled']
    failed = {(f['lab'], f['batch']) for f in e10_out['batches_whose_positive_controls_failed']}
    target = Path('results/e20-alignment-by-labs.json')
    out = json.load(open(target)) if a.only and target.exists() else {}
    meta, X, _ = e10.load()
    labs = sorted(set(meta.Metadata_Source) & set(replay))
    out['settings'] = {'k': a.k, 'shrink': a.shrink, 'seed': SEED, 'draws_per_m': a.draws, 'compounds': pooled,
                       'batches_left_out_for_failed_positive_controls': len(failed),
                       'n_wells': int(len(meta)), 'n_plates': int(meta.Metadata_Plate.nunique())}
    out.setdefault('curve_status', 'pending: not run yet')

    def write():
        json.dump(out, open(target.with_suffix('.tmp'), 'w'), indent=1)
        target.with_suffix('.tmp').replace(target)

    if a.only != 'curve':
        out['named'] = named(meta, X, a.k, a.shrink)
        print(json.dumps(out['named'], indent=1), flush=True)
        write()
    if a.only != 'named':
        units = UNITS / f'k{a.k}-shrink{a.shrink}-draws{a.draws}-seed{SEED}'
        units.mkdir(parents=True, exist_ok=True)
        top = len(labs) - 1
        order = [m for m in (top, 1, 2, 5) if m <= top] + [m for m in range(3, top) if m != 5]
        for i, m in enumerate(order):
            for lab in labs:
                done = units / f'{lab}-m{m}.csv'
                if not done.exists():
                    judged_lab(meta, X, lab, labs, replay, pooled, failed, a.k, a.shrink, a.draws, ms=[m]).to_csv(units / f'{lab}-m{m}.tmp', index=False)
                    (units / f'{lab}-m{m}.tmp').replace(done)
            if i == 0:
                continue                    # a curve needs two points
            t = pd.concat([pd.read_csv(units / f'{lab}-m{n}.csv') for n in order[:i + 1] for lab in labs], ignore_index=True)
            out['curve'] = summarise(t)
            left = sorted(order[i + 1:])
            out['curve_status'] = f"partial: m = {', '.join(map(str, left))} still running" if left else 'complete'
            (t.groupby(['lab', 'm', 'draw', 'reference', 'arm'], as_index=False)
              .agg(n_batches=('batch', 'size'), agree=('agree', 'mean'), margin=('margin', 'mean'))
              .round({'agree': 4, 'margin': 4}).to_csv('results/e20-points.csv', index=False))
            write()
            print(json.dumps({k: v for k, v in out['curve'].items() if k != 'field_frame_by_judged_lab'}, indent=1), flush=True)
    write()

if __name__ == '__main__':
    main()
