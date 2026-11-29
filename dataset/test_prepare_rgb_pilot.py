"""Compatibility entry for tests.test_prepare_rgb_pilot."""
import unittest
from importlib import import_module
from tests.test_prepare_rgb_pilot import *  # Preserve named unittest targets.

def load_tests(loader, suite, pattern):
    if pattern is None:
        return loader.loadTestsFromModule(import_module("tests.test_prepare_rgb_pilot"))
    return unittest.TestSuite()  # Discovery also visits dataset/tests.

if __name__ == "__main__":
    unittest.main()
