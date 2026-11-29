"""Run a dataset tool from the repository root, preserving relative data paths."""
import runpy
import sys


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python dataset/run_tool.py PACKAGE.MODULE [arguments]")
    module = sys.argv.pop(1)
    runpy.run_module(module, run_name="__main__", alter_sys=True)
