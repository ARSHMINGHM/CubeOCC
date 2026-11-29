"""Compatibility entry for rgb.build_rgb_dataset."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rgb.build_rgb_dataset")
