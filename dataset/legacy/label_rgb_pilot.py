"""Compatibility entry for labeling.label_rgb_pilot."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "labeling.label_rgb_pilot")
