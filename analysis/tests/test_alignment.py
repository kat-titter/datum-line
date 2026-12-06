"""Checks on e12's frame, e20 and e21, on a small synthetic field. Run from the repository root:

    PYTHONPATH=analysis python -m unittest discover analysis/tests
"""
import json
import unittest

import numpy as np
import pandas as pd

import e10_certificate_predicts_answer as e10
import e12_field_normalization as e12
import e20_alignment_by_labs as e20
import e21_auc_lift as e21
import field as fd
import lift_figures

K, SHRINK = 8, 0.2
COMPOUNDS = list(e10.POSCON)


def toy_field(n_labs=5, n_features=24, seed=0):
    """Labs that differ by an offset and a stretch of every feature; the positive controls, whose effect
    every lab sees through its own stretch. Two batches a lab, three plates a batch, 40 DMSO wells
    and four wells of each compound a plate."""
    rng = np.random.default_rng(seed)
    direction = {c: rng.normal(0, 3, n_features) for c in COMPOUNDS}
    rows, X = [], []
    for l in range(n_labs):
        offset, stretch = rng.normal(0, 1.5, n_features), rng.uniform(0.4, 2.5, n_features)
        for b in range(2):
            for p in range(3):
                for c in [e10.DMSO] * 40 + [c for c in COMPOUNDS for _ in range(4)]:
                    rows.append({'Metadata_Source': f'source_{l + 1}', 'Metadata_Batch': f'batch{b}',
                                 'Metadata_Plate': f'{l}-{b}-{p}', 'Metadata_JCP2022': c})
                    X.append(offset + stretch * (rng.normal(0, 1, n_features) + direction.get(c, 0)))
    return pd.DataFrame(rows), np.array(X, 'float32')


class Frame(unittest.TestCase):
    def test_single_wells_average_to_the_batch_effect(self):
        meta, X = toy_field()
        Z, P, W, C = e12.frame(meta, X, 'source_1', K, np.random.default_rng(0))
        eff = e12.effects_in(meta, Z, P, W, C, SHRINK)
        dmso = e10.dmso_of(meta)
        rows, arms = e12.wells_against_controls(meta, Z, P, W, C, SHRINK, control=dmso, wells=~dmso)
        m = meta.iloc[rows]
        for method in ('raw', 'own', 'field'):
            per_plate = pd.DataFrame(arms[method]).groupby([m.Metadata_Source.to_numpy(), m.Metadata_Batch.to_numpy(),
                                                            m.Metadata_JCP2022.to_numpy(), m.Metadata_Plate.to_numpy()]).mean()
            per_batch = per_plate.groupby(level=[0, 1, 2]).mean()
            for (s, b, j), v in per_batch.iterrows():
                np.testing.assert_allclose(v.to_numpy(), eff[method][(s, b, e10.POSCON[j])], atol=1e-4)   # the scaled wells are float32

    def test_the_reference_wells_alone_set_the_space(self):
        meta, X = toy_field()
        dmso, lab = e10.dmso_of(meta), meta.Metadata_Source.to_numpy()
        reference = dmso & np.isin(lab, ['source_2', 'source_3'])
        before = e12.frame(meta, X, 'source_1', K, np.random.default_rng(0), reference)
        moved = X.copy()
        moved[np.isin(lab, ['source_4', 'source_5'])] += 50.0          # labs outside the reference
        after = e12.frame(meta, moved, 'source_1', K, np.random.default_rng(0), reference)
        np.testing.assert_allclose(before[3], after[3], atol=1e-8)   # the field's covariance
        np.testing.assert_allclose(before[1][reference], after[1][reference], atol=1e-5)


class Alignment(unittest.TestCase):
    def test_sets_of_reference_labs(self):
        labs = [f'source_{i}' for i in range(2, 12)]
        rng = np.random.default_rng(0)
        self.assertEqual(len(fd.subsets(labs, 1, 6, rng)), 6)
        self.assertEqual(len(fd.subsets(labs, 10, 6, rng)), 1)
        some = fd.subsets(labs, 4, 6, rng)
        self.assertEqual(len(set(some)), 6)
        self.assertTrue(all(len(set(s)) == 4 and set(s) <= set(labs) for s in some))
        self.assertEqual(len(fd.subsets(labs[:3], 2, 6, rng)), 3)     # every set when there are that few

    def test_the_move_takes_the_lab_out_of_its_dmso_wells(self):
        meta, X = toy_field()
        acc = e20.named(meta, X, K, SHRINK)
        self.assertEqual(acc['n_labs'], 5)
        self.assertEqual(acc['n_wells'] + acc['n_wells_that_teach_the_move'], int(e10.dmso_of(meta).sum()))
        score = {k: v['balanced_accuracy'] for k, v in acc['balanced_accuracy'].items()}
        self.assertGreater(score['as measured'], 0.95)
        self.assertLess(score["field's frame"], 0.45)                  # chance is 0.2
        self.assertLess(score['control: training labels shuffled'], 0.45)

    def test_a_curve_from_one_judged_lab(self):
        meta, X = toy_field()
        labs = sorted(set(meta.Metadata_Source))
        replay = {l: {'batches': [{'batch': 'batch0'}, {'batch': 'batch1'}]} for l in labs}
        pooled = [e10.POSCON[c] for c in COMPOUNDS]
        t = pd.concat([e20.judged_lab(meta, X, l, labs, replay, pooled, set(), K, SHRINK, draws=2) for l in labs])
        self.assertEqual(sorted(t.m.unique()), [1, 2, 3, 4])
        self.assertFalse(any(l in ref.split() for l, ref in zip(t.lab, t.reference)))   # the judged lab never teaches
        out = e20.summarise(t)
        self.assertEqual(out['n_batches'], 10)
        flat, top = out['flat_lines_in_the_ten_lab_space'], out['by_reference_labs'][4]
        # the toy labs differ by a stretch of each feature, which a batch's own DMSO spread undoes exactly
        self.assertGreater(flat['own controls']['margin'], flat['as measured']['margin'])
        self.assertEqual(flat['as measured']['margin'], top['as measured, same space']['margin']['mean'])
        self.assertEqual(top["field's frame"]['margin']['draws'], 1)   # one way to take all four other labs
        self.assertEqual(out['by_reference_labs'][2]["field's frame"]['margin']['draws'], e20.FIELD_DRAWS)
        self.assertIn('control: labs dissolved', out['by_reference_labs'][1])
        self.assertNotIn('control: labs dissolved', out['by_reference_labs'][3])
        self.assertLess(out['control_wrong_controls']['margin']['mean'], top["field's frame"]['margin']['mean'])



class Lift(unittest.TestCase):
    def test_scores_on_cases_with_a_known_answer(self):
        rng = np.random.default_rng(0)
        y = np.repeat(['a', 'b', 'c'], 50)
        centre = {'a': [5, 0, 0], 'b': [0, 5, 0], 'c': [0, 0, 5]}
        x = np.array([centre[c] for c in y]) + rng.normal(0, 0.3, (150, 3))
        classes = np.unique(y)
        lab = np.tile(['l1', 'l2'], 75)
        self.assertEqual(e21.macro_auc(y, e21.centroid_scores(x, y, lab, x, classes), classes), 1.0)
        self.assertEqual(e21.macro_auc(y, e21.regression_scores(x, y, x, classes), classes), 1.0)
        self.assertEqual(e21.pair_auc(x[::2], y[::2], x[1::2], y[1::2]), 1.0)
        two = y != 'c'                                                 # a lab that never ran one compound is scored on the two it has
        self.assertEqual(e21.macro_auc(y[two], e21.centroid_scores(x, y, lab, x[two], classes), classes), 1.0)
        noise = rng.normal(0, 1, (150, 3))                             # wells that say nothing must score one half
        self.assertAlmostEqual(e21.macro_auc(y, e21.centroid_scores(x, y, lab, noise, classes), classes), 0.5, delta=0.08)
        self.assertAlmostEqual(e21.pair_auc(noise[::2], y[::2], x[1::2], y[1::2]), 0.5, delta=0.05)

    def test_bootstrap_over_labs(self):
        b = e21.bootstrap([0.01, 0.02, 0.03, -0.01, 0.02], np.random.default_rng(0), n=2000)
        self.assertEqual(b['mean'], 0.014)
        self.assertEqual(b['labs_higher'], '4 of 5')
        self.assertTrue(b['ci95'][0] < b['mean'] < b['ci95'][1])
        self.assertEqual(e21.bootstrap([0.02] * 5, np.random.default_rng(0), n=100)['ci95'], [0.02, 0.02])

    def test_one_held_out_lab_end_to_end(self):
        meta, X = toy_field()
        labs = sorted(set(meta.Metadata_Source))
        pooled = [e10.POSCON[c] for c in COMPOUNDS]
        missing = (meta.Metadata_Source == 'source_5') & (meta.Metadata_JCP2022 == COMPOUNDS[2])   # one lab never ran one compound
        meta, X = meta[~missing].reset_index(drop=True), X[~missing.to_numpy()]
        wells = {l: e21.wells_in_frame(meta, X, l, pooled, set(), K, SHRINK) for l in labs}
        t = pd.concat([e21.lift_for(l, wells[l], labs, draws=4) for l in labs] + [e21.shuffled_labels(l, wells[l], labs, shuffles=3) for l in labs])
        self.assertEqual(set(t.form), set(e21.FORMS))
        alone = t[(t.m == 1) & (t.held_out == 'source_1') & (t.arm == 'raw') & (t.model == 'nearest centroid') & (t.form == e21.FORMS[0])]
        self.assertEqual(len(alone), 3)                                # of four single labs, the one that lacks a compound is not used
        named = t[(t.task == 'name the compound') & (t.model == 'logistic regression')]
        self.assertEqual(sorted(named.m.unique()), [1, 2, 3, 4])
        self.assertTrue(((named.train_wells > 0) & (named.test_wells > 0)).all())
        harder = t[t.form == e21.FORMS[1]]
        self.assertEqual(harder[harder.held_out == 'source_1'].test_wells.iloc[0], 2 * 3 * 4 * (len(COMPOUNDS) - 1))   # batches, plates, wells, compounds
        out = e21.summarise(t, np.random.default_rng(0))
        easy = out[e21.FORMS[0]]
        self.assertGreater(easy['name the compound']['logistic regression']['auc']['as measured'], 0.9)
        shuffled = easy['name the compound']['control: training labels shuffled']
        self.assertAlmostEqual(shuffled['auc'], 0.5, delta=0.15)
        self.assertEqual(shuffled['draws_per_lab'], 3)
        self.assertTrue(shuffled['ci95'][0] <= shuffled['auc'] <= shuffled['ci95'][1])
        self.assertAlmostEqual(easy['same or different']['control: held-out labels shuffled']['auc'], 0.5, delta=0.05)
        self.assertEqual(sorted(easy['name the compound']['nearest centroid']['by_training_labs']), [1, 2, 3, 4])



class Figures(unittest.TestCase):
    def test_both_figures_draw_from_results_and_parse(self):
        import xml.etree.ElementTree as ET
        meta, X = toy_field()
        labs = sorted(set(meta.Metadata_Source))
        pooled = [e10.POSCON[c] for c in COMPOUNDS]
        replay = {l: {'batches': [{'batch': 'batch0'}, {'batch': 'batch1'}]} for l in labs}
        settings = {'draws_per_m': 2, 'compounds': pooled}
        curve = pd.concat([e20.judged_lab(meta, X, l, labs, replay, pooled, set(), K, SHRINK, draws=2) for l in labs])
        e20_results = {'settings': settings, 'named': e20.named(meta, X, K, SHRINK), 'curve': e20.summarise(curve)}
        wells = {l: e21.wells_in_frame(meta, X, l, pooled, set(), K, SHRINK) for l in labs}
        scores = pd.concat([e21.lift_for(l, wells[l], labs, draws=2) for l in labs])
        e21_results = {'settings': settings, 'n_labs': len(labs), 'n_wells': len(wells[labs[0]]['lab']), **e21.summarise(scores, np.random.default_rng(0))}
        e20_results, e21_results = (json.loads(json.dumps(r)) for r in (e20_results, e21_results))     # as the figures read them, from files
        for svg in (lift_figures.e20_figure(e20_results), lift_figures.e21_figure(e21_results, e21.FORMS[0], 'logistic regression')):
            root = ET.fromstring(svg)
            self.assertTrue(root.tag.endswith('svg'))
            self.assertGreater(len(root.findall('.//{http://www.w3.org/2000/svg}polyline')), 3)     # the curves are drawn
            self.assertNotIn('nan', svg)


if __name__ == '__main__':
    unittest.main()
