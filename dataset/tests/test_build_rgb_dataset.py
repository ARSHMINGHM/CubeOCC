import unittest

import numpy as np

from rgb.build_rgb_dataset import checked_measurements, register_image, validate_groups


class DatasetIntegrityTests(unittest.TestCase):
    def test_capture_variants_cannot_be_reused_in_another_split(self):
        groups = [{'capture_group': 'near', 'pilot': 'pilot1', 'split': 'development'},
                  {'capture_group': 'near', 'pilot': 'pilot2', 'split': 'heldout'}]
        with self.assertRaisesRegex(ValueError, 'Duplicate capture group'):
            validate_groups(groups)

    def test_same_pilot_cannot_masquerade_as_two_groups(self):
        groups = [{'capture_group': 'near', 'pilot': 'pilot', 'split': 'development'},
                  {'capture_group': 'far', 'pilot': 'pilot', 'split': 'heldout'}]
        with self.assertRaisesRegex(ValueError, 'Duplicate capture group or pilot'):
            validate_groups(groups)

    def test_identical_image_across_groups_is_rejected(self):
        seen = {}
        register_image(seen, 'abc', 'near', 'source_bytes')
        with self.assertRaisesRegex(ValueError, 'Duplicate source_bytes'):
            register_image(seen, 'abc', 'far', 'source_bytes')

    def test_stale_features_fail_against_current_pixels(self):
        pixels = np.full((120, 160, 3), [10, 20, 30], dtype=np.uint8)
        row = {'cell': 0, 'row': 0, 'col': 0, 'sample_count': 81,
               'sum_R': 810, 'sum_G': 1620, 'sum_B': 2430,
               'mean_R': 10, 'mean_G': 20, 'mean_B': 30}
        checked_measurements(row, pixels)
        pixels[7, 10, 0] += 1
        with self.assertRaisesRegex(ValueError, 'Stored sum differs'):
            checked_measurements(row, pixels)


if __name__ == '__main__':
    unittest.main()
