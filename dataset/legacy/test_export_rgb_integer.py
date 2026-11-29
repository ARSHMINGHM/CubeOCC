"""Compatibility entry for tests.test_export_rgb_integer."""
import _dataset_entry  # Enable sibling dataset packages.
import unittest
from importlib import import_module
from tests.test_export_rgb_integer import *  # Preserve named unittest targets.

def load_tests(loader, suite, pattern):
    if pattern is None:
        return loader.loadTestsFromModule(import_module("tests.test_export_rgb_integer"))
    return unittest.TestSuite()  # Discovery also visits dataset/tests.

if __name__ == "__main__":
    unittest.main()
