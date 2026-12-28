"""Checks on e23 on toy plates whose answer is planted. Run from the repository root:

    PYTHONPATH=analysis python -m unittest analysis.tests.test_same_count
"""
import math
import unittest

import e23_same_count_different_cells as e23
import numpy as np


def toy(n_early=9, n_late=4, moved=2.0, seed=0):
    """Plate means for two batches: column 0 the count (no shift), columns 1 to 20 a family that moved, 21 to 60 one that did not."""
    rng = np.random.default_rng(seed)
    X = rng.normal(0, 0.3, (n_early + n_late, 61))
    late = np.r_[np.zeros(n_early, bool), np.ones(n_late, bool)]
    X[late, 1:21] += moved * rng.choice([-1, 1], 20)
    return X, late, {'count': np.array([0]), 'moved': np.arange(1, 21), 'still': np.arange(21, 61)}


class SameCount(unittest.TestCase):
    def test_every_labeling_is_listed_once(self):
        rows, every = e23.labelings(7, 3)
        self.assertTrue(every)
        self.assertEqual(len(rows), math.comb(7, 3))
        self.assertEqual(len({tuple(r) for r in rows}), math.comb(7, 3))
        self.assertTrue((rows.sum(axis=1) == 3).all())
        rows, every = e23.labelings(30, 12, limit=500)
        self.assertFalse(every)
        self.assertEqual(rows.shape, (500, 30))
        self.assertTrue((rows.sum(axis=1) == 12).all())

    def test_shift_is_late_minus_early(self):
        X, late, _ = toy()
        np.testing.assert_allclose(e23.shift(X, late)[0], X[late].mean(axis=0) - X[~late].mean(axis=0))

    def test_planted_family_moves_and_the_rest_does_not(self):
        X, late, groups = toy()
        _, p, size, n, _ = e23.exact(X, late, groups)
        self.assertEqual(n, math.comb(13, 4))
        self.assertTrue((p[groups['moved']] < 0.05).all())
        self.assertLess((p[groups['still']] < 0.05).mean(), 0.2)
        self.assertGreater(size['moved']['mean_abs_shift'], 1.5)
        self.assertLess(size['moved']['p_exact'], 0.01)
        self.assertGreater(size['still']['p_exact'], 0.05)
        self.assertLess(size['still']['mean_abs_shift'], size['still']['shuffled_p95'])

    def test_a_sampled_null_counts_the_observed_labeling_so_p_is_never_zero(self):
        X, late, groups = toy(n_early=12, n_late=10, moved=5.0)
        _, p, size, n, every = e23.exact(X, late, groups, np.random.default_rng(0))
        self.assertFalse(every)
        self.assertEqual(n, e23.LIMIT)
        self.assertGreater(p.min(), 0)
        self.assertLessEqual(size['moved']['p_exact'], 2 / (n + 1))
        self.assertGreater(size['moved']['p_exact'], 0)

    def test_shuffled_labels_move_about_one_feature_in_twenty(self):
        X, late, _ = toy(moved=0.0, seed=1)
        shares = []
        for seed in range(20):
            dealt = np.random.default_rng(seed).permutation(late)
            _, p, _, _, _ = e23.exact(X, dealt)
            shares.append((p < 0.05).mean())
        self.assertLess(abs(np.mean(shares) - 0.05), 0.03)

    def test_count_interval_holds_zero_when_nothing_moved_and_not_when_it_did(self):
        rng = np.random.default_rng(2)
        same = e23.count_test(rng.normal(165, 4, 18), rng.normal(165, 6, 5))
        self.assertLess(same['ci95'][0], 0)
        self.assertGreater(same['ci95'][1], 0)
        self.assertFalse(same['significant_at_0.05'])
        apart = e23.count_test(rng.normal(165, 4, 18), rng.normal(200, 6, 5))
        self.assertGreater(apart['ci95'][0], 0)
        self.assertTrue(apart['significant_at_0.05'])
        self.assertLess(apart['p_exact'], 0.01)

    def test_plates_carry_the_variance_when_they_differ(self):
        rng = np.random.default_rng(3)
        plate = np.repeat(np.arange(10), 30)
        self.assertGreater(e23.between_plates(rng.normal(0, 1, 300) + 3 * rng.normal(0, 1, 10)[plate], plate), 0.6)
        self.assertLess(e23.between_plates(rng.normal(0, 1, 300), plate), 0.1)

    def test_families_cover_every_feature_once(self):
        names = {'Nuclei_Number_Object_Number': 'nuclei count', 'Nuclei_AreaShape_Area': 'nuclear size and shape',
                 'Cells_AreaShape_Area': 'cell size and shape', 'Nuclei_Intensity_MeanIntensity_DNA': 'stain brightness',
                 'Cells_Texture_Contrast_AGP_3_00_256': 'texture', 'Cells_Intensity_MeanIntensity_Brightfield': 'stain brightness, brightfield',
                 'Image_Intensity_MeanIntensity_DNA': 'whole image', 'Cells_Granularity_1_ER': 'granularity'}
        for name, family in names.items():
            self.assertEqual(e23.family_of(name), family)


if __name__ == '__main__':
    unittest.main()
