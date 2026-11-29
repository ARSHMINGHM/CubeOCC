import copy
import itertools
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from rtl_validation.export_rgb_integer import (MAX_SUM, arithmetic_bounds, checked_sums, float_scores, fold_model,
                                integer_scores, quantize, select, signed_width, validate)


def fixture():
    weights = np.array([[(1 if symbol & bit else -1)*scale for bit, scale in zip((4, 2, 1), (1., 1.1, .9))]
                        for symbol in range(8)])
    return {'config': {'family': 'svm_8class', 'features': 'raw', 'degree': 1},
            'feature_columns': ['mean_R', 'mean_G', 'mean_B'], 'polynomial_powers': np.eye(3, dtype=int).tolist(),
            'scaler_mean': [110., 120., 100.], 'scaler_scale': [50., 65., 75.],
            'estimators': [{'coef': weights.tolist(), 'intercept': [-1.]*8, 'classes': list(range(8))}]}


class RGBIntegerTests(unittest.TestCase):
    def test_fold_preserves_original_scores(self):
        spec = fixture();folded = fold_model(spec)
        sums = np.random.default_rng(42).integers(0, MAX_SUM+1, (100, 3))
        expected = float_scores(spec, sums)
        actual = sums @ np.array(folded['weights']).T+np.array(folded['bias'])
        np.testing.assert_allclose(actual, expected, rtol=0, atol=4e-15)
        spec['config']['degree'] = 2
        with self.assertRaisesRegex(ValueError, 'Only the frozen raw linear'):
            fold_model(spec)

    def test_coefficient_rounding_is_nearest_ties_even(self):
        folded = {'weights': [[.5, -.5, 1.5]]*4+[[-1.5, 2.5, -2.5]]*4,
                  'bias': [.5, -.5, 1.5, -1.5, 2.5, -2.5, 0., 1.]}
        model = quantize(folded, 0)
        self.assertEqual(model['weights_RGB'][0], [0, 0, 2])
        self.assertEqual(model['weights_RGB'][7], [-2, 2, -2])
        self.assertEqual(model['bias'], [0, 0, 2, -2, 2, -2, 0, 1])

    def test_integer_reference_equals_independent_python_integer_scores(self):
        model = quantize(fold_model(fixture()), 28)
        inputs = np.random.default_rng(1).integers(0, MAX_SUM+1, (100, 3))
        expected = [[sum(int(x)*int(w) for x, w in zip(row, weights))+int(bias)
                     for weights, bias in zip(model['weights_RGB'], model['bias'])] for row in inputs]
        np.testing.assert_array_equal(integer_scores(model, inputs), expected)

    def test_all_cube_vertices_attain_the_proven_prefix_extrema(self):
        model = quantize(fold_model(fixture()), 28)
        corners = list(itertools.product((0, MAX_SUM), repeat=3))
        bits = model['arithmetic']['accumulator_bits_signed']
        for cls, (weights, bias) in enumerate(zip(model['weights_RGB'], model['bias'])):
            for step in range(4):
                scores = [bias+sum(int(x)*int(w) for x, w in zip(point[:step], weights[:step])) for point in corners]
                self.assertEqual([min(scores), max(scores)], model['arithmetic']['classes'][cls]['prefix_ranges_bias_RGB'][step])
                self.assertGreaterEqual(min(scores), -(1 << (bits-1)))
                self.assertLess(max(scores), 1 << (bits-1))
        self.assertEqual(signed_width(-128, 127), 8)
        self.assertEqual(signed_width(-129, 127), 9)

    def test_invalid_input_is_rejected_instead_of_wrapping(self):
        for values in ([[0, 0, MAX_SUM+1]], [[-1, 0, 0]], [[1.5, 2., 3.]], [1, 2, 3], [[1, 2]]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                checked_sums(values)

    def test_tampered_arithmetic_and_sample_contracts_are_rejected(self):
        model = quantize(fold_model(fixture()), 28)
        tampered = copy.deepcopy(model);tampered['arithmetic']['accumulator_bits_signed'] -= 1
        with self.assertRaisesRegex(ValueError, 'width/range contract'):
            integer_scores(tampered, [[0, 0, 0]])
        tampered = copy.deepcopy(model);tampered['sample_count'] = 80
        with self.assertRaisesRegex(ValueError, 'sampling/class contract'):
            integer_scores(tampered, [[0, 0, 0]])

    def test_ties_choose_the_lowest_class(self):
        model = quantize({'weights': [[0.]*3]*8, 'bias': [0.]*8}, 16)
        np.testing.assert_array_equal(integer_scores(model, [[0, 0, 0], [MAX_SUM]*3]).argmax(1), [0, 0])

    def test_global_error_bound_covers_every_cube_vertex(self):
        folded = fold_model(fixture());model = quantize(folded, 16)
        corners = np.array(list(itertools.product((0, MAX_SUM), repeat=3)))
        expected = corners @ np.array(folded['weights']).T+folded['bias']
        error = np.abs(integer_scores(model, corners)/(1 << 16)-expected)
        self.assertTrue(np.all(error <= np.array(model['score_error_bound']['absolute_per_class'])))

    def test_precision_selection_cannot_consume_regression_rows(self):
        spec = fixture();folded = fold_model(spec)
        rows = [{'split': 'development', 'capture_group': 'development',
                 **{'sum_'+c: str(MAX_SUM if symbol & bit else 0) for c, bit in zip('RGB', (4, 2, 1))}}
                for symbol in range(8)]
        # A poison row makes this fail if selection ever tries to use heldout sums.
        rows.append({'split': 'heldout', 'capture_group': 'heldout', 'sum_R': 'must_not_be_read'})
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory);(output/'EXPERIMENT_PLAN.md').write_text('Unit test precision plan')
            with patch('rtl_validation.export_rgb_integer.source_inputs', return_value=(rows, spec, folded, {})):
                select(SimpleNamespace(out=output))
            import json
            frozen = json.loads((output/'selection/frozen_integer_selection.json').read_text())
            self.assertEqual(frozen['selection_groups'], ['development'])

    def test_existing_integer_outputs_are_protected(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory);(output/'selection').mkdir();(output/'validation').mkdir()
            with self.assertRaisesRegex(ValueError, 'Integer selection exists'):
                select(SimpleNamespace(out=output))
            with self.assertRaisesRegex(ValueError, 'Integer validation exists'):
                validate(SimpleNamespace(out=output))


if __name__ == '__main__':
    unittest.main()
