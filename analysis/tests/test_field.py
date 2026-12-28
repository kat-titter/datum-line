"""Checks on the shared geometry, on small synthetic data. Run from the repository root:

    PYTHONPATH=analysis python -m unittest discover analysis/tests
"""
import tempfile
import unittest
from pathlib import Path

import e9_replay as e9
import e10_certificate_predicts_answer as e10
import field as fd
import numpy as np
import pandas as pd


def synthetic(shift_last_batch=0.0, n_features=40, seed=0):
    """Three labs, four dated batches each, three plates per batch, eight wells per plate."""
    rng = np.random.default_rng(seed)
    centre = {'source_1': 0.0, 'source_2': 6.0, 'source_3': -6.0}
    rows, X = [], []
    for lab, c in centre.items():
        for b in range(4):
            for p in range(3):
                for w in range(8):
                    rows.append({'Metadata_Source': lab, 'Metadata_Batch': f'2021060{b + 1}_run{b}',
                                 'Metadata_Plate': f'{lab}-{b}-{p}', 'Metadata_Well': f'A{w:02d}',
                                 fd.COUNT: 100.0, 'Metadata_AllVehicle': False})
                    x = rng.normal(c, 1.0, n_features)
                    if lab == 'source_1' and b == 3:
                        x = x + shift_last_batch
                    X.append(x)
    d = pd.DataFrame(rows)
    return d, pd.DataFrame(np.array(X, 'float32'), columns=[f'Cells_Texture_f{i}' for i in range(n_features)])


class OneLabLoader(unittest.TestCase):
    def test_one_lab_read_by_plate_matches_the_whole_table(self):
        import os

        import e1_lab_classifier as e1
        d, X = synthetic(shift_last_batch=2.0)
        X = X.assign(Cells_Texture_null=np.r_[np.nan, np.ones(len(X) - 1)].astype('float32'), Cells_Texture_flat=np.float32(3))
        whole = fd.Field(d, e1.feature_matrix(pd.concat([d, X], axis=1)).drop(columns=[fd.COUNT], errors='ignore'), 'source_2')
        here, wells = os.getcwd(), e1.WELLS
        with tempfile.TemporaryDirectory() as folder:
            try:
                os.chdir(folder)
                os.mkdir('metadata')
                e1.WELLS = Path('wells')
                d[['Metadata_Source', 'Metadata_Plate', 'Metadata_Batch']].drop_duplicates().to_csv('metadata/plate.csv.gz', index=False)
                for (lab, plate), rows in d.groupby(['Metadata_Source', 'Metadata_Plate']):
                    Path('wells', lab).mkdir(parents=True, exist_ok=True)
                    pd.concat([rows[['Metadata_Source', 'Metadata_Plate', 'Metadata_Well', fd.COUNT]], X.loc[rows.index]], axis=1).to_parquet(f'wells/{lab}/{plate}.parquet')
                own, Xo, scale = fd.load_lab('source_2')
            finally:
                os.chdir(here)
                e1.WELLS = wells
        self.assertEqual(list(Xo.columns), list(whole.features))            # the null and the constant columns are gone
        self.assertEqual(scale['n_wells'], int((d.Metadata_Source != 'source_2').sum()))
        one = fd.Field(own, Xo, 'source_2', scale={**scale, 'spread': whole.spread})
        rows = whole.of('source_2')
        self.assertEqual(list(one.plates), list(whole.plates[rows]))
        np.testing.assert_allclose(one.cent, whole.cent[rows], atol=1e-4)
        np.testing.assert_allclose(one.cells, whole.cells[rows])
        self.assertEqual(one.spread, whole.spread)


class PosconLoader(unittest.TestCase):
    def test_one_array_keeps_the_wells_and_columns_a_concat_would(self):
        rng = np.random.default_rng(0)
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder) / 'poscon'
            cache.mkdir()
            frames = []
            for lab, dtype, extra in (('source_1', 'float32', True), ('source_2', 'float64', False)):
                for plate in ('p1', 'p2'):
                    d = pd.DataFrame(rng.normal(size=(6, 5)), columns=['Cells_a', 'Cells_b', 'Cells_null', 'Cells_huge', 'Cells_inf']).astype(dtype)
                    d['Cells_constant'] = np.array(0.1, dtype)
                    d.loc[2, 'Cells_null'] = np.nan
                    d.loc[1, 'Cells_huge'] = 1e7
                    d.loc[3, 'Cells_inf'] = np.inf
                    if extra:
                        d['Cells_only_one_lab_has'] = 1.0 + rng.normal(size=6).astype(dtype)
                    d['Metadata_Source'], d['Metadata_Batch'], d['Metadata_Plate'] = lab, 'b1', f'{lab}{plate}'
                    d['Metadata_JCP2022'] = ['JCP2022_033924'] * 4 + ['JCP2022_037716'] * 2
                    (cache / lab).mkdir(exist_ok=True)
                    d.to_parquet(cache / lab / f'{plate}.parquet')
                    frames.append(d)
            stale = Path(f'{cache}-matrix') / 'built-from-other-files'
            stale.mkdir(parents=True)
            meta, X = fd.load_poscon(cache)
            self.assertFalse(stale.exists())                  # an array kept for other inputs is cleared
            whole = pd.concat(frames, ignore_index=True)      # the table as a concat builds it
            self.assertEqual(list(X.columns), ['Cells_a', 'Cells_b'])
            self.assertEqual(X.to_numpy().dtype, np.float32)
            np.testing.assert_array_equal(X.to_numpy(), whole[['Cells_a', 'Cells_b']].to_numpy('float32'))
            self.assertEqual(list(meta.columns), ['Metadata_Source', 'Metadata_Batch', 'Metadata_Plate', 'Metadata_JCP2022'])
            self.assertEqual(list(meta.Metadata_Plate), list(whole.Metadata_Plate))
            built_from = fd.poscon_stamp(cache)
            again_meta, again = fd.load_poscon(cache)         # the second call reads the kept array
            self.assertTrue(any(Path(f'{cache}-matrix').glob('*/wells.npy')))
            np.testing.assert_array_equal(again.to_numpy(), X.to_numpy())
            self.assertEqual(list(again.columns), list(X.columns))
            pd.testing.assert_frame_equal(again_meta, meta)
            frames[0].to_parquet(cache / 'source_1' / 'p3.parquet')
            self.assertNotEqual(fd.poscon_stamp(cache), built_from)   # a new plate file is a new name for everything built on the wells

    def test_scaling_in_place_matches_the_formula(self):
        d, X = synthetic()
        meta = d.assign(Metadata_JCP2022=e10.DMSO)
        x = X.to_numpy()
        mu, sd, ok = e10.scale(meta, x, 'source_1')
        np.testing.assert_array_equal(e10.scaled(meta, x, 'source_1'), np.clip((x[:, ok] - mu[ok]) / sd[ok], -fd.CLIP, fd.CLIP))
        np.testing.assert_array_equal(x, X.to_numpy())        # the table itself is left as it was
        only_lab_3 = (meta.Metadata_Source == 'source_3').to_numpy()
        self.assertAlmostEqual(float(e10.scale(meta, x, 'source_1', only_lab_3)[0].mean()), -6.0, places=1)


class BatchOrder(unittest.TestCase):
    def test_dates_in_every_format_jump_uses(self):
        self.assertEqual(str(fd.batch_date('20210607_Batch_2').date()), '2021-06-07')
        self.assertEqual(str(fd.batch_date('2021_05_31_U2OS_48_hr_run1').date()), '2021-05-31')
        self.assertEqual(str(fd.batch_date('p210824CPU2OS48hw384exp022JUMP').date()), '2021-08-24')
        self.assertEqual(str(fd.batch_date('JUMPCPE-20210623-Run01_20210624_003152').date()), '2021-06-23')
        self.assertEqual(str(fd.batch_date('Batch1_20221004').date()), '2022-10-04')
        self.assertIsNone(fd.batch_date('CP_25_all_Phenix1'))

    def test_order_is_by_date_not_by_name(self):
        order, _ = fd.ordered_batches(['20210808_Batch_4', '20210712_Batch_5', '20210607_Batch_2'])
        self.assertEqual(order, ['20210607_Batch_2', '20210712_Batch_5', '20210808_Batch_4'])

    def test_undated_batches_order_by_run_number(self):
        order, dates = fd.ordered_batches(['CP_36_all_Phenix1', 'CP59', 'CP_25_all_Phenix1', 'Batch10', 'Batch9'])
        self.assertEqual(order, ['Batch9', 'Batch10', 'CP_25_all_Phenix1', 'CP_36_all_Phenix1', 'CP59'])
        self.assertTrue(all(v is None for v in dates.values()))


class Scale(unittest.TestCase):
    def test_the_judged_lab_never_sets_the_scale(self):
        d, X = synthetic()
        before = fd.Field(d, X, 'source_1')
        X2 = X.copy()
        X2.loc[d.Metadata_Source == 'source_1'] += 100.0      # move only the judged lab
        after = fd.Field(d, X2, 'source_1')
        others = before.lab != 'source_1'
        np.testing.assert_allclose(before.cent[others], after.cent[others], atol=1e-5)
        self.assertAlmostEqual(before.spread, after.spread, places=5)

    def test_every_plate_is_one_row(self):
        d, X = synthetic()
        F = fd.Field(d, X, 'source_1')
        self.assertEqual(len(F.plates), d.Metadata_Plate.nunique())
        self.assertTrue((F.n_wells == 8).all())


class Replay(unittest.TestCase):
    def test_a_stable_lab_is_never_flagged(self):
        d, X = synthetic(shift_last_batch=0.0)
        r = e9.replay(fd.Field(d, X, 'source_1'), 'source_1')
        self.assertEqual(e9.verdicts(r), '....')

    def test_a_batch_that_moves_next_to_another_lab_is_flagged(self):
        d, X = synthetic(shift_last_batch=5.0)                 # lab 1's last batch lands near lab 2
        r = e9.replay(fd.Field(d, X, 'source_1'), 'source_1')
        self.assertEqual(e9.verdicts(r), '...O')
        self.assertEqual(r['batches'][-1]['nearest_other'], 'source_2')

    def test_cell_count_verdict_uses_only_the_past(self):
        d, X = synthetic()
        d.loc[d.Metadata_Batch == '20210603_run2', fd.COUNT] = 50.0
        r = e9.replay(fd.Field(d, X, 'source_1'), 'source_1')
        self.assertEqual([b['cell_count_vs_own_history'] for b in r['batches']], [None, None, 'below', 'inside'])


class KnownAnswer(unittest.TestCase):
    def test_a_batch_with_no_effect_is_failed_and_others_are_not(self):
        lab = pd.Series(['a'] * 5)
        agreement = pd.Series([0.8, 0.8, 0.1, 0.8, 0.2])
        size = pd.Series([30.0, 28.0, 3.0, 31.0, 29.0])       # low agreement alone is not failure
        self.assertEqual(list(e10.positive_controls_failed(agreement, size, lab)), [False, False, True, False, False])


if __name__ == '__main__':
    unittest.main()


class Streaks(unittest.TestCase):
    def test_longest_and_current_runs_of_in_distribution_batches(self):
        import e14_leaderboard as e14
        replay = {'a': {'batches': [{'verdict': v} for v in ('in distribution', 'in distribution', 'outside', 'in distribution')]},
                  'b': {'batches': [{'verdict': 'outside'}]}}
        self.assertEqual(e14.streaks(replay), {'a': {'longest': 2, 'current': 1}, 'b': {'longest': 0, 'current': 0}})
