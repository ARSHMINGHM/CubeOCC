"""Compatibility entry for experiments.feature_correlation_pca."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.feature_correlation_pca")
