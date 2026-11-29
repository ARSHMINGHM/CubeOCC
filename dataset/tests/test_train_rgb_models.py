import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest

import numpy as np

from rgb.train_rgb_models import (bits_to_symbols, development_folds, evaluate, export_float,
                              feature_array, fit_model, learn_threshold, metrics, predict,
                              predict_float, select, symbols_to_bits)


class RGBModelTests(unittest.TestCase):
    def test_rgb_bit_order_round_trip(self):
        np.testing.assert_array_equal(symbols_to_bits([4, 2, 1]), np.eye(3, dtype=int))
        np.testing.assert_array_equal(bits_to_symbols(symbols_to_bits(np.arange(8))), np.arange(8))

    def test_threshold_uses_widest_optimal_gap(self):
        values = [5., 10., 90., 95.]
        labels = [0, 0, 1, 1]
        self.assertEqual(learn_threshold(values, labels, 127.5), 50.)
        # Identical measurements with conflicting truth cannot be separated.
        threshold = learn_threshold([10., 10.], [0, 1], 127.5)
        self.assertEqual(sum((np.array([10., 10.]) >= threshold) != [0, 1]), 1)

    def test_metrics_exclude_sequence_and_padding_from_message_ber(self):
        rows = [{'true_symbol': '0', 'source_key': 'frame', 'bit_roles_RGB': 'sequence|sequence|bitstream'},
                {'true_symbol': '0', 'source_key': 'frame', 'bit_roles_RGB': 'bitstream|padding|padding'}]
        result = metrics(rows, [4, 2])
        self.assertEqual(result['symbol_errors'], 2)
        self.assertEqual(result['physical_bit_errors'], 2)
        self.assertEqual(result['bit_roles']['bitstream'], {'bits': 2, 'errors': 0, 'BER': 0.})
        self.assertEqual(result['bit_roles']['sequence']['errors'], 1)
        self.assertEqual(result['bit_roles']['padding']['errors'], 1)
        self.assertEqual(result['DATA_frames_with_symbol_error'], 1)

    def test_unknown_bit_role_is_not_silently_skipped(self):
        with self.assertRaisesRegex(ValueError, 'Unknown physical DATA bit role'):
            metrics([{'true_symbol': '0', 'source_key': 'x', 'bit_roles_RGB': 'unknown|padding|padding'}], [0])

    def test_group_folds_are_disjoint_and_cover_each_sample_once(self):
        rows = [{'capture_group': group, 'split': 'development'} for group in 'abc' for _ in range(3)]
        coverage = np.zeros(len(rows), dtype=int)
        for train, valid in development_folds(rows):
            self.assertFalse({rows[i]['capture_group'] for i in train} & {rows[i]['capture_group'] for i in valid})
            coverage[valid] += 1
        np.testing.assert_array_equal(coverage, 1)
        rows[0]['split'] = 'heldout'
        with self.assertRaisesRegex(ValueError, 'Heldout row reached'):
            list(development_folds(rows))

    def test_metadata_does_not_enter_feature_matrix(self):
        rows = [{'mean_R': 10, 'mean_G': 20, 'mean_B': 30, 'true_symbol': 7, 'cell': 63,
                 'reference_frame_index': 4, 'capture_group': 'heldout', 'sequence': 999}]
        np.testing.assert_array_equal(feature_array(rows, {'features': 'raw'}), [[10, 20, 30]])

    def test_float_export_replays_all_families_and_degrees(self):
        rng = np.random.default_rng(42)
        y = np.tile(np.arange(8), 12)
        x = symbols_to_bits(y)*180.+30.+rng.normal(0, 2, (len(y), 3))
        probes = np.r_[x, rng.uniform(0, 255, (200, 3))]
        for family in ('threshold', 'svm_bits', 'svm_8class'):
            for degree in (1, 2):
                with self.subTest(family=family, degree=degree):
                    config = {'family': family, 'features': 'raw', 'degree': degree, 'C': 1.}
                    model = fit_model(config, x, y)
                    np.testing.assert_array_equal(predict(model, config, x), y)
                    np.testing.assert_array_equal(predict_float(export_float(model, config), probes),
                                                  predict(model, config, probes))

    def test_scaler_is_fitted_only_on_training_and_prediction_cannot_refit(self):
        y = np.tile(np.arange(8), 5)
        x = symbols_to_bits(y)*100.+10.
        config = {'family': 'svm_bits', 'features': 'raw', 'degree': 1, 'C': 1.}
        model = fit_model(config, x, y)
        scaler = model.named_steps['scale']
        predict(model, config, np.full((16, 3), 100000.))
        np.testing.assert_allclose(scaler.mean_, x.mean(axis=0))
        self.assertEqual(scaler.n_samples_seen_, len(x))

    def test_existing_selection_and_evaluation_are_protected(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output/'selection').mkdir()
            with self.assertRaisesRegex(ValueError, 'Selection output exists'):
                select(SimpleNamespace(out=output))
            (output/'evaluation').mkdir()
            with self.assertRaisesRegex(ValueError, 'Evaluation exists'):
                evaluate(SimpleNamespace(out=output))


if __name__ == '__main__':
    unittest.main()
