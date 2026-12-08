"""Checks on e22 on a toy field whose answer is planted. Run from the repository root:

    PYTHONPATH=analysis python -m unittest analysis.tests.test_variance_by_factor
"""
import unittest
import xml.dom.minidom

import numpy as np
import pandas as pd

import e10_certificate_predicts_answer as e10
import e22_variance_by_factor as e22
import field as fd

COMPOUNDS = list(e10.POSCON)
ROWS = 'ABCDEFGHIJKLMNOP'


def toy(n_labs=4, n_features=16, lab_size=3.0, drug_size=4.0, row_size=0.0, seed=0):
    """Labs offset by lab_size, batches and plates by small offsets, controls by drug_size along their own
    direction; DMSO in columns 2 and 23 of every row, each control in four wells of columns 1 and 24, as
    JUMP lays out its 384-well plates. row_size plants a row effect on every well."""
    rng = np.random.default_rng(seed)
    direction = {c: rng.normal(0, drug_size, n_features) for c in COMPOUNDS}
    row_effect = {r: rng.normal(0, row_size, n_features) for r in ROWS}
    meta, X, wells = [], [], []
    for l in range(n_labs):
        lab = rng.normal(0, lab_size, n_features)
        for b in range(2):
            batch = rng.normal(0, 0.5, n_features)
            for p in range(3):
                plate = rng.normal(0, 0.3, n_features)
                layout = [(e10.DMSO, f'{r}{c:02d}') for r in ROWS for c in (2, 23)]
                layout += [(c, f'{ROWS[(i + 2 * k) % 16]}{(1, 24)[k % 2]:02d}') for i, c in enumerate(COMPOUNDS) for k in range(4)]
                for c, w in layout:
                    meta.append({'Metadata_Source': f'source_{l + 1}', 'Metadata_Batch': f'batch{b}',
                                 'Metadata_Plate': f'{l}-{b}-{p}', 'Metadata_JCP2022': c})
                    X.append(lab + batch + plate + direction.get(c, 0) + row_effect[w[0]] + rng.normal(0, 1, n_features))
                    wells.append(w)
    return pd.DataFrame(meta), np.array(X, 'float32'), np.array(wells)


class Shares(unittest.TestCase):
    def test_a_nest_adds_to_one_and_finds_the_planted_lab(self):
        meta, X, _ = toy()
        lab, batch, plate = (meta[c].to_numpy() for c in ('Metadata_Source', 'Metadata_Batch', 'Metadata_Plate'))
        s = e22.nest_shares(X, lab, batch, plate, np.random.default_rng(0), shuffles=5)
        self.assertAlmostEqual(sum(s[k]['share'] for k in ('lab', 'batch', 'plate', 'well')), 1, places=3)
        self.assertGreater(s['lab']['share'], 0.4)
        self.assertGreater(s['lab']['share'], s['lab']['shuffled_max'])    # beyond its own shuffled share
        self.assertLess(s['plate']['shuffled_mean'], s['plate']['share'] + 0.05)

    def test_a_null_lab_lands_on_its_shuffled_share(self):
        meta, X, _ = toy(lab_size=0.0)
        lab, batch, plate = (meta[c].to_numpy() for c in ('Metadata_Source', 'Metadata_Batch', 'Metadata_Plate'))
        s = e22.nest_shares(X, lab, batch, plate, np.random.default_rng(0), shuffles=10)
        self.assertLess(s['lab']['share'], s['lab']['shuffled_max'] * 1.5 + 0.02)

    def test_deal_keeps_counts_inside_each_parent(self):
        rng = np.random.default_rng(1)
        unit = np.repeat(np.arange(12), 5)
        label = np.repeat(np.array(list('aabbccaabbcc')), 5)
        parent = np.repeat(np.array([0] * 6 + [1] * 6), 5)
        dealt = e22.deal(unit, label, parent, rng)
        for p in (0, 1):
            self.assertEqual(sorted(dealt[parent == p]), sorted(label[parent == p]))
        self.assertTrue((pd.Series(dealt).groupby(unit).nunique() == 1).all())     # a unit still carries one label

    def test_position_finds_a_planted_row_and_not_an_absent_one(self):
        for size, found in ((0.0, False), (2.0, True)):
            meta, X, wells = toy(row_size=size)
            dm = e10.dmso_of(meta)
            row, col, ring = fd.well_position(wells[dm], meta.Metadata_Plate.to_numpy()[dm])
            s = e22.position_shares(X[dm], meta.Metadata_Source.to_numpy()[dm], meta.Metadata_Plate.to_numpy()[dm],
                                    {'row': row, 'column': col}, np.random.default_rng(0), shuffles=10)
            self.assertEqual(s['row']['share'] > 2 * s['row']['shuffled_max'], found, (size, s['row']))


class Position(unittest.TestCase):
    def test_rows_columns_and_rings_on_both_plate_formats(self):
        row, col, ring = fd.well_position(['A01', 'B02', 'C03', 'P24', 'AF48', 'C04', 'AA03'], ['p', 'p', 'p', 'p', 'q', 'q', 'q'])
        self.assertEqual(list(row), [1, 2, 3, 16, 32, 3, 27])
        self.assertEqual(list(col), [1, 2, 3, 24, 48, 4, 3])
        self.assertEqual(list(ring), [0, 1, 2, 0, 0, 2, 2])
        with self.assertRaises(ValueError):
            fd.well_position(['1A'], ['p'])


class Run(unittest.TestCase):
    def test_profile_shares_keep_the_drug_and_drop_the_lab_after_alignment(self):
        meta, X, wells = toy(n_labs=4, lab_size=4.0)
        res, pts = e22.profile_shares(meta, X, wells, k=8, shrink=0.2, shuffles=3)
        measured, field = res['arms']['as measured'], res['arms']["field's frame"]
        self.assertGreater(measured['nest']['lab']['share'], 0.3)
        self.assertLess(field['nest']['lab']['share'], measured['nest']['lab']['share'] / 3)
        self.assertGreater(field['drug']['drug']['share'], 0.3)
        self.assertEqual(res['n_dmso_wells_measured'] + res['n_control_wells'], res['n_wells_measured'])
        self.assertEqual(set(pts.drug), {'DMSO', *e10.POSCON.values()})
        # both arms on the as-measured scale: the field's share of its own total, times its total over the measured one
        row = {r['factor']: r for r in e22.ranked({'profiles': res})}['lab']
        ratio = field['nest']['total_variance_per_well'] / measured['nest']['total_variance_per_well']
        self.assertAlmostEqual(row['aligned'], field['nest']['lab']['share'] * ratio, places=5)

    def test_the_figure_draws_and_parses(self):
        meta, X, wells = toy()
        res = {'profiles': e22.profile_shares(meta, X, wells, k=8, shrink=0.2, shuffles=2)[0]}
        pts = e22.profile_shares(meta, X, wells, k=8, shrink=0.2, shuffles=1)[1]
        pts.loc[pts.index[:20], 'lab'] = 'source_2'
        res['ranked'] = e22.ranked(res)
        svg = e22.draw(res, pts)
        xml.dom.minidom.parseString(svg)
        self.assertIn('not testable', svg)


if __name__ == '__main__':
    unittest.main()
