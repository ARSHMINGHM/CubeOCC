"""Compatibility entry for experiments.train_v2_svm."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.train_v2_svm")
