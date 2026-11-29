"""Dispatch old script names while retaining the implementation's module identity."""
import importlib
import runpy
import sys
from pathlib import Path

# Legacy scripts run with dataset/legacy as sys.path[0].
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def forward(name, namespace, target):
    if name == "__main__":
        runpy.run_module(target, run_name="__main__", alter_sys=True)
        return
    implementation = importlib.import_module(target)
    sys.modules[name] = implementation
    namespace.update({k: v for k, v in vars(implementation).items()
                      if not k.startswith("__")})
