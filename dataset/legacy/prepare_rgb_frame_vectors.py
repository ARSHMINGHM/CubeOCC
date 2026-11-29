"""Compatibility entry for rtl_validation.prepare_rgb_frame_vectors."""
if __package__:
    from ._dataset_entry import forward
else:
    from _dataset_entry import forward

forward(__name__, globals(), "rtl_validation.prepare_rgb_frame_vectors")
