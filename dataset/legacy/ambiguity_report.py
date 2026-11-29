"""Compatibility entry for experiments.ambiguity_report."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.ambiguity_report")
