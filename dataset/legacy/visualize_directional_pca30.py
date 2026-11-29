"""Compatibility entry for experiments.visualize_directional_pca30."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "experiments.visualize_directional_pca30")
