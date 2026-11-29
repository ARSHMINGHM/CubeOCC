"""Keep the calibration entry points and review paths aligned."""
import unittest

from legacy import evaluate_rgb_calibration as legacy
from labeling import review_rgb_failures
from rgb import evaluate_calibration


class CalibrationEntryTest(unittest.TestCase):
    def test_saved_commands_use_the_same_evaluator(self):
        self.assertIs(legacy.main, evaluate_calibration.main)
        self.assertIs(legacy.inputs, evaluate_calibration.inputs)

    def test_calibration_reads_the_review_cases(self):
        self.assertEqual(review_rgb_failures.OUT, evaluate_calibration.OUT)
        self.assertEqual(review_rgb_failures.CORPUS, evaluate_calibration.CORPUS)
