"""Compatibility entry for rgb.train_rgb_models."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rgb.train_rgb_models")
