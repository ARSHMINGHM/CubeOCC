"""Compatibility entry for tests.test_build_rgb_dataset."""
import _dataset_entry  # Enable sibling dataset packages.
import unittest
from importlib import import_module
from tests.test_build_rgb_dataset import *  # Preserve named unittest targets.

def load_tests(loader, suite, pattern):
    if pattern is None:
        return loader.loadTestsFromModule(import_module("tests.test_build_rgb_dataset"))
    return unittest.TestSuite()  # Discovery also visits dataset/tests.

if __name__ == "__main__":
    unittest.main()
