"""Compatibility entry for experiments.explore_hardware_features."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.explore_hardware_features")
