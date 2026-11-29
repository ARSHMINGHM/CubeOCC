"""Compatibility entry for labeling.review_rgb_failures."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "labeling.review_rgb_failures")
