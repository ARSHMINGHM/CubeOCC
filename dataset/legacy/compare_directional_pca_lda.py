"""Compatibility entry for experiments.compare_directional_pca_lda."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.compare_directional_pca_lda")
