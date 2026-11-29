"""Compatibility entry for experiments.evaluate_ambiguous_flag."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.evaluate_ambiguous_flag")
