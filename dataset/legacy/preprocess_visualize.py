"""Compatibility entry for preprocessing.preprocess_visualize."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "preprocessing.preprocess_visualize")
