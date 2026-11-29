"""Dispatch old script names while retaining the implementation's module identity."""
import importlib
import runpy
import sys


def forward(name, namespace, target):
    if name == "__main__":
        runpy.run_module(target, run_name="__main__", alter_sys=True)
        return
    implementation = importlib.import_module(target)
    sys.modules[name] = implementation
    namespace.update({k: v for k, v in vars(implementation).items()
                      if not k.startswith("__")})
